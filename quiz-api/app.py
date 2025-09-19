from models import Question, Answers
from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import build_token, decode_token
import db_utils
import hashlib
import os


if not os.path.exists('.env'):
	print("Error: .env file not found. Please create one.")
	exit(1)
load_dotenv()


def get_hashed_password(password):
	if not password:
		return None
	res = hashlib.md5(password.encode('UTF-8'))
	return res.digest()


app = Flask(__name__)
CORS(app)


@app.route('/')
def hello_world():
	x = 'richard'
	return f"Hello, {x}"


@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
	return {"size": 0, "scores": []}, 200


@app.route('/questions', methods=['GET'])
def GetQuestionsByPosition():
    try:
        position = request.args.get('position', default=None, type=int)
        if not position:
            return "No position provided", 400

        db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
        if not db_connection:
            print("Error: Could not connect to the database.")
            return "Server configuration error", 500

		# Vérifie si la position est valide 
        total_questions = db_utils.count_questions(db_connection)
        if position < 1 or position > total_questions:
            db_utils.close_connection(db_connection)
            return "Question not found", 404
		
        question, answers = db_utils.get_questions_and_answers_by_position(db_connection, position)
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


@app.route('/questions/<int:id>', methods=['GET'])
def GetQuestionById(id):
	try:
		db_connection = db_utils.create_connection(os.getenv("DB_FILE"))
		if not db_connection:
			print("Error: Could not connect to the database.")
			return "Server configuration error", 500

		question, answers = db_utils.get_question_and_answers_by_id(db_connection, id)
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
	token = request.headers.get("Authorization") # récupère le token de l'utilisateur
	if not token:
		print("No token provided")
		return "Unauthorized action", 401
	if token.startswith("Bearer"):
		token = token.split(" ")[1] # supprime le début du token commençant par"Bearer " qui gâche tout
	try :
		decode_token(token) #Décode le token, si le token est invalide, une exception est levée
	except Exception as e:
		print(f"Token decoding failed: {token}")
		return e.message, 401
	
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


if __name__ == "__main__":
    app.run()