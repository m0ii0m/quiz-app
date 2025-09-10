from dotenv import load_dotenv
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import build_token
import hashlib
import os

"""
if not os.path.exists('.env'):
	print("Error: .env file not found. Please create one.")
	exit(1)
load_dotenv()
"""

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

if __name__ == "__main__":
    app.run()