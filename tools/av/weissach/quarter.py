"""Split window on the moving door and a separately seated rear light."""

from math import cos, pi, sqrt

from kit import rail, sheet
from profiles import blend, mix, samples, stations

from .press import edge
from .roof import apex, foot, heel, side


def plane(name, rows, tint, car, s):
  sheet(name, rows, tint, car, flip=s < 0)


def line(s, z0, z1, height):
  # Follow the roof while the side pane leans inward. A little more
  # corner radius at the B post avoids a point at the end of the seal.
  z = z0
  for _ in range(4):
    y = height(z)
    z = mix(z0, z1, (y - 0.866) / 0.335)
  return side(s, y, z)


def front_window(leaf, m, k, s):
  leading = -0.603

  def top(z):
    return apex(z) - 0.027

  def base(z):
    return edge(z)[1] + 0.016

  # Lower meeting rail is a continuous piece of black enamel.
  rail(
    'BeltScraper' + k,
    [side(s, edge(z)[1] + 0.004, z, 0.004) for z in samples(-0.668, 0.596, 67)],
    0.0097,
    m['seal'],
    leaf,
  )
  for n, (start, stop, end, back, rows) in enumerate(
    ((leading, -0.171, leading, -0.087, 22), (-0.157, 0.577, -0.073, 0.684, 41))
  ):
    points = []
    for t in samples(0, 1, rows):
      z = mix(start, stop, t)
      end_z = mix(end, back, t)
      low = line(s, z, end_z, base)
      high = line(s, z, end_z, top)
      points.append(
        [side(s, mix(low[1], high[1], a), mix(low[2], high[2], a)) for a in samples(0, 1, 12)]
      )
    name = ('FixedLight' if not n else 'CrankLight') + k
    plane(name, points, m['window'], leaf, s)
    low = [r[0] for r in points]
    high = [r[-1] for r in points]
    for j, l in enumerate((low, high, points[0], points[-1])):
      rail(name + 'Seal' + str(j), l, 0.0101 if j != 1 else 0.013, m['gasket'], leaf)
    rail(
      name + 'Return', [(x + s * 0.006, y + 0.007, z) for x, y, z in high], 0.0059, m['lug'], leaf
    )
  rail(
    'AFrame' + k,
    [side(s, apex(z) - 0.021, z, 0.003) for z in samples(foot + 0.025, -0.088, 20)],
    0.012,
    m['seal'],
    leaf,
  )
  rail(
    'Divider' + k,
    [side(s, mix(0.865, 1.197, t), mix(-0.164, -0.083, t), 0.005) for t in samples(0, 1, 18)],
    0.0097,
    m['lug'],
    leaf,
    steps=8,
  )
  # The back lip travels with the door. The upright receiver stays fixed.
  rail('DoorSeal' + k, [(x, y, z + 0.007) for x, y, z in points[-1]], 0.014, m['seal'], leaf)
  rail(
    'EndMetal' + k, [(x + s * 0.009, y, z + 0.006) for x, y, z in points[-1]], 0.007, m['lug'], leaf
  )


def haunch(c, trim, m, k, s):
  # A broad lower radius and tighter upper one give the quarter light its
  # rounded point. Pair the edge with the rear screen pillar below.
  points, tops, bottoms = [], [], []
  cap = stations(
    [(0.721, 1.132), (0.813, 1.091), (0.92, 1.038), (1.09, 0.952), (1.166, 0.909), (1.21, 0.894)]
  )
  for u in samples(0, 1, 43):
    t = 0.5 - 0.5 * cos(pi * u)
    zb = mix(0.631, 1.21, t)
    zl = mix(0.721, 1.21, t)

    def radius(z):
      r = 0.020
      return r - sqrt(max(0, r * r - max(0, z - (1.21 - r)) ** 2))

    yb = 0.873 - 0.022 * t + radius(zb)
    yt = cap(zl)[0] - radius(zl)
    points.append([side(s, mix(yb, yt, v), mix(zb, zl, v)) for v in samples(0, 1, 14)])
    tops.append([side(s, mix(yt, apex(zl), v), zl, 0.002) for v in samples(0, 1, 6)])
    x, y = edge(zb)
    bottoms.append([blend((s * x, y, zb), points[-1][0], v) for v in samples(0, 1, 4)])
  plane('Quarter' + k, points, m['window'], c, s)
  plane('Sail' + k, tops, m['coat'], c, s)
  plane('QuarterLip' + k, bottoms, m['coat'], c, s)
  for j, l in enumerate(([r[-1] for r in points], [r[0] for r in points], points[0], points[-1])):
    rail('FixedEdge' + str(j) + k, l, 0.0119, m['gasket'], c, steps=12)
    rail(
      'FixedPolish' + str(j) + k,
      [(x + s * 0.009, y, z) for x, y, z in l],
      0.0034,
      m['lug'],
      c,
      steps=9,
    )
  fill = []
  for z in samples(1.21, heel, 24):
    x, y = edge(z)
    fill.append(
      [side(s, mix(y, apex(z), v), z, 0.002 - 0.014 * (1 - v)) for v in samples(0, 1, 14)]
    )
  plane('QuarterRoll' + k, fill, m['coat'], c, s)
  for label, part in [('Roll', fill), ('Sail', tops), ('Bottom', bottoms)]:
    plane(
      'Felt' + label + k,
      [[(x - s * 0.014, y - 0.009, z) for x, y, z in r] for r in part],
      m['liner'],
      trim,
      -s,
    )
  post = []
  for z in samples(0.602, 0.634, 4):
    post.append([side(s, mix(0.849, 1.162, t), z + 0.091 * t, -0.01) for t in samples(0, 1, 12)])
  plane('Receiver' + k, post, m['lug'], c, s)
  rail(
    'SealB' + k,
    [side(s, mix(0.849, 1.165, t), 0.616 + 0.091 * t, -0.005) for t in samples(0, 1, 12)],
    0.02,
    m['gasket'],
    c,
  )
  rail(
    'BPost' + k,
    [side(s, mix(0.779, 1.166, t), 0.614 + 0.095 * t, -0.036) for t in samples(0, 1, 16)],
    0.031,
    m['port'],
    trim,
  )
