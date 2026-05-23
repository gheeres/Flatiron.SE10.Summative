import pytest
from sqlalchemy.pool import StaticPool

from app import create_app
from config import Config
from extensions import db as _db


class TestConfig(Config):
  TESTING = True
  SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
  SQLALCHEMY_ENGINE_OPTIONS = {
    'connect_args': {'check_same_thread': False},
    'poolclass': StaticPool,
  }
  JWT_SECRET_KEY = 'test-jwt-secret'
  SECRET_KEY = 'test-secret'


@pytest.fixture(scope='session')
def app():
  return create_app(TestConfig)


@pytest.fixture(scope='function')
def db_session(app):
  with app.app_context():
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


@pytest.fixture(scope='function')
def client(app, db_session):
  with app.test_client() as c:
    yield c
