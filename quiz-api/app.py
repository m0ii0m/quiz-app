from models import *
from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import build_token
from utils import *
import db_utils
import os
import shutil


# Cette vérification n'est pas nécessaire et pose problème dans Docker.
# La fonction load_dotenv() gère l'absence du fichier .env sans erreur.
# if not os.path.exists('.env'):
#     print("Error: .env file not found. Please create one.")
#     exit(1)
load_dotenv()


app = Flask(__name__)
CORS(app)


@app.route('/')
def hello_world():
    x = 'richard'
    return f"Hello, {x}"


@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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


def GetQuestion(identifier, by_position=False):
    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        question, answers = db_utils.get_question_and_answers(db_connection, identifier, by_position=by_position)
        db_utils.close_connection(db_connection)

        if question and answers:
            response = question.to_dict()
            response.update(answers.to_dict())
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
    return GetQuestion(position, by_position=True)


@app.route('/questions/<int:id>', methods=['GET'])
def GetQuestionById(id):
    return GetQuestion(id, by_position=False)


@app.route('/login', methods=['POST'])
def PostLogin():
    payload = request.get_json()
    hashed = get_hashed_password(payload.get("password"))
    hashed_password = get_hashed_password(os.getenv("PASSWORD"))
    if not hashed_password:
        print("Error: PASSWORD not set in .env file.")
        return "Server configuration error", 500
    if hashed == hashed_password:
        return {"token": build_token()}, 200
    else:
        return "Wrong password", 401


@app.route('/questions', methods=['POST'])
def PostQuestions():
    try:
        token = extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    payload = request.get_json()
    print(f"Received questions: {payload}")
    question = Question.from_payload(payload)
    answers = Answers.from_payload(question.id, payload)

    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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
        token = extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    try:
        db_file = os.getenv("DB_FILE")
        if not db_file:
            print("Error: DB_FILE not set in .env file.")
            return "Server configuration error", 500

        if os.path.exists(db_file):
            os.remove(db_file)

        if not os.path.exists("db_empty.db.save"):
            print("Error: db_empty.db.save file not found.")
            return "Server configuration error", 500

        shutil.copy("db_empty.db.save", db_file)

        return "Ok", 200

    except Exception as e:
        print(f"Error: {e}")
        return "Server configuration error", 500
    

@app.route('/participations', methods=['POST'])
def PostParticipation():
    payload = request.get_json()
    print(f"Received participation: {payload}")

    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

        total_questions = db_utils.count_questions(db_connection)
        if total_questions is None:
            db_utils.close_connection(db_connection)
            return "Error fetching question count", 500

        correct_answers = db_utils.get_all_correct_answers(db_connection)
        if correct_answers is []:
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
        token = extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401

    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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
		token = extract_and_decode_token(request)
	except Exception as e:
		return str(e), 401

	try:
		db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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
		token = extract_and_decode_token(request)
	except Exception as e:
		return str(e), 401

	try:
		db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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
     

@app.route('/questions/<int:id>', methods=['PUT'])
def UpdateQuestionById(id):
    try:
        token = extract_and_decode_token(request)
    except Exception as e:
        return str(e), 401
    
    payload = request.get_json()
    print(f"Received questions: {payload}")
    question = Question.from_payload(payload)
    answers = Answers.from_payload(question.id, payload)

    try:
        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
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