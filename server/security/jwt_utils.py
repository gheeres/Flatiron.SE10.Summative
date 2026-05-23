import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app, make_response, session
from models.user import User

def generate_token(user_id, username):
  payload = {
    'user_id': user_id,
    'username': username,
    'exp': datetime.utcnow() + timedelta(hours=1),
    'iat': datetime.utcnow()
  }
  return jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')

def decode_token(token):
  return jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])

def require_auth(f):
  @wraps(f)
  def decorated(*args, **kwargs):
    auth_type = request.headers.get('Auth-Type')

    # Helper function to validate JWT token and return user or error response
    def get_jwt_user_or_error():
      auth_header = request.headers.get('Authorization')
      if not auth_header or not auth_header.startswith('Bearer '):
        return None, make_response(jsonify({'error': 'Missing or invalid authorization header'}), 401)
      
      token = auth_header.split(' ')[1]
      try:
        payload = decode_token(token)
        class JWTUser:
          def __init__(self, user_id, username):
            self.id = user_id
            self.username = username
        return JWTUser(payload['user_id'], payload['username']), None
      except jwt.ExpiredSignatureError:
        return None, make_response(jsonify({'error': 'Token has expired'}), 401)
      except jwt.InvalidTokenError:
        return None, make_response(jsonify({'error': 'Invalid token'}), 401)

    # Helper to check session
    def get_session_user():
      user_id = session.get('user_id')
      if user_id:
        return User.query.get(user_id)
      return None

    if auth_type == 'session':
      user = get_session_user()
      if not user:
        return make_response(jsonify({'error': 'Unauthorized: Session missing or invalid'}), 401)
    elif auth_type == 'jwt':
      user, error = get_jwt_user_or_error()
      if error:
        return error
    else:
      # Default: JWT, fallback to session
      user, error = get_jwt_user_or_error()
      if not user:
        user = get_session_user()
        if not user:
          return error

    request.user_id = user.id
    request.username = user.username
    return f(*args, **kwargs)
  return decorated
