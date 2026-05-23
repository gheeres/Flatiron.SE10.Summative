"""Tests for the Filament model — persistence, attributes JSON, and serialization."""
import pytest

from extensions import db
from models.filament import Filament


REQUIRED_FIELDS = {
  'manufacturer': 'Test Brand',
  'material_type': 'PLA',
  'color_name': 'Test White',
  'color_hex': '#FFFFFF',
}

ALL_FIELDS = {
  **REQUIRED_FIELDS,
  'td': 75.0,
  'diameter': 1.75,
  'spool_weight': 1000,
}


def make_filament(**overrides):
  data = {**ALL_FIELDS, **overrides}
  f = Filament(**{k: v for k, v in data.items() if k != 'attributes'})
  f.attributes = overrides.get('attributes', [])
  return f


# ── Creation ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("material_type", [
  'PLA', 'PETG', 'ABS', 'ASA', 'TPU', 'PA', 'PC', 'PVB', 'HIPS', 'PVA',
])
def test_create_filament_all_material_types(app, db_session, material_type):
  with app.app_context():
    f = Filament(manufacturer='Brand', material_type=material_type, color_name='Color', color_hex='#000000')
    f.attributes = []
    db.session.add(f)
    db.session.commit()
    assert Filament.query.filter_by(material_type=material_type).count() == 1


@pytest.mark.parametrize("color_hex", [
  '#000000', '#FFFFFF', '#FF5733', '#1A2B3C', '#AABBCC',
])
def test_create_filament_various_hex_colors(app, db_session, color_hex):
  with app.app_context():
    f = make_filament(color_hex=color_hex)
    db.session.add(f)
    db.session.commit()
    assert Filament.query.first().color_hex == color_hex


# ── Attributes JSON column ────────────────────────────────────────────────────

@pytest.mark.parametrize("attributes", [
  [],
  ['Matte'],
  ['Silk', 'Metallic'],
  ['Transparent', 'High-Speed', 'UV Resistant'],
  ['Carbon Fiber', 'Flexible', 'Glow-in-the-Dark', 'Sparkle', 'Wood Fill'],
])
def test_attributes_roundtrip_through_db(app, db_session, attributes):
  with app.app_context():
    f = make_filament(attributes=attributes)
    db.session.add(f)
    db.session.commit()
    fetched = Filament.query.first()
    assert fetched.attributes == attributes


def test_attributes_default_is_empty_list(app, db_session):
  with app.app_context():
    f = Filament(manufacturer='Brand', material_type='PLA', color_name='X', color_hex='#000000')
    db.session.add(f)
    db.session.commit()
    assert Filament.query.first().attributes == []


def test_attributes_can_be_updated(app, db_session):
  with app.app_context():
    f = make_filament(attributes=['Matte'])
    db.session.add(f)
    db.session.commit()
    f.attributes = ['Silk', 'Metallic']
    db.session.commit()
    assert Filament.query.first().attributes == ['Silk', 'Metallic']


# ── Numeric field validation ──────────────────────────────────────────────────

@pytest.mark.parametrize("td, diameter, spool_weight", [
  (0.0, 1.75, 1000),
  (50.5, 1.75, 500),
  (100.0, 2.85, 250),
  (None, 1.75, 750),
  (12.3, 2.85, 1000),
])
def test_numeric_fields_persist_correctly(app, db_session, td, diameter, spool_weight):
  with app.app_context():
    f = make_filament(td=td, diameter=diameter, spool_weight=spool_weight)
    db.session.add(f)
    db.session.commit()
    fetched = Filament.query.first()
    assert fetched.td == td
    assert fetched.diameter == diameter
    assert fetched.spool_weight == spool_weight


# ── Defaults ─────────────────────────────────────────────────────────────────

def test_default_diameter_is_175(app, db_session):
  with app.app_context():
    f = Filament(**REQUIRED_FIELDS)
    f.attributes = []
    db.session.add(f)
    db.session.commit()
    assert Filament.query.first().diameter == 1.75


def test_default_spool_weight_is_1000(app, db_session):
  with app.app_context():
    f = Filament(**REQUIRED_FIELDS)
    f.attributes = []
    db.session.add(f)
    db.session.commit()
    assert Filament.query.first().spool_weight == 1000


# ── Serialization ─────────────────────────────────────────────────────────────

EXPECTED_KEYS = {
  'id', 'manufacturer', 'material_type', 'color_name', 'color_hex',
  'td', 'diameter', 'spool_weight', 'attributes', 'created_at', 'updated_at',
}

def test_to_dict_contains_all_expected_keys(app, db_session):
  with app.app_context():
    f = make_filament(attributes=['Matte'])
    db.session.add(f)
    db.session.commit()
    assert set(f.to_dict().keys()) == EXPECTED_KEYS


@pytest.mark.parametrize("field, value", [
  ('manufacturer', 'Test Brand'),
  ('material_type', 'PLA'),
  ('color_name', 'Test White'),
  ('color_hex', '#FFFFFF'),
  ('td', 75.0),
  ('diameter', 1.75),
  ('spool_weight', 1000),
])
def test_to_dict_values_match_inputs(app, db_session, field, value):
  with app.app_context():
    f = make_filament()
    db.session.add(f)
    db.session.commit()
    assert f.to_dict()[field] == value


def test_to_dict_attributes_matches_set_value(app, db_session):
  with app.app_context():
    attrs = ['Silk', 'Transparent']
    f = make_filament(attributes=attrs)
    db.session.add(f)
    db.session.commit()
    assert f.to_dict()['attributes'] == attrs


def test_to_dict_timestamps_are_strings(app, db_session):
  with app.app_context():
    f = make_filament()
    db.session.add(f)
    db.session.commit()
    result = f.to_dict()
    assert isinstance(result['created_at'], str)
    assert isinstance(result['updated_at'], str)
