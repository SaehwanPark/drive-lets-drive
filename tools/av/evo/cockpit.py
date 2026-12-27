"""Raked seat to the right of centre, carbon dash, rotary controls and live instruments."""

from kit import block, lathe, rail, mount, material
from arches import HANDS
from surface import steps, cubic
from math import pi, sin


def seat(spec, body, m, raised):
  eye = spec['cameras']['Eye']
  x = -eye[0]
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  trim = mount('InnerTrim', parent=cabin)
  m.update(
    lime=material('Limiter', 0xBDD83B, 0.51, 0, 0x445112),
    rose=material('Cancel', 0xFB408A, 0.316),
    navy=material('Switch', 0x4458D9, 0.291),
  )
  block('Cushion', (0, -0.597, -0.141), (0.406, 0.139, 0.613), m['hide'], cabin, 0.064)
  block('ShellSeat', (0, -0.291, 0.229), (0.344, 0.524, 0.069), m['fabric'], cabin, 0.031, (-0.149, 0, 0))
  block('SeatTop', (0, -0.036, 0.193), (0.278, 0.208, 0.077), m['hide'], cabin, 0.036)
  block('Tray', (x, -0.499, -0.646), (0.773, 0.409, 0.354), m['carbon'], trim, 0.087)
  block('Dash', (x, -0.304, -0.735), (0.868, 0.142, 0.236), m['fabric'], trim, 0.043)
  block('Footwall', (x, -0.698, -0.333), (0.76, 0.036, 1.122), m['gasket'], trim, 0.012)
  block('InsideRoof', (x, 0.161, -0.02), (0.588, 0.038, 0.473), m['hide'], trim, 0.016)
  for s, k in HANDS:
    rail(
      'Strap' + k,
      [
        (s * 0.07, 0.025, 0.203),
        (s * 0.105, -0.03, 0.164),
        (s * 0.137, -0.29, 0.128),
        (s * 0.142, -0.548, -0.163),
      ],
      0.018,
      m['hot'],
      cabin,
    )
    block('SeatLeg' + k, (s * 0.186, -0.458, -0.158), (0.066, 0.264, 0.583), m['hide'], cabin, 0.029)
    block(
      'CockpitSide' + k, (x + s * 0.388, -0.428, -0.165), (0.073, 0.456, 1.169), m['carbon'], trim, 0.035
    )
    curve = [
      (0.395, -0.264, -0.763),
      (0.39, -0.142, -0.639),
      (0.331, 0.059, -0.404),
      (0.257, 0.151, -0.295),
    ]
    post = [(x + s * r, y, z) for r, y, z in [cubic(curve, u) for u in steps(26)]]
    rail('Seal' + k, post, 0.022 if raised else 0.029, m['hide'], trim)
    rail(
      'CornerTrim' + k,
      [(a + s * 0.023, y - 0.014, z + 0.002) for a, y, z in post],
      0.009,
      m['graphite'],
      trim,
    )
    rail(
      'DoorFrame' + k,
      [(x + s * 0.336, -0.171, 0.056), (x + s * 0.339, -0.158, -0.252), (x + s * 0.359, -0.205, -0.692)],
      0.031,
      m['graphite'],
      trim,
    )
    block(
      'Box' + k,
      (x + s * 0.293, -0.307, -0.596),
      (0.167, 0.188, 0.183),
      m['liner'],
      trim,
      0.024,
      (-0.236, 0, 0),
    )
    for j in range(6):
      at = x + s * (0.256 + 0.054 * (j % 2))
      y = -0.263 - (j // 2) * 0.041
      z = -0.484 + (j // 2) * 0.01
      lathe(
        'Breaker' + k + str(j),
        [(z - 0.035, 0.011), (z, 0.011), (z, 0.008), (z - 0.003, 0.002)],
        m[['dark', 'rim', 'pin', 'dark', 'cool', 'hot'][j]],
        trim,
        2,
        (at, y, 0),
        18,
      )
    rail(
      'Windscreen' + k,
      [(x, -0.181, -0.738), (x + s * 0.175, -0.189, -0.743), (x + s * 0.354, -0.194, -0.725)],
      0.018,
      m['gasket'],
      trim,
    )
  # The driver display stays legible even if the detachable wheel is inverted.
  h = -0.213 if raised else -0.232
  block('Display', (0, h, -0.684), (0.368, 0.158, 0.068), m['gasket'], trim, 0.026)
  block('DialFace', (0, h, -0.645), (0.353, 0.135, 0.014), m['gloss'], trim, 0.006)
  mount('DialMount', (0, h, -0.635), trim)
  block('Lip', (0, h + 0.079, -0.661), (0.372, 0.011, 0.124), m['hide'], trim, 0.005)
  shroud = mount('Hub', (0, -spec['drop'] + 0.004, -0.472 if raised else -0.443), cabin)
  shroud.rotation_euler.x = -0.18
  root = mount('Handwheel', parent=shroud)
  lathe(
    'Stem',
    [(-0.161, 0.031), (-0.11, 0.033), (-0.074, 0.05), (-0.022, 0.048), (-0.02, 0.005)],
    m['gloss'],
    root,
    2,
  )
  block('Case', (0, 0.003, -0.007), (0.215, 0.165, 0.037), m['carbon'], root, 0.016)
  block('Matrix', (0, 0.045, 0.013), (0.133, 0.059, 0.006), m['glass'], root, 0.002)
  for i in range(11):
    block(
      'ShiftWindow' + str(i),
      ((i - 5) * 0.01, 0.078, 0.013),
      (0.006, 0.004, 0.004),
      m['pin' if i > 6 else 'lime'],
      root,
      0.001,
    )
  for i, (a, b, colour) in enumerate(
    [
      (-0.044, -0.005, 'hot'),
      (0.044, -0.005, 'lime'),
      (0, -0.028, 'pin'),
      (-0.044, -0.055, 'pin'),
      (0.044, -0.055, 'cool'),
    ]
  ):
    lathe(
      'Bezel' + str(i),
      [(0.011, 0.016), (0.017, 0.016), (0.017, 0.022), (0.011, 0.023)],
      m[colour],
      root,
      2,
      (a, b, 0),
      28,
    )
    lathe(
      'Selector' + str(i),
      [(0.013, 0.016), (0.028, 0.016), (0.032, 0.013), (0.032, 0.001)],
      m['graphite'],
      root,
      2,
      (a, b, 0),
      16,
    )
    block(
      'Mark' + str(i), (a, b, 0.033), (0.004, 0.026, 0.003), m['reflector'], root, 0.001, (0, 0, i * 0.435)
    )
  for s, k in HANDS:
    path = [(0.094, 0.071, 0.0), (0.133, 0.084, 0.004), (0.168, 0.058, 0.008), (0.145, -0.081, 0.009)]
    rail(
      'Knuckle' + k,
      [(s * a, b, c) for a, b, c in [cubic(path, u) for u in steps(35)]],
      0.021,
      m['hide'],
      root,
      steps=16,
    )
    block('Spoke' + k, (s * 0.12, 0.001, 0.002), (0.069, 0.039, 0.027), m['carbon'], root, 0.009)
    block(
      'ShiftLever' + k,
      (s * 0.112, -0.006, -0.036),
      (0.062, 0.097, 0.013),
      m['spine'],
      root,
      0.006,
      (0, 0.19 * s, 0),
    )
    lathe(
      'Scroll' + k,
      [(s * 0.107, 0.014), (s * 0.13, 0.014), (s * 0.13, 0.006)],
      m['hot' if s < 0 else 'cool'],
      root,
      0,
      (0, 0.009, 0.012),
      24,
    )
    for i, colour in enumerate(['cool', 'rose', 'lime', 'pin', 'hot']):
      a = s * (0.081 + sin(pi * i / 4) * 0.009)
      b = 0.066 - 0.025 * i
      lathe(
        'Control' + k + str(i),
        [(0.012, 0.01), (0.021, 0.01), (0.021, 0.007), (0.014, 0.005)],
        m[colour],
        root,
        2,
        (a, b, 0),
        22,
      )
      lathe(
        'Thumb' + k + str(i),
        [(0.011, 0.0065), (0.023, 0.0065), (0.024, 0.001)],
        m['hide'],
        root,
        2,
        (a, b, 0),
        22,
      )
