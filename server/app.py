from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_restful import Api
from config import Config
from extensions import db
from controllers.auth_controller import RegisterResource, LoginResource, MeResource, LogoutResource
from controllers.filament_controller import (
  FilamentListResource,
  FilamentResource
)
from controllers.manufacturer_controller import ManufacturerListResource
from controllers.material_type_controller import MaterialTypeListResource

def create_app(config_class=Config):
  app = Flask(__name__)
  app.config.from_object(config_class)

  CORS(app, resources={
    r'/api/*': {
      'origins': ['http://localhost:3000'],
      'methods': ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
      'allow_headers': ['Content-Type', 'Authorization']
    }
  })

  db.init_app(app)
  migrate = Migrate(app, db)

  api = Api(app)

  # Auth endpoints
  api.add_resource(RegisterResource, '/api/auth/register', '/signup')
  api.add_resource(LoginResource, '/api/auth/login', '/login')
  api.add_resource(MeResource, '/api/auth/me', '/me', '/check_session')
  api.add_resource(LogoutResource, '/api/auth/logout', '/logout')

  # Filament endpoints
  api.add_resource(FilamentListResource, '/api/filaments', '/api/filaments/')
  api.add_resource(FilamentResource, '/api/filaments/<int:filament_id>', '/api/filaments/<int:filament_id>/')
  api.add_resource(ManufacturerListResource, '/api/filaments/manufacturers', '/api/filaments/manufacturers/')
  api.add_resource(MaterialTypeListResource, '/api/filaments/material-types', '/api/filaments/material-types/')

  with app.app_context():
    db.create_all()

  return app

if __name__ == '__main__':
  app = create_app()
  app.run(debug=True, port=5555)
