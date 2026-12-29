"""Central colour stripe across carbon and twin brake-cooling ramps."""

from kit import mount

from .form import curve, ease, run, seam, skin
from .quarters import shape

TROUGH = (
  (-1570, 0),
  (-1545, 48),
  (-1522, 53),
  (-1398, 61),
  (-1294, 78),
  (-1277, 75),
  (-1268, 60),
  (-1265, 0),
)


def surface(s, x, z, delta=0):
  *_, w, h, _ = shape(z)
  u = x / w
  y = h + 13 * (1 - u * u) - 6 * ease(0.38, 0.52, u) * ease(0.94, 0.64, u)
  return (x * s, y + delta, z)


def joint(z):
  return shape(z)[2]


def ramp(parent, m, s, k):
  def pt(z, t, b=0, h=0):
    dx = curve(TROUGH, z)[0]
    x = 415 + (z + 1420) * 0.13 + (dx + b) * t
    return surface(s, x, z, h)

  zs = sorted({*run(-1569, -1266, 34), -1552, -1541, -1283, -1273, -1267, -1569.4, -1265.74})
  rows = []
  for z in zs:
    row = []
    depth = -4 - 62 * ease(-1564, -1264, z)
    for t in run(-1, 1, 18):
      row.append(pt(z, t, 0, depth * (1 - 0.092 * t * t)))
    rows.append(row)
  skin('InletRamp' + k, rows, m['dry'], parent, s > 0)
  for side in [-1, 1]:
    wall = []
    for z, row in zip(zs, rows):
      wall.append(
        [pt(z, side, 4, 1), pt(z, side, 2, 2.3), pt(z, side, -0.4, -1), row[-1 if side > 0 else 0]]
      )
    skin('Lip' + k + str(side), wall, m['fast'], parent, s * side < 0)
    seam('Edge' + k + str(side), [row[1] for row in wall], 1.8, m['fast'], parent)
  skin(
    'Mouth' + k,
    [
      [pt(z, t, 0, h) for t in run(-1, 1, 18)]
      for z, h in ((-1271, -64), (-1275, -54), (-1271, -5), (-1264, 2))
    ],
    m['throat'],
    parent,
    s > 0,
  )
  seam('InletCrown' + k, [pt(-1279, t, 2, 1) for t in run(-1, 1, 24)], 3.5, m['dry'], parent)
  return zs


def hood(waist, m):
  parent = mount('FrontLid', parent=waist)
  for s, k in ((-1, 'L'), (1, 'R')):
    zs = ramp(parent, m, s, k)
    outer = sorted({*run(-1950, -1570, 29), *zs, *run(-1265, -816, 24)})
    a = []
    b = []
    for z in outer:
      w = joint(z)
      x = 415 + (z + 1420) * 0.13
      edge = curve(TROUGH, z)[0]
      a.append([surface(s, u, z) for u in run(0, x - edge, 23)])
      b.append([surface(s, u, z) for u in run(x + edge, w, 11)])
    skin('Hood' + k, a, m['weave'], parent, s > 0)
    skin('HoodEdge' + k, b, m['weave'], parent, s > 0)
    seam('FenderSeam' + k, [row[-1] for row in b], 2.6, m['gasket'], parent)
  skin(
    'Stripe',
    [
      [
        surface(
          1,
          u * (141 + 14 * ease(-1890, -832, z)),
          z + 38 * abs(u) ** 7 * ease(-1821, -1896, z),
          2.2,
        )
        for u in run(-1, 1, 26)
      ]
      for z in run(-1899, -816, 38)
    ],
    m['coat'],
    parent,
    True,
  )
  seam(
    'SillGap',
    [surface(1, x, -816, 1) for x in run(-joint(-816), joint(-816), 46)],
    2.7,
    m['gasket'],
    parent,
  )
