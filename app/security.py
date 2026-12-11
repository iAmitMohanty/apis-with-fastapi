import os
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import HTTPException
hasher = PasswordHasher()
DUMMY = hasher.hash('not-a-real-password')
def secret():
    value = os.environ.get('JWT_SECRET', '')
    if len(value) < 32:
        raise RuntimeError('JWT_SECRET must contain at least 32 characters')
    return value
def verify(password, hashed):
    try: return hasher.verify(hashed, password)
    except VerificationError: return False
def issue(user_id):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': str(user_id), 'iat': now, 'exp': now + timedelta(minutes=30), 'iss': 'task-api'}, secret(), algorithm='HS256')
def unauthorized():
    return HTTPException(401, 'Invalid credentials or token', headers={'WWW-Authenticate': 'Bearer'})
def decode(token):
    try:
        return int(jwt.decode(token, secret(), algorithms=['HS256'], issuer='task-api', options={'require':['sub','iat','exp','iss']})['sub'])
    except (jwt.InvalidTokenError, ValueError): raise unauthorized()
