import jwt
from functools import wraps
from flask import current_app, jsonify, make_response, request, session
from models.user import User

def require_auth(f):
  @wraps(f)
  def decorated(*args, **kwargs):
    auth_type = request.headers('Auth-Type')
    
    def get_session_user():
      user_id = session.get('user_id')
      if user_id:
        return User.query.get(user_id)
      return None

    def get_jwt_user():
      auth_header = request.headers.get('Authorization')
      if not auth_header or not auth_header.startswith('Bearer '):
        return None, make_response(jsonify({'error': 'Missing or invalid authorization header'}), 401)
      
      # Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJ1c2VybmFtZSI6ImFkbWluIiwiZXhwIjoxNzc5MzA2MDExLCJpYXQiOjE3NzkzMDI0MTF9.zMJAOUIx8pQHxMSvSBF0kksp38zS_fDTR7wTfskIpuo
      token = auth_header.split(' ')[1]
      try:
        payload = jwt.decode(token, current_app['JWT_SECRET_KEY'], algorithm = 'HS256')
        return {
          'id': payload["user_id"],
          'username': payload["username"]
        }
      except jwt.ExpiredSignatureError:
        return None, make_response(jsonify({'error': 'Token has expired'}), 401)
      except jwt.InvalidTokenError:
        return None, make_response(jsonify({'error': 'Invalid token'}), 401)
          
    
    if auth_type == 'session':
      user = get_session_user()
      if not user:
        return make_response({'error': 'Unauthorized: Session missing or invalid'}, 401)
    elif auth_type == 'jwt':
      user = get_jwt_user()
      if not user:
        return make_response({'error': 'Unauthorized: Session missing or invalid'}, 401)
    
    request.user_id = user.id
    request.username = user.username
    return f(*args, **kwargs)  
  
  return decorated