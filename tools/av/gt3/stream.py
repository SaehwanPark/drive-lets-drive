"""Flush outer lenses with paired air exits following the hood."""

from kit import rail, sheet, block, lathe
from arches import HANDS, optic, door, fin, inset
from tunnel import mouth
from surface import steps
from .roof import shell


def cool(p, m, panel, at, face=None):
  def front(x, y, d):
    return x, y, -2.244 + 0.242 * (x / 0.746) ** 4 - d

  if face:
    front = face
  mouth('Centre', p, m, front, 0, 0.27, 0.836, 0.195, 0.038, lip='gloss', depth=0.022)
  rail('Lip', [front(x, 0.126, 0.014) for x in steps(98, -0.807, 0.807)], 0.025, m['carbon'], p)
  for h, k in HANDS:
    door(p, m, panel, h, k, -0.678, 0.385, 0.773, 0.788)
    optic(p, m, at, h, k, 0.636, -1.844, 0.129, 0.219, 0.11)
    mouth(
      'Dive' + k,
      p,
      m,
      front,
      0.595 * h,
      0.267,
      0.31,
      0.206,
      0.037,
      depth=0.024,
      lip='carbon',
      slant=-0.27 * h,
    )
    rail(
      'Signal_F' + k, [front(h * x, 0.406, 0.025) for x in steps(24, 0.519, 0.729)], 0.012, m['signal'], p
    )
    for j in range(2):
      block(
        f'Plane{k}{j}',
        (h * (0.8296 if face else 0.862), 0.22 + j * 0.119, -1.912),
        (0.132 if face else 0.146, 0.019, 0.372),
        m['carbon'],
        p,
        0.009,
        (-0.206, -h * 0.29, 0),
      )
    for j in range(4):
      row = [
        (h * x, y + 0.014, z) for x, y, z in (at(u, -1.414 + j * 0.081) for u in steps(18, 0.719, 0.942))
      ]
      rail('Gills' + k + str(j), row, 0.021, m['gloss'], p)
    hood = []
    for t in steps(41):
      hood.append(
        [
          (h * x, y + 0.005, z)
          for x, y, z in (at(u, -1.641 + t * 0.667) for u in steps(19, 0.063, 0.412 + t * 0.108))
        ]
      )
    sheet('Exhaust' + k, hood, m['gloss'], p, flip=h > 0)
    rail('Ramp' + k, [a[-1] for a in hood], 0.019, m['carbon'], p)
    rail('Ledge' + k, hood[21], 0.024, m['carbon'], p)
    block('Sill' + k, (h * 0.853, 0.118, 0), (0.164, 0.071, 1.527), m['carbon'], p, 0.025)
    inset(
      'Side' + k,
      p,
      m,
      lambda y, z: panel(h, y, z, 0.021),
      [(0.76, 0.584), (0.537, 0.512), (0.529, 0.681), (0.797, 0.791)],
      m['carbon'],
      0.014,
      'gloss',
    )


def dorsal(p, m, hinge=None):
  fin(
    'Sail',
    0,
    0.019,
    [(1.226, 0.789), (1.298, 0.729), (1.291, 1.284), (1.272, 1.646), (0.844, 1.766), (0.841, 1.501)],
    m['carbon'],
    p,
  )
  fin(
    'Plane',
    0,
    1.819,
    [(1.218, 1.851), (1.257, 1.844), (1.291, 2.146), (1.272, 2.159), (1.215, 1.95)],
    m['carbon'],
    p,
    0.006,
  )
  if hinge:
    hinge(p, m)
  else:
    fin(
      'Foil',
      0,
      1.814,
      [(1.292, 2.055), (1.319, 2.061), (1.397, 2.272), (1.374, 2.272)],
      m['carbon'],
      p,
      0.005,
    )
  for h, k in HANDS:
    for j in range(3):
      y = 1.303 - j * j * 0.006
      fin(
        'Pin' + k + str(j),
        h * (0.117 + 0.167 * j),
        0.011,
        [(y - 0.051, 0.623), (y + 0.041, 0.548), (y + 0.044, 0.633), (y - 0.069, 0.843)],
        m['carbon'],
        p,
      )
    fin(
      'Mount' + k,
      h * 0.419,
      0.038,
      [
        (0.847, 1.802),
        (0.848, 1.961),
        (1.171, 1.841),
        (1.287, 1.902),
        (1.318, 2.034),
        (1.346, 2.013),
        (1.327, 1.806),
        (1.135, 1.719),
      ],
      m['carbon'],
      p,
    )
    fin(
      'End' + k,
      h * 0.914,
      0.016,
      [(1.381, 1.841), (1.425, 2.283), (1.177, 2.274), (1.16, 1.929)],
      m['carbon'],
      p,
    )


def tail(p, m):
  def back(x, y, d):
    return x, y, 2.263 - 0.222 * (x / 0.76) ** 4 + d

  block('Registration', (0, 0.468, 2.266), (0.449, 0.106, 0.019), m['disc'], p, 0.006)
  for h, k in HANDS:
    for n, y, d, r, a, b, mat in [
      ('Housing', 0.748, -0.032, 0.049, 0, 0.761, 'gloss'),
      ('Brake_', 0.763, 0.011, 0.014, 0, 0.777, 'stop'),
      ('Signal_R', 0.723, 0.012, 0.008, 0.48, 0.739, 'signal'),
    ]:
      rail(n + k, [back(h * x, y + 0.044 * x, d) for x in steps(48, a, b)], r, m[mat], p)
    rail('High' + k, [(0.027 * h, 0.842, 2.068), (0.027 * h, 0.892, 1.922)], 0.012, m['run'], p)
    rail(
      'LipSpoiler' + k,
      [back(h * x, 0.824 + 0.012 * x, -0.137) for x in steps(41, 0, 0.74)],
      0.025,
      m['carbon'],
      p,
    )
    for j in range(5):
      fin(
        'Strake' + k + str(j),
        h * (0.186 + 0.123 * j),
        0.015,
        [(0.183, 1.889), (0.324, 2.279), (0.092, 2.278), (0.081, 1.914)],
        m['carbon'],
        p,
      )
    lathe(
      'Tip' + k,
      [(2.196, 0.051), (2.283, 0.054), (2.285, 0.062), (2.18, 0.062)],
      m['rim'],
      p,
      axis=2,
      center=(h * 0.076, 0.229, 0),
    )
  rail('Deck', [back(x, 0.209, -0.04) for x in steps(58, -0.718, 0.718)], 0.078, m['gloss'], p)


def build(p, m):
  panel, at = shell(p, m)
  cool(p, m, panel, at)
  dorsal(p, m)
  tail(p, m)
