"""Tests for the User model — persistence, constraints, and serialization."""
import pytest
from sqlalchemy.exc import IntegrityError

from extensions import db
from models.user import User
from security.password_utils import hash_password


def make_user(username='testuser', email='test@example.com', password='pass'):
  return User(username=username, email=email, password_hash=hash_password(password))


# ── Creation ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("username, email", [
  ("alice", "alice@example.com"),
  ("bob_123", "bob@test.org"),
  ("user.with.dots", "dots@example.com"),
  ("x", "x@x.io"),
  ("admin_user_99", "admin99@corp.net"),
])
def test_create_user_persists_correctly(app, db_session, username, email):
  with app.app_context():
    user = make_user(username=username, email=email)
    db.session.add(user)
    db.session.commit()
    fetched = User.query.filter_by(username=username).first()
    assert fetched is not None
    assert fetched.email == email
    assert fetched.id is not None
    assert fetched.created_at is not None


# ── Constraints ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("dup_field, first_kwargs, second_kwargs", [
  (
    "username",
    {"username": "duplicate", "email": "first@example.com"},
    {"username": "duplicate", "email": "second@example.com"},
  ),
  (
    "email",
    {"username": "user_one", "email": "shared@example.com"},
    {"username": "user_two", "email": "shared@example.com"},
  ),
])
def test_unique_constraint_raises(app, db_session, dup_field, first_kwargs, second_kwargs):
  with app.app_context():
    db.session.add(make_user(**first_kwargs))
    db.session.commit()
    db.session.add(make_user(**second_kwargs))
    with pytest.raises(IntegrityError):
      db.session.commit()
    db.session.rollback()


# ── Serialization ─────────────────────────────────────────────────────────────

def test_to_dict_contains_expected_keys(app, db_session):
  with app.app_context():
    user = make_user()
    db.session.add(user)
    db.session.commit()
    result = user.to_dict()
    assert set(result.keys()) == {'id', 'username', 'email', 'created_at'}


@pytest.mark.parametrize("username, email", [
  ("alice", "alice@example.com"),
  ("bob", "bob@test.org"),
])
def test_to_dict_values_match_inputs(app, db_session, username, email):
  with app.app_context():
    user = make_user(username=username, email=email)
    db.session.add(user)
    db.session.commit()
    result = user.to_dict()
    assert result['username'] == username
    assert result['email'] == email
    assert isinstance(result['id'], int)


@pytest.mark.parametrize("sensitive_key", ["password_hash", "password", "_password", "hash"])
def test_to_dict_excludes_sensitive_fields(app, db_session, sensitive_key):
  with app.app_context():
    user = make_user()
    db.session.add(user)
    db.session.commit()
    assert sensitive_key not in user.to_dict()


def test_password_hash_differs_from_plaintext(app, db_session):
  with app.app_context():
    user = make_user(password='mypassword')
    db.session.add(user)
    db.session.commit()
    assert user.password_hash != 'mypassword'
    assert 'mypassword' not in user.password_hash
