import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from extensions import db
from models.user import User
from models.filament import Filament
from security.password_utils import hash_password

FILAMENTS = [
  # ── Bambu Lab PLA Basic ──────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu White', 'color_hex': '#F5F5F5', 'td': 75.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Red', 'color_hex': '#E8272F', 'td': 8.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Blue', 'color_hex': '#2B57B8', 'td': 12.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Yellow', 'color_hex': '#F5D300', 'td': 22.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Green', 'color_hex': '#237C3C', 'td': 10.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Orange', 'color_hex': '#F58220', 'td': 15.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Pink', 'color_hex': '#E8647A', 'td': 18.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Purple', 'color_hex': '#7B3F9E', 'td': 5.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Bambu Gray', 'color_hex': '#808080', 'td': 20.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Jade White', 'color_hex': '#E8F4F0', 'td': 72.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Bambu Lab PLA Matte ──────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte White', 'color_hex': '#F0EDE8', 'td': 68.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Black', 'color_hex': '#222222', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Gray', 'color_hex': '#6E6E6E', 'td': 18.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Cobalt Blue', 'color_hex': '#3A5FA5', 'td': 10.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Forest Green', 'color_hex': '#3D7E4F', 'td': 8.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Brick Red', 'color_hex': '#B83232', 'td': 6.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Matte Sunflower', 'color_hex': '#D4B84A', 'td': 18.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Matte']},
  # ── Bambu Lab PLA Silk ───────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Silk Gold', 'color_hex': '#C8A832', 'td': 5.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Silk', 'Metallic']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Silk Silver', 'color_hex': '#BDBDBD', 'td': 8.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Silk', 'Metallic']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Silk Copper', 'color_hex': '#B87333', 'td': 4.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Silk', 'Metallic']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Silk Red', 'color_hex': '#C82828', 'td': 3.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Silk', 'Metallic']},
  # ── Bambu Lab PLA Metal ──────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Metal Iron Gray', 'color_hex': '#5A5A5A', 'td': 2.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Metallic', 'Matte']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Metal Bronze', 'color_hex': '#8C6239', 'td': 2.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Metallic', 'Matte']},
  # ── Bambu Lab PLA Glow ───────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'Glow Green', 'color_hex': '#A8D838', 'td': 45.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Glow-in-the-Dark']},
  # ── Bambu Lab PLA High Speed ─────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'HS White', 'color_hex': '#F5F5F5', 'td': 73.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['High-Speed']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PLA', 'color_name': 'HS Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['High-Speed']},
  # ── Bambu Lab PETG ───────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PETG', 'color_name': 'PETG White', 'color_hex': '#F8F8F8', 'td': 68.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PETG', 'color_name': 'PETG Black', 'color_hex': '#1C1C1C', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PETG', 'color_name': 'PETG Clear', 'color_hex': '#E8F0FF', 'td': 90.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Transparent']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PETG', 'color_name': 'PETG Red', 'color_hex': '#D4242C', 'td': 6.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PETG', 'color_name': 'PETG Blue', 'color_hex': '#2455A5', 'td': 10.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Bambu Lab ABS ────────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'ABS', 'color_name': 'ABS White', 'color_hex': '#F0F0F0', 'td': 58.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'ABS', 'color_name': 'ABS Black', 'color_hex': '#1E1E1E', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Bambu Lab', 'material_type': 'ABS', 'color_name': 'ABS Gray', 'color_hex': '#6E6E6E', 'td': 16.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Bambu Lab ASA ────────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'ASA', 'color_name': 'ASA White', 'color_hex': '#EEEEEE', 'td': 52.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'ASA', 'color_name': 'ASA Black', 'color_hex': '#1E1E1E', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'ASA', 'color_name': 'ASA Gray', 'color_hex': '#5A5A5A', 'td': 14.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant']},
  # ── Bambu Lab PA6-CF ─────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PA', 'color_name': 'PA6-CF Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 500, 'attributes': ['Carbon Fiber']},
  # ── Bambu Lab PC ─────────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'PC', 'color_name': 'PC Transparent', 'color_hex': '#EEF2FF', 'td': 88.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Transparent']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'PC', 'color_name': 'PC White', 'color_hex': '#F2F2F2', 'td': 55.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Bambu Lab TPU ────────────────────────────────────────────────────────────
  {'manufacturer': 'Bambu Lab', 'material_type': 'TPU', 'color_name': 'TPU White', 'color_hex': '#FAFAFA', 'td': 65.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'TPU', 'color_name': 'TPU Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'TPU', 'color_name': 'TPU Red', 'color_hex': '#CC2828', 'td': 5.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible']},
  {'manufacturer': 'Bambu Lab', 'material_type': 'TPU', 'color_name': 'TPU Natural', 'color_hex': '#F5F0E8', 'td': 70.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible', 'Transparent']},
  # ── Polymaker PolyLite PLA ───────────────────────────────────────────────────
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'True White', 'color_hex': '#FAFAFA', 'td': 82.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'Jet Black', 'color_hex': '#181818', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'Signal Red', 'color_hex': '#D92B2B', 'td': 7.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'Royal Blue', 'color_hex': '#1E4FA0', 'td': 9.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'Forest Green', 'color_hex': '#2E7D32', 'td': 8.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Polymaker PolyMax PLA ────────────────────────────────────────────────────
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'PolyMax White', 'color_hex': '#F8F8F8', 'td': 78.0, 'diameter': 1.75, 'spool_weight': 750, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PLA', 'color_name': 'PolyMax Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 750, 'attributes': []},
  # ── Polymaker PolyLite PETG ──────────────────────────────────────────────────
  {'manufacturer': 'Polymaker', 'material_type': 'PETG', 'color_name': 'PETG White', 'color_hex': '#F5F5F5', 'td': 70.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Polymaker', 'material_type': 'PETG', 'color_name': 'PETG Clear', 'color_hex': '#EEF2FF', 'td': 88.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Transparent']},
  # ── Polymaker PolySmooth PVB ─────────────────────────────────────────────────
  {'manufacturer': 'Polymaker', 'material_type': 'PVB', 'color_name': 'Natural Clear', 'color_hex': '#F2EEE0', 'td': 85.0, 'diameter': 1.75, 'spool_weight': 750, 'attributes': ['Transparent', 'Smoothable']},
  # ── Prusament PLA ────────────────────────────────────────────────────────────
  {'manufacturer': 'Prusament', 'material_type': 'PLA', 'color_name': 'Prusa Orange', 'color_hex': '#FA6831', 'td': 14.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Prusament', 'material_type': 'PLA', 'color_name': 'Galaxy Black', 'color_hex': '#1A1820', 'td': 1.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Sparkle']},
  {'manufacturer': 'Prusament', 'material_type': 'PLA', 'color_name': 'Azure Blue', 'color_hex': '#2980B9', 'td': 11.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Prusament PETG ───────────────────────────────────────────────────────────
  {'manufacturer': 'Prusament', 'material_type': 'PETG', 'color_name': 'Jet Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Prusament', 'material_type': 'PETG', 'color_name': 'Prusa Orange', 'color_hex': '#FA6831', 'td': 12.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Prusament', 'material_type': 'PETG', 'color_name': 'Transparent Clear', 'color_hex': '#EEF2FF', 'td': 90.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Transparent']},
  # ── Prusament ASA ────────────────────────────────────────────────────────────
  {'manufacturer': 'Prusament', 'material_type': 'ASA', 'color_name': 'Prusa Orange', 'color_hex': '#FA6831', 'td': 10.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant']},
  {'manufacturer': 'Prusament', 'material_type': 'ASA', 'color_name': 'Jet Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant']},
  {'manufacturer': 'Prusament', 'material_type': 'ASA', 'color_name': 'Galaxy Black', 'color_hex': '#1A1820', 'td': 1.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['UV Resistant', 'Sparkle']},
  # ── Hatchbox PLA ─────────────────────────────────────────────────────────────
  {'manufacturer': 'Hatchbox', 'material_type': 'PLA', 'color_name': 'True Red', 'color_hex': '#CC1111', 'td': 7.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Hatchbox', 'material_type': 'PLA', 'color_name': 'True White', 'color_hex': '#FAFAFA', 'td': 80.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Hatchbox', 'material_type': 'PLA', 'color_name': 'True Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Hatchbox', 'material_type': 'PLA', 'color_name': 'Wood Brown', 'color_hex': '#8B5A2B', 'td': 4.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Wood Fill']},
  {'manufacturer': 'Hatchbox', 'material_type': 'PLA', 'color_name': 'Silk Gold', 'color_hex': '#C8A832', 'td': 6.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Silk', 'Metallic']},
  # ── Hatchbox PETG ────────────────────────────────────────────────────────────
  {'manufacturer': 'Hatchbox', 'material_type': 'PETG', 'color_name': 'True White', 'color_hex': '#F8F8F8', 'td': 68.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'Hatchbox', 'material_type': 'PETG', 'color_name': 'True Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── Hatchbox ABS ─────────────────────────────────────────────────────────────
  {'manufacturer': 'Hatchbox', 'material_type': 'ABS', 'color_name': 'True White', 'color_hex': '#F0F0F0', 'td': 55.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── eSUN PLA+ ────────────────────────────────────────────────────────────────
  {'manufacturer': 'eSUN', 'material_type': 'PLA', 'color_name': 'Cold White', 'color_hex': '#F5F5F5', 'td': 77.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'eSUN', 'material_type': 'PLA', 'color_name': 'Solid Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'eSUN', 'material_type': 'PLA', 'color_name': 'Fire Engine Red', 'color_hex': '#CC2200', 'td': 6.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'eSUN', 'material_type': 'PLA', 'color_name': 'Peak Blue', 'color_hex': '#1E5FA0', 'td': 8.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── eSUN PETG ────────────────────────────────────────────────────────────────
  {'manufacturer': 'eSUN', 'material_type': 'PETG', 'color_name': 'Solid White', 'color_hex': '#F8F8F8', 'td': 72.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  {'manufacturer': 'eSUN', 'material_type': 'PETG', 'color_name': 'Solid Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': []},
  # ── eSUN TPU ─────────────────────────────────────────────────────────────────
  {'manufacturer': 'eSUN', 'material_type': 'TPU', 'color_name': 'TPU White', 'color_hex': '#FAFAFA', 'td': 62.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible']},
  {'manufacturer': 'eSUN', 'material_type': 'TPU', 'color_name': 'TPU Black', 'color_hex': '#1A1A1A', 'td': 0.0, 'diameter': 1.75, 'spool_weight': 1000, 'attributes': ['Flexible']},
]

def seed():
  app = create_app()
  with app.app_context():
    db.drop_all()
    db.create_all()

    admin = User(
      username='admin',
      email='admin@example.com',
      password_hash=hash_password('admin')
    )
    db.session.add(admin)

    for data in FILAMENTS:
      f = Filament(
        manufacturer=data['manufacturer'],
        material_type=data['material_type'],
        color_name=data['color_name'],
        color_hex=data['color_hex'],
        td=data.get('td'),
        diameter=data.get('diameter', 1.75),
        spool_weight=data.get('spool_weight', 1000)
      )
      f.attributes = data.get('attributes', [])
      db.session.add(f)

    db.session.commit()
    print(f'Seeded 1 user and {len(FILAMENTS)} filaments.')

if __name__ == '__main__':
  seed()
