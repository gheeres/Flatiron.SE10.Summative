from datetime import datetime
from extensions import db
import json

class Filament(db.Model):
  __tablename__ = "filaments"
  
  id = db.Column(db.Integer, primary_key=True)
  manufacturer = db.Column(db.String(100), nullable=False)
  material_type = db.Column(db.String(50), nullable=False)
  color_name = db.Column(db.String(100), nullable=False)
  color_hex = db.Column(db.String(7), nullable=False)
  td = db.Column(db.Float, nullable=True)
  diameter = db.Column(db.Float, default=1.75)
  spool_weight = db.Column(db.Integer, default=1000)
  _attributes = db.Column('attributes', db.Text, default='[]')
  created_at = db.Column(db.DateTime, default=datetime.utcnow)
  updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  
  
  @property
  def attributes(self):
    return json.loads(self._attributes or '[]')

  @attributes.setter
  def attributes(self, value):
    self._attributes = json.dumps(value)
      
  def to_dict(self):
    return {
      'id': self.id,
      'manufacturer': self.manufacturer,
      'material_type': self.material_type,
      'color_name': self.color_name,
      'color_hex': self.color_hex,
      'td': self.td,
      'diameter': self.diameter,
      'spool_weight': self.spool_weight,
      'attributes': self.attributes,
      'created_at': self.created_at.isoformat(),
      'updated_at': self.updated_at.isoformat()
    }    