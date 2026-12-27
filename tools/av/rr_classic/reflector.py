"""Lamp glass, bucket and grille are actual separate surfaces. No insignia."""

from arches import HANDS
from street import bumper, registration, lens, stitch
from surface import steps
from kit import rail, lathe


def complete(p, m, at, panel, bank):
  if m.get('mould'):
    from street import turnback
  front = bumper(
    p,
    m,
    -1,
    2.16,
    0.835,
    0.248,
    [
      (0.125, 0.043, 'gasket'),
      (0.148, 0.021, 'coat'),
      (0.186, 0.023, 'coat'),
      (0.257, 0.023, 'coat'),
      (0.342, 0.018, 'coat'),
      (0.413, 0, 'gasket'),
      (0.426, 0.009, 'coat'),
      (0.502, 0.092, 'seal'),
      (0.538 if m.get('mould') else 0.511, 0.123, None),
    ],
  )
  rear = bumper(
    p,
    m,
    1,
    2.16,
    0.849,
    0.227,
    [
      (0.204, 0.058, 'liner'),
      (0.246, 0.051, 'coat'),
      (0.319, 0.047, 'coat'),
      (0.439, 0.033, 'coat'),
      (0.498, 0, 'gasket'),
      (0.513, 0.005, 'coat'),
      (0.555, 0.057, 'trim'),
      (0.565, 0.083, None),
    ],
  )
  for j in [-1, 1] if bank else [0]:
    lens(
      'Air' + str(j),
      p,
      front,
      -1,
      j * 0.181,
      0.231,
      0.171 if j else 0.344,
      0.029,
      m['gasket'],
      exp=0.253,
      bevel=0.002,
    )
  registration(p, m, 2.134, 0.384)
  lens(
    'Ribbon', p, at, 1, 0, 0.646, 0.461, 0.062, m['lacquer'], exp=0.24, lift=0.014, rim=(0.007, m['seal'])
  )
  rail(
    'BonnetGap',
    [
      at(
        -1,
        x,
        (0.597 if bank else 0.562) + 0.005 * (x / 0.332) ** 2
        if m.get('mould')
        else 0.55 + 0.005 * (x / 0.332) ** 2,
        0.004,
      )
      for x in steps(45, -0.327, 0.327)
    ],
    0.004,
    m['seal'],
    p,
  )
  for h, k in HANDS:
    tilt = 0.321 if bank else 0.487
    for name, tint, profile in [
      (
        'Body',
        'coat',
        [(-0.047, 0.004), (-0.047, 0.121), (-0.024, 0.134), (0.084, 0.143), (0.22, 0.117), (0.22, 0.004)],
      ),
      (
        'Shadow',
        'gasket',
        [(-0.052, 0.106), (-0.052, 0.119), (-0.05, 0.122), (-0.044, 0.122), (-0.04, 0.106)],
      ),
      (
        'Rim',
        'coat' if bank else 'trim',
        [(-0.064, 0.101), (-0.064, 0.113), (-0.058, 0.118), (-0.051, 0.116), (-0.046, 0.096)],
      ),
      (
        'Lip',
        'foil',
        [(-0.067, 0.092), (-0.067, 0.101), (-0.062, 0.106), (-0.058, 0.103), (-0.056, 0.092)],
      ),
      (
        'Head_',
        'head',
        [
          (-0.088, 0.001),
          (-0.086, 0.044),
          (-0.078, 0.079),
          (-0.067, 0.097),
          (-0.047, 0.092),
          (-0.047, 0.001),
        ],
      ),
    ]:
      obj = lathe(
        ('Well' + name if name != 'Head_' else name) + k,
        profile,
        m[tint],
        p,
        axis=2,
        center=(h * 0.658, 0.68 if bank else 0.695, -1.941),
        steps=80,
      )
      obj.rotation_euler.x = tilt
    # Fine flutes against the convex diffuser.
    for i in range(-3, 4):
      from math import sqrt, cos, sin

      x = 0.022 * i
      ry = sqrt(0.089**2 - x * x)
      pts = []
      for y in steps(10, -ry, ry):
        z = -0.09 + 2.17 * (x * x + y * y)
        pts.append(
          (
            h * 0.658 + x,
            (0.68 if bank else 0.695) + y * cos(tilt) - z * sin(tilt),
            -1.941 + z * cos(tilt) + y * sin(tilt),
          )
        )
      rail('Reed' + k + str(i), pts, 0.001, m['reflector'], p)
    lens('Nest' + k, p, front, -1, h * 0.592, 0.352, 0.212, 0.046, m['gasket'], bevel=0.004, lift=0.003)
    lens('Signal_F' + k, p, front, -1, h * 0.696, 0.353, 0.094, 0.037, m['signal'], bevel=0.004, lift=0.012)
    lens(
      'FrontFog' + k, p, front, -1, h * 0.468, 0.353, 0.073, 0.029, m['reflector'], lift=0.012, bevel=0.003
    )
    lens(
      'Strap' + k, p, at, 1, h * 0.599, 0.647, 0.192, 0.071, m['lacquer'], exp=0.37, rim=(0.006, m['seal'])
    )
    lens('Brake_' + k, p, at, 1, h * 0.58, 0.646, 0.13, 0.06, m['stop'], exp=0.38, lift=0.022, bevel=0.01)
    lens('Signal_R' + k, p, at, 1, h * 0.744, 0.651, 0.044, 0.052, m['signal'], lift=0.023)
    lens('Reverse' + k, p, at, 1, h * 0.393, 0.638, 0.034, 0.037, m['reverse'], lift=0.026)
    if bank:
      for j in range(3):
        y = 0.61 + j * 0.035
        rail(
          'Trace' + k + str(j),
          [at(1, h * x, y, 0.035) for x in steps(26, 0.459, 0.704)],
          0.0021,
          m['lacquer'],
          p,
        )
    if m.get('mould'):
      turnback(p, m, h, k, at, panel, 0.679, 1.778, 2.027, 0.585, 0.699, not bank)
    for j in range(0 if m.get('mould') else 5):
      y = 0.609 + 0.02 * j
      stitch('Wrap' + k + str(j), panel, p, m, h, [(y, 1.916), (y, 2.024)], 0.011, 'lacquer', 0.007)
    lens('RearFog' + k, p, rear, 1, h * 0.613, 0.364, 0.095, 0.029, m['seal'], bevel=0.002, lift=0.006)
    lens('RearInlay' + k, p, rear, 1, h * 0.615, 0.364, 0.082, 0.021, m['lacquer'], bevel=0.003, lift=0.011)
    stitch('WingSignal' + k, panel, p, m, h, [(0.555, -0.842), (0.553, -0.779)], 0.015, 'pin', 0.009)
