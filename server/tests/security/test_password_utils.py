"""Tests for password hashing and verification — security/password_utils.py."""
import pytest
from security.password_utils import hash_password, verify_password


@pytest.mark.parametrize("password", [
  "simple",
  "password123",
  "P@ssw0rd!",
  "with spaces and tabs\t",
  "unicode_тест",
  "a" * 72,  # bcrypt effective max length
  "!@#$%^&*()_+-=[]{}|;':\",./<>?",
])
def test_hash_password_returns_nonempty_string(password):
  result = hash_password(password)
  assert isinstance(result, str)
  assert len(result) > 0


@pytest.mark.parametrize("password", [
  "simple",
  "password123",
  "P@ssw0rd!",
])
def test_hash_password_is_unique_per_call(password):
  """Each call produces a different hash due to random salt."""
  assert hash_password(password) != hash_password(password)


@pytest.mark.parametrize("password", [
  "simple",
  "password123",
  "P@ssw0rd!",
  "with spaces",
  "unicode_тест",
])
def test_verify_password_correct(password):
  hashed = hash_password(password)
  assert verify_password(password, hashed) is True


@pytest.mark.parametrize("password, wrong_attempt", [
  ("correct", "wrong"),
  ("password", "PASSWORD"),
  ("abc", "abc "),
  ("test123", "test12"),
  ("exact", "exac"),
  ("case", "CASE"),
])
def test_verify_password_wrong_attempt(password, wrong_attempt):
  hashed = hash_password(password)
  assert verify_password(wrong_attempt, hashed) is False


@pytest.mark.parametrize("password", [
  "simple",
  "another_pass",
])
def test_hash_is_not_plaintext(password):
  hashed = hash_password(password)
  assert password not in hashed
