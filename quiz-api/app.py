from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import build_token, decode_token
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
	#  Faire la fonction qui permet d'ajouter les questions à la base de données depuis question_service.py
	print(f"Received questions: {payload}")
	return {"status": "success"}, 200 # Il faut aussi retourner l'id BDD de la question crée

if __name__ == "__main__":
    app.run()