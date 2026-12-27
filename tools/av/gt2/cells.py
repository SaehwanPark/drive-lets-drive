"""Recessed radiator modules with individual stone screens under the bumper."""

from kit import block, rail, sheet
from arches import HANDS, fin
from surface import steps
from tunnel import mouth
from .stream import back


def build(p, m, panel, at, lens=None):
  def nose(x, y, d=0):
    return x, y, (-2.2325 if lens else -2.233) + 0.201 * (x / 0.769) ** 4 - d

  mouth('Center', p, m, nose, 0, 0.298, 0.797, 0.256, 0.047, depth=0.031, lip='carbon')
  for h, k in HANDS:
    mouth(
      'Intercooler' + k,
      p,
      m,
      nose,
      h * 0.602,
      0.297,
      0.337,
      0.254,
      0.046,
      depth=0.032,
      lip='carbon',
      slant=h * 0.103,
    )
    rail(
      'Signal_F' + k, [nose(x * h, 0.449, 0.031) for x in steps(30, 0.463, 0.749)], 0.011, m['signal'], p
    )
    for j in range(6):
      for i, (a, b) in enumerate([(0.024, 0.364), (0.452, 0.737)]):
        rail(
          f'Guard{k}{i}{j}',
          [nose(h * x, 0.206 + j * 0.034, 0.011) for x in steps(25, a, b)],
          0.0038,
          m['trim'],
          p,
          steps=6,
        )
    for j in range(3):
      rail(
        f'Guide{k}{j}',
        [nose(h * (0.087 + 0.117 * j), y, 0.025) for y in steps(5, 0.168, 0.428)],
        0.011,
        m['dark'],
        p,
      )
    for j in range(2):
      block(
        f'Flick{k}{j}',
        (h * 0.813, 0.229 + j * 0.074, -1.951),
        (0.102, 0.016, 0.285),
        m['carbon'],
        p,
        0.007,
        (-0.266, -h * 0.43, 0),
      )
    sheet(
      'Splitter' + k,
      [[nose(h * x, 0.115, d) for d in (-0.23, 0.042)] for x in steps(57, 0, 0.858)],
      m['carbon'],
      p,
      flip=h < 0,
    )
  rail('Dam', [nose(x, 0.115, 0.024) for x in steps(106, -0.86, 0.86)], 0.018, m['carbon'], p)
  back(p, m, lens)
  for h, k in HANDS:
    fin(
      'Bracket' + k,
      h * 0.477,
      0.051,
      [(0.841, 1.703), (0.852, 1.866), (0.921, 1.911), (0.847, 1.936), (0.785, 1.862)],
      m['rim'],
      p,
    )
    for j in range(10):
      rail(
        'ChargeSlot' + k + str(j),
        [(h * (0.054 + j * 0.039), 0.882, 1.791), (h * (0.054 + j * 0.039), 0.864, 1.961)],
        0.009,
        m['dark'],
        p,
      )
  rail(
    'Ducktail',
    [(x, 0.843 - 0.037 * x * x, 1.995 - 0.15 * x**4) for x in steps(64, -0.694, 0.694)],
    0.021,
    m['carbon'],
    p,
  )
