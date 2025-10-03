from jwt_utils import decode_token
import hashlib

def extract_and_decode_token(request):
    token = request.headers.get("Authorization")
    if not token:
        print("No token provided")
        raise Exception("Unauthorized action")
    if token.startswith("Bearer"):
        token = token.split(" ")[1]
    decode_token(token)
    return token

def get_hashed_password(password):
	if not password:
		return None
	res = hashlib.md5(password.encode('UTF-8'))
	return res.digest()