from flask_restful import Resource
from models.filament import Filament
from security.jwt_utils import require_auth
from extensions import db

class MaterialTypeListResource(Resource):
  #method_decorators = [require_auth]

  @require_auth
  def get(self):
    results = db.session.query(Filament.material_type).distinct().order_by(Filament.material_type).all()
    return [r[0] for r in results], 200
