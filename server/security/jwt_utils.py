import jwt
from datetime import datetime, timedelta
from flask import current_app

def generate_token(user_id, username):
  payload = {
    'user_id': user_id,
    'username': username,
    'exp': datetime.utcnow() + timedelta(hours = 1),
    'iat': datetime.utcnow()
  }
  
  return jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm = 'HS256')