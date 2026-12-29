"""Luggage lid, wheel humps and a pair of tilted headlight sockets."""

from math import cos, sin, sqrt

from kit import block, rail, sheet
from profiles import blend, mix, samples, smooth, stations

from .apron import face
from .flank import FRONT, elevation, upper
from .tub import welded

START = -2.14
END = -0.689
JOIN = -1.526
centres = stations(
  [
    (FRONT, 0.643),
    (-1.69, 0.676),
    (-1.492, 0.719),
    (-1.21, 0.777),
    (-0.96, 0.816),
    (-0.841, 0.835),
    (END, 0.827),
  ]
)
shoulder = stations(
  [
    (0, 0),
    (0.20, -0.019),
    (0.42, -0.087),
    (0.595, -0.124),
    (0.68, 0.015),
    (0.803, 0.654),
    (0.925, 0.96),
    (1, 1),
  ]
)


def point(s, u, t):
  # Both front arches run forward of the flatter centre bonnet.
  z = max(t, FRONT)
  wide, top, _ = upper(1, z)
  c = centres(z)[0]
  h = mix(c, top, shoulder(u)[0]) + 0.005 * (1 - u * u)
  if t >= FRONT:
    return (wide * u * s, h, t)
  v = (t - START) / (FRONT - START)
  a, y0, z0 = face(u, 0.51)
  y = mix(y0, h, v * (1.34 - 0.34 * v))
  width = elevation(1, FRONT, mix(0.51, upper(1, FRONT)[1], v * (1.34 - 0.34 * v)))[0]
  x = mix(a, wide * u, v) + u**6 * (width - mix(face(1, 0.51)[0], wide, v))
  return (s * x, y, mix(z0, FRONT, v * (0.13 + 0.87 * v)))


def lens(s, u, v, q=0):
  # q follows the optical cover normal, not the vehicle's forward axis.
  return (
    s * (0.677 + 0.13 * u - 0.011 * v + 0.18 * q),
    0.675 + 0.124 * v + 0.003 * u + 0.747 * q,
    -1.815 + 0.144 * v + 0.021 * u - 0.638 * q,
  )


def orbit(s, m, sight, k):
  # The surrounding panel makes one opening with the lamp gasket.
  ring = []
  outer = []
  for i in range(4):
    for u in samples(-1, 1, 28)[:-1]:
      a, b = [(1, u), (-u, 1), (-1, -u), (u, -1)][i]
      r = sqrt(a * a + b * b)
      ring.append((a / r, b / r))
      outer.append((0.8 + 0.2 * a, mix(START, JOIN, 0.5 + b * 0.5)))
  rows = []
  for t in samples(0, 1, 18):
    row = []
    for (a, b), (u, v) in zip(ring, outer, strict=True):
      d = (0.825 + 0.156 * a, -1.815 + 0.143 * b)
      ref = point(s, *blend(d, (u, v), t))
      edge = lens(s, a * 1.053, b * 1.051)
      row.append(blend(edge, ref, t + 0.86 * t * (1 - t)))
    rows.append(row)
  border = sheet('Fender' + k, rows, m['coat'], sight, wrap=True, flip=s < 0)

  def band(name, pair, mat):
    sheet(
      name + k,
      [[lens(s, u * r, v * r, q) for u, v in ring] for r, q in pair],
      m[mat],
      sight,
      wrap=True,
      flip=s < 0,
    )

  band('Bevel', [(1.0, -0.007), (1.014, -0.003), (1.031, -0.0003), (1.053, 0)], 'coat')
  band(
    'Boot',
    [(0.952, -0.024), (0.971, -0.006), (0.981, -0.002), (0.995, -0.002), (1, -0.007)],
    'gasket',
  )
  return border


def front(sight, m):
  together = []
  zlist = samples(START, JOIN, 28)[:-1] + samples(JOIN, END, 46)
  for s, k in ((-1, 'L'), (1, 'R')):
    near = [[point(s, u, z) for u in samples(0, 0.6, 31)] for z in zlist]
    far = [[point(s, u, z) for u in samples(0.6, 1, 28)] for z in samples(JOIN, END, 46)]
    together.extend(
      [
        sheet('Box' + k, near, m['coat'], sight, flip=s > 0),
        sheet('Gutter' + k, far, m['coat'], sight, flip=s > 0),
        orbit(s, m, sight, k),
      ]
    )

    def traced(x, t, s=s):
      lo, hi = 0.0, 1.0
      for _ in range(19):
        u = (lo + hi) / 2
        if point(1, u, t)[0] < x:
          lo = u
        else:
          hi = u
      return point(s, u, t)

    path = []
    for u in samples(0, 1, 43):
      path.append(traced(0.395 * u, -2.013 + 0.018 * u * u + 0.136 * u**8))
    for u in samples(0, 1, 81)[1:]:
      z = mix(-1.859, -0.792, u)
      path.append(traced(0.395 + 0.206 * u + 0.010 * smooth(u * 3.21), z))
    rail('LidShut' + k, [(x, y + 0.0007, z - 0.0003) for x, y, z in path], 0.0026, m['seal'], sight)
  welded('Foredeck', together, m['coat'], sight, relax=5)
  x, y, z = point(1, 0, -1.961)
  block(
    'Escutcheon',
    (x, y + 0.0015, z),
    (0.056, 0.004, 0.053),
    m['mill'],
    sight,
    0.001,
    angles=(-0.461, 0, 0),
  )
  block(
    'Cloisonne',
    (x, y + 0.004, z - 0.001),
    (0.046, 0.003, 0.044),
    m['jacket'],
    sight,
    0.001,
    angles=(-0.461, 0, 0),
  )
  for i in (-1, 1):
    block(
      'Bar' + str(i),
      (x + 0.007 * i, y + 0.006, z - 0.002),
      (0.006, 0.002, 0.027),
      m['alloy'],
      sight,
      0.0005,
      angles=(-0.461, 0, 0),
    )
  lid = []
  for a in samples(0, 6.283185307179586, 52):
    x, y, z = elevation(1, -1.015 + 0.093 * cos(a), 0.731 + 0.079 * sin(a))
    lid.append((x + 0.0005, y, z))
  rail('Filler', lid, 0.0021, m['seal'], sight)
