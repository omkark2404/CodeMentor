import os
import secrets
import logging
import jwt
from flask_bcrypt import Bcrypt
import database
from datetime import datetime, timedelta, timezone

bcrypt = Bcrypt()
SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    # Local development only: an ephemeral key means tokens stop working on
    # restart. Set SECRET_KEY in the environment for any real deployment.
    SECRET_KEY = secrets.token_hex(32)
    logging.getLogger(__name__).warning(
        'SECRET_KEY not set; using an ephemeral development key. '
        'Set SECRET_KEY in the environment before deploying.'
    )

def register(username, password):
    hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
    return database.create_user(username, hashed_pw)

def login(username, password):
    user = database.get_user(username)
    if user and bcrypt.check_password_hash(user['password'], password):
        payload = {
            'user_id': user['id'],
            'exp': datetime.now(timezone.utc) + timedelta(hours=24)
        }
        return jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    return None

def verify_token(token):
    try:
        jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return True
    except Exception:
        return False

def get_user_id_from_token(token):
    data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
    return data['user_id']


