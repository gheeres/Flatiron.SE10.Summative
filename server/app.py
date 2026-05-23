from flask_migrate import Migrate
from flask_restful import Api
from config import Config
from flask import Flask
from extensions import db
from controllers.auth_controller import LoginController, LogoutController, MeController, RegisterController
from controllers.filament_controller import FilamentController

def create_app(config_class=Config):
  app = Flask(__name__)
  app.config.from_object(config_class)
  
  db.init_app(app)  
  migrate = Migrate(app, db)
  
  api = Api(app)
  # Resources / Controllers
  # Users
  api.add_resource(RegisterController, '/api/auth/register', '/signup')
  api.add_resource(LoginController, '/api/auth/login', '/login')
  api.add_resource(LogoutController, '/api/auth/logout', '/logout')
  api.add_resource(MeController, '/api/auth/me', '/me')
  
  # Filaments Resource
  api.add_resource(FilamentController, '/api/filaments', '/api/filaments')
  
  with app.app_context():
    db.create_all()
  
  return app

if __name__ == "__main__":
  app = create_app()
  app.run(debug=True,port=5555)