"""Tests for JWT token generation, decoding, and the require_auth decorator."""
import pytest
import jwt
from datetime import datetime, timedelta, timezone

from security.jwt_utils import generate_token, decode_token


# ── Token generation ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("user_id, username", [
  (1, "admin"),
  (42, "testuser"),
  (999, "user_with_underscores"),
  (1, "a"),
])
def test_generate_token_returns_string(app, user_id, username):
  with app.app_context():
    token = generate_token(user_id, username)
    assert isinstance(token, str)
    assert len(token) > 0


@pytest.mark.parametrize("user_id, username", [
  (1, "admin"),
  (42, "testuser"),
  (7, "alice"),
])
def test_token_payload_contains_correct_claims(app, user_id, username):
  with app.app_context():
    token = generate_token(user_id, username)
    payload = decode_token(token)
    assert payload['user_id'] == user_id
    assert payload['username'] == username
    assert 'exp' in payload
    assert 'iat' in payload


def test_token_expiry_is_in_future(app):
  with app.app_context():
    token = generate_token(1, 'admin')
    payload = decode_token(token)
    assert payload['exp'] > datetime.now(timezone.utc).timestamp()


# ── Token decoding ────────────────────────────────────────────────────────────

def test_decode_expired_token_raises(app):
  with app.app_context():
    payload = {
      'user_id': 1,
      'username': 'admin',
      'exp': datetime.utcnow() - timedelta(seconds=1),
      'iat': datetime.utcnow() - timedelta(hours=2),
    }
    expired_token = jwt.encode(payload, app.config['JWT_SECRET_KEY'], algorithm='HS256')
    with pytest.raises(jwt.ExpiredSignatureError):
      decode_token(expired_token)


@pytest.mark.parametrize("bad_token", [
  "not.a.valid.jwt",
  "totally-wrong",
  "",
  "eyJhbGciOiJIUzI1NiJ9.e30.TAMPERED",
])
def test_decode_invalid_token_raises(app, bad_token):
  with app.app_context():
    with pytest.raises(jwt.InvalidTokenError):
      decode_token(bad_token)


def test_decode_token_tampered_signature_raises(app):
  with app.app_context():
    token = generate_token(1, 'admin')
    tampered = token[:-6] + 'XXXXXX'
    with pytest.raises(jwt.InvalidTokenError):
      decode_token(tampered)


def test_decode_token_wrong_secret_raises(app):
  with app.app_context():
    payload = {
      'user_id': 1,
      'username': 'admin',
      'exp': datetime.utcnow() + timedelta(hours=1),
      'iat': datetime.utcnow(),
    }
    token_wrong_secret = jwt.encode(payload, 'completely-different-secret', algorithm='HS256')
    with pytest.raises(jwt.InvalidSignatureError):
      decode_token(token_wrong_secret)


# ── require_auth decorator ────────────────────────────────────────────────────

@pytest.mark.parametrize("auth_header", [
  None,
  "",
  "Token abc123",
  "bearer valid-looking",
  "BearerNoSpace token",
])
def test_require_auth_rejects_malformed_header(client, db_session, auth_header):
  headers = {}
  if auth_header is not None:
    headers['Authorization'] = auth_header
  response = client.get('/api/filaments/', headers=headers)
  assert response.status_code == 401


def test_require_auth_rejects_invalid_token(client, db_session):
  response = client.get('/api/filaments/', headers={'Authorization': 'Bearer not_a_real_token'})
  assert response.status_code == 401


def test_require_auth_rejects_expired_token(app, client, db_session):
  with app.app_context():
    payload = {
      'user_id': 1,
      'username': 'admin',
      'exp': datetime.utcnow() - timedelta(seconds=1),
      'iat': datetime.utcnow() - timedelta(hours=2),
    }
    expired = jwt.encode(payload, app.config['JWT_SECRET_KEY'], algorithm='HS256')
  response = client.get('/api/filaments/', headers={'Authorization': f'Bearer {expired}'})
  assert response.status_code == 401


def test_require_auth_passes_with_valid_token(app, client, db_session):
  with app.app_context():
    token = generate_token(1, 'testuser')
  response = client.get('/api/filaments/', headers={'Authorization': f'Bearer {token}'})
  assert response.status_code == 200
