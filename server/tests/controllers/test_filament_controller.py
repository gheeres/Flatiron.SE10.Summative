"""Tests for filament CRUD endpoints — list, get, create, update, delete, metadata."""
import pytest

from extensions import db
from models.filament import Filament
from models.user import User
from security.password_utils import hash_password

BASE = '/api/filaments/'


VALID_PAYLOAD = {
  'manufacturer': 'Test Brand',
  'material_type': 'PLA',
  'color_name': 'Test White',
  'color_hex': '#FFFFFF',
  'td': 75.0,
  'diameter': 1.75,
  'spool_weight': 1000,
  'attributes': ['Matte'],
}


@pytest.fixture(autouse=True)
def seed_user(app, db_session):
  with app.app_context():
    user = User(username='tester', email='tester@test.com', password_hash=hash_password('testpass'))
    db.session.add(user)
    db.session.commit()
    yield user.id


@pytest.fixture
def auth_headers(client, seed_user):
  resp = client.post('/api/auth/login', json={'username': 'tester', 'password': 'testpass'})
  assert resp.status_code == 200, f'Login failed: {resp.get_json()}'
  token = resp.get_json()['token']
  return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def seeded_filaments(app, db_session):
  with app.app_context():
    rows = [
      Filament(manufacturer='Brand A', material_type='PLA',  color_name='White', color_hex='#FFFFFF', td=75.0),
      Filament(manufacturer='Brand A', material_type='PETG', color_name='Black', color_hex='#000000', td=0.0),
      Filament(manufacturer='Brand B', material_type='PLA',  color_name='Red',   color_hex='#FF0000', td=8.0),
    ]
    rows[0].attributes = ['Matte']
    rows[1].attributes = []
    rows[2].attributes = ['Silk', 'Metallic']
    for f in rows:
      db.session.add(f)
    db.session.commit()
    return [f.id for f in rows]


# ── Auth guard ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("method, path", [
  ('get',    BASE),
  ('post',   BASE),
  ('get',    f'{BASE}1'),
  ('put',    f'{BASE}1'),
  ('delete', f'{BASE}1'),
  ('get',    f'{BASE}manufacturers'),
  ('get',    f'{BASE}material-types'),
])
def test_all_endpoints_require_auth(client, method, path):
  resp = getattr(client, method)(path)
  assert resp.status_code == 401


# ── GET all ───────────────────────────────────────────────────────────────────

def test_get_all_returns_200_with_list(client, auth_headers, seeded_filaments):
  resp = client.get(BASE, headers=auth_headers)
  assert resp.status_code == 200
  assert len(resp.get_json()) == 3


def test_get_all_empty_returns_empty_list(client, auth_headers):
  resp = client.get(BASE, headers=auth_headers)
  assert resp.status_code == 200
  assert resp.get_json() == []


@pytest.mark.parametrize("param, value, expected_count", [
  ('material_type', 'PLA',     2),
  ('material_type', 'PETG',    1),
  ('material_type', 'ABS',     0),
  ('manufacturer',  'Brand A', 2),
  ('manufacturer',  'Brand B', 1),
  ('manufacturer',  'Nobody',  0),
])
def test_get_all_filters_by_query_param(client, auth_headers, seeded_filaments, param, value, expected_count):
  resp = client.get(BASE, query_string={param: value}, headers=auth_headers)
  assert resp.status_code == 200
  assert len(resp.get_json()) == expected_count


def test_get_all_response_shape(client, auth_headers, seeded_filaments):
  resp = client.get(BASE, headers=auth_headers)
  item = resp.get_json()[0]
  expected_keys = {'id', 'manufacturer', 'material_type', 'color_name', 'color_hex',
                   'td', 'diameter', 'spool_weight', 'attributes', 'created_at', 'updated_at'}
  assert expected_keys == set(item.keys())


# ── GET single ────────────────────────────────────────────────────────────────

def test_get_single_returns_correct_filament(client, auth_headers, seeded_filaments):
  fid = seeded_filaments[0]
  resp = client.get(f'{BASE}{fid}', headers=auth_headers)
  assert resp.status_code == 200
  assert resp.get_json()['id'] == fid


@pytest.mark.parametrize("bad_id", [9999, 0])
def test_get_single_nonexistent_returns_404(client, auth_headers, bad_id):
  resp = client.get(f'{BASE}{bad_id}', headers=auth_headers)
  assert resp.status_code == 404


# ── POST ─────────────────────────────────────────────────────────────────────

def test_create_filament_returns_201_and_body(client, auth_headers):
  resp = client.post(BASE, json=VALID_PAYLOAD, headers=auth_headers)
  assert resp.status_code == 201
  data = resp.get_json()
  assert data['manufacturer'] == 'Test Brand'
  assert data['attributes'] == ['Matte']
  assert 'id' in data


def test_create_filament_persists_to_db(client, auth_headers):
  client.post(BASE, json=VALID_PAYLOAD, headers=auth_headers)
  list_resp = client.get(BASE, headers=auth_headers)
  assert len(list_resp.get_json()) == 1


@pytest.mark.parametrize("missing_field", [
  'manufacturer', 'material_type', 'color_name', 'color_hex',
])
def test_create_filament_rejects_missing_required_field(client, auth_headers, missing_field):
  payload = {k: v for k, v in VALID_PAYLOAD.items() if k != missing_field}
  resp = client.post(BASE, json=payload, headers=auth_headers)
  assert resp.status_code == 400


def test_create_filament_applies_defaults(client, auth_headers):
  minimal = {'manufacturer': 'Brand', 'material_type': 'PLA', 'color_name': 'White', 'color_hex': '#FFF'}
  resp = client.post(BASE, json=minimal, headers=auth_headers)
  assert resp.status_code == 201
  data = resp.get_json()
  assert data['diameter'] == 1.75
  assert data['spool_weight'] == 1000
  assert data['attributes'] == []


@pytest.mark.parametrize("attributes", [
  [],
  ['Matte'],
  ['Silk', 'Metallic', 'High-Speed'],
])
def test_create_filament_stores_attributes(client, auth_headers, attributes):
  payload = {**VALID_PAYLOAD, 'attributes': attributes}
  resp = client.post(BASE, json=payload, headers=auth_headers)
  assert resp.status_code == 201
  assert resp.get_json()['attributes'] == attributes


# ── PUT ──────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("field, new_value", [
  ('color_name',   'Updated Name'),
  ('color_hex',    '#123456'),
  ('td',           50.0),
  ('manufacturer', 'New Brand'),
  ('material_type','PETG'),
  ('spool_weight', 500),
  ('diameter',     2.85),
])
def test_update_single_field(client, auth_headers, seeded_filaments, field, new_value):
  fid = seeded_filaments[0]
  resp = client.put(f'{BASE}{fid}', json={field: new_value}, headers=auth_headers)
  assert resp.status_code == 200
  assert resp.get_json()[field] == new_value


def test_update_attributes(client, auth_headers, seeded_filaments):
  fid = seeded_filaments[0]
  resp = client.put(f'{BASE}{fid}', json={'attributes': ['Silk', 'Transparent']}, headers=auth_headers)
  assert resp.status_code == 200
  assert resp.get_json()['attributes'] == ['Silk', 'Transparent']


def test_update_does_not_affect_other_filaments(client, auth_headers, seeded_filaments):
  fid_to_update = seeded_filaments[0]
  fid_unchanged = seeded_filaments[1]
  original_name = client.get(f'{BASE}{fid_unchanged}', headers=auth_headers).get_json()['color_name']
  client.put(f'{BASE}{fid_to_update}', json={'color_name': 'Changed'}, headers=auth_headers)
  assert client.get(f'{BASE}{fid_unchanged}', headers=auth_headers).get_json()['color_name'] == original_name


@pytest.mark.parametrize("bad_id", [9999, 0])
def test_update_nonexistent_returns_404(client, auth_headers, bad_id):
  resp = client.put(f'{BASE}{bad_id}', json={'color_name': 'X'}, headers=auth_headers)
  assert resp.status_code == 404


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_removes_filament(client, auth_headers, seeded_filaments):
  fid = seeded_filaments[0]
  del_resp = client.delete(f'{BASE}{fid}', headers=auth_headers)
  assert del_resp.status_code == 200
  get_resp = client.get(f'{BASE}{fid}', headers=auth_headers)
  assert get_resp.status_code == 404


def test_delete_reduces_list_count(client, auth_headers, seeded_filaments):
  fid = seeded_filaments[0]
  client.delete(f'{BASE}{fid}', headers=auth_headers)
  assert len(client.get(BASE, headers=auth_headers).get_json()) == 2


@pytest.mark.parametrize("bad_id", [9999, 0])
def test_delete_nonexistent_returns_404(client, auth_headers, bad_id):
  resp = client.delete(f'{BASE}{bad_id}', headers=auth_headers)
  assert resp.status_code == 404


# ── Metadata endpoints ────────────────────────────────────────────────────────

def test_get_manufacturers_returns_sorted_list(client, auth_headers, seeded_filaments):
  resp = client.get(f'{BASE}manufacturers', headers=auth_headers)
  assert resp.status_code == 200
  data = resp.get_json()
  assert 'Brand A' in data
  assert 'Brand B' in data
  assert data == sorted(data)


def test_get_material_types_returns_sorted_list(client, auth_headers, seeded_filaments):
  resp = client.get(f'{BASE}material-types', headers=auth_headers)
  assert resp.status_code == 200
  data = resp.get_json()
  assert 'PLA' in data
  assert 'PETG' in data
  assert data == sorted(data)


def test_get_manufacturers_empty_when_no_filaments(client, auth_headers):
  resp = client.get(f'{BASE}manufacturers', headers=auth_headers)
  assert resp.status_code == 200
  assert resp.get_json() == []


def test_get_manufacturers_no_duplicates(client, auth_headers, seeded_filaments):
  resp = client.get(f'{BASE}manufacturers', headers=auth_headers)
  data = resp.get_json()
  assert len(data) == len(set(data))
