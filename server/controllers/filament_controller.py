from flask import request
from flask_restful import Resource
from models.filament import Filament
from security.jwt_utils import require_auth
from extensions import db

class FilamentListResource(Resource):
  #method_decorators = [require_auth]
  
  @require_auth
  def get(self):
    manufacturer = request.args.get('manufacturer')
    material_type = request.args.get('material_type')

    query = Filament.query
    if manufacturer:
      query = query.filter(Filament.manufacturer.ilike(f'%{manufacturer}%'))
    if material_type:
      query = query.filter_by(material_type=material_type)

    filaments = query.order_by(Filament.manufacturer, Filament.material_type, Filament.color_name).all()
    return [f.to_dict() for f in filaments], 200

  @require_auth
  def post(self):
    data = request.get_json() or {}

    required = ['manufacturer', 'material_type', 'color_name', 'color_hex']
    for field in required:
      if not data.get(field):
        return {'error': f'{field} is required'}, 400

    filament = Filament(
      manufacturer=data['manufacturer'],
      material_type=data['material_type'],
      color_name=data['color_name'],
      color_hex=data['color_hex'],
      td=data.get('td'),
      diameter=data.get('diameter', 1.75),
      spool_weight=data.get('spool_weight', 1000)
    )
    filament.attributes = data.get('attributes', [])

    db.session.add(filament)
    db.session.commit()
    return filament.to_dict(), 201

class FilamentResource(Resource):
  #method_decorators = [require_auth]

  @require_auth
  def get(self, filament_id):
    filament = Filament.query.get_or_404(filament_id)
    return filament.to_dict(), 200

  @require_auth
  def put(self, filament_id):
    filament = Filament.query.get_or_404(filament_id)
    data = request.get_json() or {}

    for field in ['manufacturer', 'material_type', 'color_name', 'color_hex', 'td', 'diameter', 'spool_weight']:
      if field in data:
        setattr(filament, field, data[field])

    if 'attributes' in data:
      filament.attributes = data['attributes']

    db.session.commit()
    return filament.to_dict(), 200

  @require_auth
  def delete(self, filament_id):
    filament = Filament.query.get_or_404(filament_id)
    db.session.delete(filament)
    db.session.commit()
    return {'message': 'Filament deleted successfully'}, 200
