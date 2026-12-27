"""Separate lens wells, an amber corner and a split tailgate."""

from street import lens, bumper, stitch
from arches import HANDS
from kit import rail
from surface import steps

shelf = False


def build(p, m, face, panel):
  front = bumper(
    p,
    m,
    -1,
    2.15,
    0.832,
    0.214,
    [
      (0.129, 0.01, 'seal'),
      (0.155, 0, 'coat'),
      (0.192, 0.016, 'coat'),
      (0.344, 0.022, 'coat'),
      (0.414, 0.006, 'coat'),
      (0.465, 0.013, 'coat'),
      (0.529, 0.052, 'gasket'),
      (0.536, 0.059, None),
    ],
  )
  bumper(
    p,
    m,
    1,
    2.15,
    0.835,
    0.225,
    [
      (0.181, 0.077, 'trim'),
      (0.23, 0.056, 'coat'),
      (0.294, 0.011, 'coat'),
      (0.398, 0, 'coat'),
      (0.498, 0.008, 'coat'),
      (0.563, 0.039, 'seal'),
      (0.57, 0.08, None),
    ],
  )
  lens(
    'Intake',
    p,
    front,
    -1,
    0,
    0.291,
    0.438,
    0.088,
    m['gasket'],
    exp=0.27,
    bevel=0.004,
    rim=(0.009, m['seal']),
  )
  for j in range(-9, 10):
    x = j * 0.042
    rail('Slat' + str(j), [front(-1, x, y, 0.012) for y in steps(8, 0.217, 0.364)], 0.004, m['trim'], p)
  for h, k in HANDS:
    lens('Mask' + k, p, face, -1, 0.575 * h, 0.617, 0.223, 0.082, m['gasket'], exp=0.71, skew=0.014 * h)
    lens(
      'Satin' + k,
      p,
      face,
      -1,
      0.534 * h,
      0.612,
      0.167,
      0.062,
      m['reflector'],
      exp=0.62,
      skew=0.018 * h,
      lift=0.026,
    )
    lens(
      'Head_' + k,
      p,
      face,
      -1,
      0.532 * h,
      0.615,
      0.131,
      0.046,
      m['head'],
      exp=0.69,
      skew=0.015 * h,
      lift=0.044,
    )
    lens('Signal_F' + k, p, face, -1, 0.731 * h, 0.637, 0.041, 0.049, m['signal'], exp=0.63, lift=0.029)
    for j in range(2):
      lens(
        'Inlet' + k + str(j),
        p,
        front,
        -1,
        0.645 * h,
        0.277 + 0.052 * j,
        0.102,
        0.019,
        m['gasket'],
        exp=0.33,
        bevel=0.003,
      )
    lens(
      'Tray' + k, p, face, 1, 0.566 * h, 0.741, 0.218, 0.109, m['gasket'], exp=0.57, rim=(0.005, m['seal'])
    )
    lens('Filament' + k, p, face, 1, 0.565 * h, 0.745, 0.202, 0.093, m['lacquer'], exp=0.58, lift=0.027)
    lens(
      'Brake_' + k,
      p,
      face,
      1,
      0.63 * h,
      0.703,
      0.119,
      0.041,
      m['stop'],
      exp=0.55,
      lift=0.041,
      skew=0.009 * h,
    )
    lens('GateGlow' + k, p, face, 1, 0.44 * h, 0.701, 0.059, 0.032, m['run'], lift=0.039)
    lens('Reverse' + k, p, face, 1, 0.442 * h, 0.788, 0.054, 0.032, m['reverse'], lift=0.038)
    lens('Signal_R' + k, p, face, 1, 0.634 * h, 0.791, 0.111, 0.044, m['signal'], lift=0.039)
    rail('Shut' + k, [face(1, h * 0.504, y, 0.051) for y in steps(12, 0.623, 0.847)], 0.005, m['seal'], p)
    rail(
      'Gate' + k,
      [face(1, h * (0.504 + 0.142 * t), 0.848 + 0.046 * t, 0.01) for t in steps(8)],
      0.004,
      m['seal'],
      p,
    )
    stitch('Corner' + k, panel, p, m, h, [(0.704, 1.771), (0.719, 1.933)], 0.015, 'lacquer', 0.012)
  rail('GateBottom', [face(1, x, 0.593, 0.004) for x in steps(41, -0.499, 0.499)], 0.003, m['dark'], p)
