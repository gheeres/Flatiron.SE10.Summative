from flask import request, session
from flask_restful import Resource
from models.user import User
from security.password_utils import hash_password, verify_password
from security.jwt_utils import generate_token, require_auth
from extensions import db

class RegisterResource(Resource):
  def post(self):
    data = request.get_json() or {}
    username = data.get('username', '')
    if isinstance(username, str):
      username = username.strip()
    email = data.get('email', '')
    if isinstance(email, str):
      email = email.strip()
    password = data.get('password', '')

    if not username or not email or not password:
      return {'error': 'Username, email, and password are required'}, 400

    if User.query.filter_by(username=username).first():
      return {'error': 'Username already taken'}, 409

    if User.query.filter_by(email=email).first():
      return {'error': 'Email already registered'}, 409

    user = User(
      username=username,
      email=email,
      password_hash=hash_password(password)
    )
    db.session.add(user)
    db.session.commit()

    session['user_id'] = user.id
    auth_type = request.headers.get('Auth-Type')
    token = generate_token(user.id, user.username)

    if auth_type == 'session':
      return user.to_dict(), 201
    else:
      return {'token': token, 'user': user.to_dict()}, 201

class LoginResource(Resource):
  def post(self):
    data = request.get_json() or {}
    username = data.get('username', '')
    if isinstance(username, str):
      username = username.strip()
    password = data.get('password', '')

    if not username or not password:
      return {'error': 'Username and password are required'}, 400

    user = User.query.filter_by(username=username).first()
    if not user or not verify_password(password, user.password_hash):
      return {'error': 'Invalid credentials'}, 401

    session['user_id'] = user.id
    auth_type = request.headers.get('Auth-Type')
    token = generate_token(user.id, user.username)

    if auth_type == 'session':
      return user.to_dict(), 200
    else:
      return {'token': token, 'user': user.to_dict()}, 200

class MeResource(Resource):
  # method_decorators = [require_auth]

  @require_auth
  def get(self):
    user = User.query.get(request.user_id)
    if not user:
      return {'error': 'User not found'}, 404

    response = user.to_dict()
    response['user'] = user.to_dict()
    return response, 200

class LogoutResource(Resource):
  # method_decorators = [require_auth]

  @require_auth
  def delete(self):
    session.pop('user_id', None)
    return {}, 200
