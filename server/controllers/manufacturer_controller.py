from flask_restful import Resource
from models.filament import Filament
from security.jwt_utils import require_auth
from extensions import db

class ManufacturerListResource(Resource):
  #method_decorators = [require_auth]

  @require_auth
  def get(self):
    results = db.session.query(Filament.manufacturer).distinct().order_by(Filament.manufacturer).all()
    return [r[0] for r in results], 200
