"""Tests for authentication endpoints — register, login, and /me."""
import pytest

from extensions import db
from models.user import User
from security.password_utils import hash_password

REGISTER_URL = '/api/auth/register'
LOGIN_URL = '/api/auth/login'
ME_URL = '/api/auth/me'


@pytest.fixture(autouse=True)
def seed_existing_user(app, db_session):
  """Pre-populates an existing user for duplicate and login tests."""
  with app.app_context():
    user = User(
      username='existing',
      email='existing@test.com',
      password_hash=hash_password('correctpass')
    )
    db.session.add(user)
    db.session.commit()


def get_token(client, username='existing', password='correctpass'):
  resp = client.post(LOGIN_URL, json={'username': username, 'password': password})
  return resp.get_json().get('token')


# ── Register ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("username, email, password", [
  ('alice', 'alice@test.com', 'pass123'),
  ('bob_99', 'bob@test.org', 'hunter2'),
  ('carol', 'carol@example.net', 'C@r0l!'),
])
def test_register_success(client, username, email, password):
  resp = client.post(REGISTER_URL, json={'username': username, 'email': email, 'password': password})
  assert resp.status_code == 201
  data = resp.get_json()
  assert 'token' in data
  assert data['user']['username'] == username
  assert data['user']['email'] == email
  assert 'password_hash' not in data['user']


def test_register_returns_usable_token(client):
  resp = client.post(REGISTER_URL, json={'username': 'newuser', 'email': 'new@test.com', 'password': 'pass'})
  token = resp.get_json()['token']
  me_resp = client.get(ME_URL, headers={'Authorization': f'Bearer {token}'})
  assert me_resp.status_code == 200


@pytest.mark.parametrize("payload", [
  {'username': '',    'email': 'a@test.com',  'password': 'pass'},
  {'username': 'u',   'email': '',            'password': 'pass'},
  {'username': 'u',   'email': 'a@test.com',  'password': ''},
  {'email': 'a@test.com', 'password': 'pass'},
  {'username': 'u',   'password': 'pass'},
  {'username': 'u',   'email': 'a@test.com'},
  {},
])
def test_register_rejects_incomplete_payload(client, payload):
  resp = client.post(REGISTER_URL, json=payload)
  assert resp.status_code == 400


@pytest.mark.parametrize("username, email, expected_fragment", [
  ('existing', 'new@test.com', 'Username'),
  ('newuser',  'existing@test.com', 'Email'),
])
def test_register_rejects_duplicate_fields(client, username, email, expected_fragment):
  resp = client.post(REGISTER_URL, json={'username': username, 'email': email, 'password': 'pass'})
  assert resp.status_code == 409
  assert expected_fragment in resp.get_json()['error']


# ── Login ─────────────────────────────────────────────────────────────────────

def test_login_success(client):
  resp = client.post(LOGIN_URL, json={'username': 'existing', 'password': 'correctpass'})
  assert resp.status_code == 200
  data = resp.get_json()
  assert 'token' in data
  assert data['user']['username'] == 'existing'


def test_login_token_is_string(client):
  resp = client.post(LOGIN_URL, json={'username': 'existing', 'password': 'correctpass'})
  assert isinstance(resp.get_json()['token'], str)


@pytest.mark.parametrize("username, password, expected_status", [
  ('existing',  'wrongpassword', 401),
  ('nobody',    'correctpass',   401),
  ('',          'correctpass',   400),
  ('existing',  '',              400),
  ('EXISTING',  'correctpass',   401),  # case-sensitive username
])
def test_login_failures(client, username, password, expected_status):
  resp = client.post(LOGIN_URL, json={'username': username, 'password': password})
  assert resp.status_code == expected_status


@pytest.mark.parametrize("payload", [
  {'password': 'correctpass'},
  {'username': 'existing'},
  {},
])
def test_login_rejects_missing_fields(client, payload):
  resp = client.post(LOGIN_URL, json=payload)
  assert resp.status_code == 400


# ── /me ───────────────────────────────────────────────────────────────────────

def test_me_returns_current_user(client):
  token = get_token(client)
  resp = client.get(ME_URL, headers={'Authorization': f'Bearer {token}'})
  assert resp.status_code == 200
  assert resp.get_json()['user']['username'] == 'existing'


def test_me_response_excludes_password(client):
  token = get_token(client)
  resp = client.get(ME_URL, headers={'Authorization': f'Bearer {token}'})
  user_data = resp.get_json()['user']
  assert 'password_hash' not in user_data
  assert 'password' not in user_data


@pytest.mark.parametrize("auth_header, expected_status", [
  (None,                        401),
  ('Bearer invalid_token',      401),
  ('Token correctformat-wrong', 401),
  ('Bearer',                    401),
])
def test_me_rejects_invalid_auth(client, auth_header, expected_status):
  headers = {}
  if auth_header is not None:
    headers['Authorization'] = auth_header
  resp = client.get(ME_URL, headers=headers)
  assert resp.status_code == expected_status
