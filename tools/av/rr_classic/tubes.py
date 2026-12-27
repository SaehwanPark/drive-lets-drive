"""Slanted reflectors in painted drums and continuous red rear lenses."""

from kit import lathe, rail
from street import lens, bumper, registration
from arches import HANDS
from surface import steps

ring = True


def build(p, m, face, skin):
  front = bumper(
    p,
    m,
    -1,
    2.16,
    0.835,
    0.204,
    [
      (0.122, 0.052, 'gasket'),
      (0.151, 0.021, 'coat'),
      (0.193, 0.006, 'coat'),
      (0.279, 0.009, 'coat'),
      (0.348, 0, 'coat'),
      (0.429, 0.016, 'seal'),
      (0.437, 0.02, 'coat'),
      (0.509, 0.108, None),
    ],
  )
  rear = bumper(
    p,
    m,
    1,
    2.16,
    0.856,
    0.218,
    [
      (0.18, 0.073, 'gasket'),
      (0.221, 0.055, 'coat'),
      (0.317, 0.019, 'coat'),
      (0.45, 0, 'coat'),
      (0.498, 0.012, 'coat'),
      (0.55, 0.053, 'trim'),
      (0.561, 0.088, None),
    ],
  )
  lens('Duct', p, front, -1, 0, 0.234, 0.368, 0.033, m['gasket'], exp=0.32, bevel=0.002, lift=0.003)
  lens('Bridge', p, face, 1, 0, 0.65, 0.467, 0.07, m['lacquer'], exp=0.18, rim=(0.007, m['seal']))
  for h, k in HANDS:
    for name, mat, profile in [
      (
        'Bucket',
        'coat',
        [
          (-0.063, 0.001),
          (-0.063, 0.128),
          (-0.028, 0.15),
          (0.042, 0.15),
          (0.186, 0.142),
          (0.226, 0.106),
          (0.224, 0.001),
        ],
      ),
      (
        'Ring',
        'gasket',
        [(-0.077, 0.106), (-0.077, 0.124), (-0.07, 0.127), (-0.054, 0.127), (-0.054, 0.106)],
      ),
      (
        'Rim',
        'reflector',
        [(-0.082, 0.099), (-0.082, 0.111), (-0.078, 0.114), (-0.072, 0.114), (-0.061, 0.098)],
      ),
      (
        'Head_',
        'head',
        [
          (-0.105, 0.001),
          (-0.102, 0.054),
          (-0.094, 0.085),
          (-0.081, 0.106),
          (-0.071, 0.103),
          (-0.071, 0.001),
        ],
      ),
    ]:
      obj = lathe(name + k, profile, m[mat], p, axis=2, center=(h * 0.659, 0.704, -1.938), steps=80)
      obj.rotation_euler.x = 0.386
    lens('Signal_F' + k, p, front, -1, h * 0.632, 0.359, 0.123, 0.035, m['signal'], rim=(0.007, m['seal']))
    lens('Fog' + k, p, front, -1, h * 0.427, 0.354, 0.065, 0.033, m['reflector'], rim=(0.005, m['dark']))
    lens('Brake_' + k, p, face, 1, h * 0.578, 0.645, 0.163, 0.067, m['stop'], rim=(0.008, m['seal']))
    lens('Signal_R' + k, p, face, 1, h * 0.739, 0.653, 0.05, 0.057, m['signal'], lift=0.021)
    lens('Reverse' + k, p, face, 1, h * 0.347, 0.651, 0.034, 0.042, m['reverse'], lift=0.026)
    for j, y in enumerate([0.62, 0.672]):
      rail(
        'Line' + k + str(j), [face(1, h * x, y, 0.026) for x in steps(23, 0.025, 0.765)], 0.003, m['run'], p
      )
    lens('FogRear' + k, p, rear, 1, h * 0.561, 0.326, 0.174, 0.021, m['lacquer'])
  registration(p, m, 2.15, 0.392)
