from flask import request, session

from flask_restful import Resource
from models.user import User
from security.jwt_utils import generate_token
from security.password_utils import verify_password

# /register
class RegisterController(Resource):
  def post(self):
    pass

# /me
class MeController(Resource):
  def get(self):
    pass
    
# /login
class LoginController(Resource):
  def post(self):
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
      return { 'error': 'Username and password are required'}, 400
    
    user = User.query.filter_by(username = username).first()
    if not user or not verify_password(password, user.password_hash):
      return { 'error' : 'Invalid credentials'}, 401
    
    session['user_id'] = user.id
    token = generate_token(user.id, user.username)
    print (f"Token: {token}")
    
    # Custom Header: Auth-Type: jwt|session  
    auth_type = request.headers.get('Auth-Type')
    if auth_type == 'jwt':
      return { 'token': token, 'user': user.to_dict() }, 200
    
    return user.to_dict(), 200
    

# /logout
class LogoutController(Resource):
  def delete(self):
    pass    
    