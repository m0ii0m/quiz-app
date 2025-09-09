from flask import Flask, request
from flask_cors import CORS
import hashlib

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
	tried_password = payload.get("password").encode('UTF-8')
	hashed = hashlib.md5(tried_password).digest()

	if hashed == b'\xd2x\x07{\xbf\xe7(Z\x14MK[\x11\xad\xb9\xcf':
		return {"token": "token"}, 200
	
	return "Wrong password", 401

if __name__ == "__main__":
    app.run()