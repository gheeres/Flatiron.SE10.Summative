from flask_restful import Resource
from security.require import require_auth

# /filaments
class FilamentController(Resource):
  @require_auth
  def get(self):
    pass
  
  @require_auth
  def post(self):
    pass
  
  @require_auth
  def put(self):
    pass
  
  @require_auth
  def delete(self):
    pass
  