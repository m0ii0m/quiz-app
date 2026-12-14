import hmac
import os

from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from models import Answers, Participation, Question
from werkzeug.exceptions import NotFound
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.middleware.proxy_fix import ProxyFix

# Load environment variables from .env file (before importing jwt_utils, which reads JWT_SECRET)
load_dotenv()

import db_utils  # noqa: E402
from jwt_utils import build_token  # noqa: E402
from utils import RateLimiter, extract_and_decode_token  # noqa: E402

DB_FILE = os.getenv('DB_FILE', 'quiz.db')
PASSWORD = os.getenv('PASSWORD')
if not PASSWORD:
    raise RuntimeError("PASSWORD is not set (see .env.example)")

# Create the database from the template on startup if it does not exist yet
os.makedirs(os.path.dirname(DB_FILE) or '.', exist_ok=True)
if not os.path.exists(DB_FILE):
    print(f"Database file '{DB_FILE}' not found. Building from template.")
    if not db_utils.rebuild_db_from_template(DB_FILE):
        raise RuntimeError("Could not create the database from the template")


app = Flask(__name__)

app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024
MAX_PARTICIPATION_BODY = 16 * 1024

cors_origins = [o.strip() for o in os.getenv('CORS_ORIGINS', '').split(',') if o.strip()]
if cors_origins:
    CORS(app, origins=cors_origins)

login_failures_per_ip_minute = RateLimiter(max_events=5, window_seconds=60)
login_failures_per_ip_hour = RateLimiter(max_events=30, window_seconds=3600)
login_failures_global_hour = RateLimiter(max_events=300, window_seconds=3600)
participations_per_ip_minute = RateLimiter(max_events=30, window_seconds=60)
participations_global_minute = RateLimiter(max_events=300, window_seconds=60)

# All routes are served under /api (same domain as the UI, routed by Traefik)
app.wsgi_app = DispatcherMiddleware(NotFound(), {'/api': app.wsgi_app})

TRUSTED_PROXY_COUNT = int(os.getenv('TRUSTED_PROXY_COUNT', '1'))
if TRUSTED_PROXY_COUNT > 0:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=TRUSTED_PROXY_COUNT, x_proto=0, x_host=0, x_port=0, x_prefix=0)


def client_ip():
    return request.remote_addr or 'unknown'


@app.route('/')
def hello_world():
    x = 'richard'
    return f"Hello, {x}"


@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
    try:
        if not os.path.exists(DB_FILE):
            print("Database file not found. Building from template.")
            if not db_utils.rebuild_db_from_template(DB_FILE):
                return "Server configuration error", 500

        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        size = db_utils.count_questions(db_connection)
        if size is None:
            db_utils.close_connection(db_connection)
            return "Error fetching question count", 500

        cursor = db_connection.cursor()
        cursor.execute("SELECT player_name, score FROM Participation ORDER BY score DESC;")
        rows = cursor.fetchall()
        scores = [Participation.from_row(row).to_dict() for row in rows]

        db_utils.close_connection(db_connection)
        return {"size": size, "scores": scores}, 200

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


def GetQuestion(identifier, by_position=False, include_correct=False):
    db_connection = None
    try:
        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        question, answers = db_utils.get_question_and_answers(db_connection, identifier, by_position=by_position)
        db_utils.close_connection(db_connection)

        if question and answers:
            response = question.to_dict()
            response.update(answers.to_dict(include_correct=include_correct))
            return response, 200
        else:
            return "Question not found", 404

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


@app.route('/questions', methods=['GET'])
def GetQuestionsByPosition():
    position = request.args.get('position', default=None, type=int)
    if not position:
        return "No position provided", 400
    return GetQuestion(position, by_position=True, include_correct=False)


@app.route('/questions/<int:id>', methods=['GET'])
def GetQuestionById(id):
    try:
        extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401
    return GetQuestion(id, by_position=False, include_correct=True)


@app.route('/login', methods=['POST'])
def PostLogin():
    ip = client_ip()
    if (login_failures_per_ip_minute.is_limited(ip)
            or login_failures_per_ip_hour.is_limited(ip)
            or login_failures_global_hour.is_limited()):
        return "Too many failed login attempts, try again later.", 429

    payload = request.get_json(silent=True)
    password = payload.get("password") if isinstance(payload, dict) else None
    if not isinstance(password, str):
        return "Missing password", 400

    if hmac.compare_digest(password.encode('utf-8'), PASSWORD.encode('utf-8')):
        return {"token": build_token()}, 200

    print(f"Failed login attempt from {ip}")
    login_failures_per_ip_minute.hit(ip)
    login_failures_per_ip_hour.hit(ip)
    login_failures_global_hour.hit()
    return "Wrong password", 401


@app.route('/questions', methods=['POST'])
def PostQuestions():
    try:
        extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    payload = request.get_json()
    print(f"Received question: {payload.get('title')!r}")
    question = Question.from_payload(payload)
    answers = Answers.from_payload(question.id, payload)

    db_connection = None
    try:
        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        # Vérifie si la position est valide
        total_questions = db_utils.count_questions(db_connection)
        if total_questions is None or question.position > total_questions + 1:
            db_utils.close_connection(db_connection)
            return "Invalid position: exceeds total number of questions.", 400

        # Décale les positions si nécessaire
        if not db_utils.shift_positions(db_connection, question.position):
            db_utils.close_connection(db_connection)
            return "Server configuration error", 500

        result = db_utils.insert_question_and_answers(db_connection, question, answers)
        if not result:
            db_utils.close_connection(db_connection)
            return "Server configuration error", 500

        db_utils.close_connection(db_connection)
        return {"status": "success", "id": question.id}, 200

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


@app.route('/rebuild-db', methods=['POST'])
def PostRebuildDB():
    try:
        extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    try:
        if not db_utils.rebuild_db_from_template(DB_FILE):
            return "Server configuration error", 500
        return "Ok", 200

    except Exception as e:
        print(f"Error: {e}")
        return "Server configuration error", 500


@app.route('/participations', methods=['POST'])
def PostParticipation():
    if request.content_length is None or request.content_length > MAX_PARTICIPATION_BODY:
        return "Payload too large", 413
    ip = client_ip()
    if participations_per_ip_minute.is_limited(ip) or participations_global_minute.is_limited():
        return "Too many participations, try again later.", 429
    participations_per_ip_minute.hit(ip)
    participations_global_minute.hit()

    payload = request.get_json(silent=True)

    db_connection = None
    try:
        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        total_questions = db_utils.count_questions(db_connection)
        if total_questions is None:
            db_utils.close_connection(db_connection)
            return "Error fetching question count", 500

        correct_answers = db_utils.get_all_correct_answers(db_connection)
        if len(correct_answers) != total_questions:
            db_utils.close_connection(db_connection)
            return "Error fetching correct answers", 500

        try:
            participation = Participation.from_payload(payload, total_questions, correct_answers)
        except ValueError as e:
            db_utils.close_connection(db_connection)
            return str(e), 400

        result = db_utils.insert_participation(db_connection, participation)
        db_utils.close_connection(db_connection)

        if result:
            return {"status": "success", **participation.to_dict()}, 200
        else:
            return "Server configuration error", 500

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


@app.route('/questions/<int:id>', methods=['DELETE'])
def DeleteQuestionById(id):
    try:
        extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    try:
        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        result = db_utils.delete_question_and_answers(db_connection, id)
        db_utils.close_connection(db_connection)

        if result:
            return {"status": "success"}, 204
        else:
            return "Question not found", 404

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


@app.route('/questions/all', methods=['DELETE'])
def DeleteAllQuestions():
	try:
		extract_and_decode_token(request)
	except Exception as e:
		return str(e), 401

	try:
		db_connection = db_utils.create_connection(DB_FILE)
		if not db_connection:
			print("Error: Could not connect to the database.")
			return "Server configuration error", 500

		result = db_utils.execute_query(db_connection, "DELETE FROM Answers;")
		if result is None:
			db_utils.close_connection(db_connection)
			return "Server configuration error", 500

		result = db_utils.execute_query(db_connection, "DELETE FROM Question;")
		if result is None:
			db_utils.close_connection(db_connection)
			return "Server configuration error", 500

		db_utils.close_connection(db_connection)
		return {"status": "success"}, 204

	except Exception as e:
		print(f"Error: {e}")
		if db_connection:
			db_utils.close_connection(db_connection)
		return "Server configuration error", 500


@app.route('/participations/all', methods=['DELETE'])
def DeleteAllParticipations():
	try:
		extract_and_decode_token(request)
	except Exception as e:
		return str(e), 401

	try:
		db_connection = db_utils.create_connection(DB_FILE)
		if not db_connection:
			print("Error: Could not connect to the database.")
			return "Server configuration error", 500

		result = db_utils.execute_query(db_connection, "DELETE FROM Participation;")
		if result is None:
			db_utils.close_connection(db_connection)
			return "Server configuration error", 500

		db_utils.close_connection(db_connection)
		return {"status": "success"}, 204

	except Exception as e:
		print(f"Error: {e}")
		if db_connection:
			db_utils.close_connection(db_connection)
		return "Server configuration error", 500


@app.route('/questions/<int:id>', methods=['PUT'])
def UpdateQuestionById(id):
    try:
        extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    payload = request.get_json()
    print(f"Updating question {id}: {payload.get('title')!r}")
    question = Question.from_payload(payload)
    answers = Answers.from_payload(question.id, payload)

    db_connection = None
    try:
        db_connection = db_utils.create_connection(DB_FILE)
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        result = db_utils.update_question_and_answers(db_connection, id, question, answers)
        db_utils.close_connection(db_connection)

        if result:
            return {"status": "success"}, 204
        else:
            return "Question not found", 404

    except Exception as e:
        print(f"Error: {e}")
        if db_connection:
            db_utils.close_connection(db_connection)
        return "Server configuration error", 500


if __name__ == "__main__":
    app.run()
