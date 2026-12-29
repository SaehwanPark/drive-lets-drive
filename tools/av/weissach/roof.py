"""Continuous gutter, raised roof and thin glass. B27, 53, 57 and 80–81."""

from math import cos, pi, sqrt

from kit import rail, sheet
from profiles import blend, mix, samples, stations

from .press import edge

foot, fore, aft, heel = -0.646, -0.104, 0.631, 1.389

# Along the drip rail: outside belt frame and curvature toward the car centre.
ridge = stations(
  [
    (foot, 0.854),
    (-0.556, 0.928),
    (-0.326, 1.077),
    (-0.189, 1.171),
    (fore, 1.221),
    (-0.022, 1.239),
    (0.159, 1.247),
    (0.235, 1.249),
    (0.367, 1.245),
    (0.497, 1.234),
    (aft, 1.202),
    (0.736, 1.166),
    (0.92, 1.071),
    (1.09, 0.981),
    (1.192, 0.92),
    (1.288, 0.87),
    (heel, 0.815),
  ]
)


def glass_width(y, z):
  w, h = edge(z)
  v = y - h
  return w + 0.012 - 0.269 * v - 0.268 * v * v


def side(s, y, z, a=0):
  return (s * (glass_width(y, z) + a), y, z)


def apex(z):
  return ridge(z)[0]


def crown(level):
  return stations(
    [
      (foot, 0.860),
      (-0.57, 0.922),
      (-0.29, 1.12),
      (-0.185, 1.192),
      (fore, 1.257),
      (-0.018, 1.283),
      (0.113, level - 0.0017),
      (0.235, level),
      (0.369, level - 0.0045),
      (0.517, 1.266),
      (aft, 1.235),
      (0.762, 1.176),
      (0.995, 1.059),
      (1.186, 0.955),
      (1.301, 0.896),
      (heel, 0.839),
    ]
  )


def soffit(level):
  arch = crown(level)

  def cross(u, z):
    h = apex(z)
    offset = arch(z)[0] - h
    x = glass_width(h, z) - 0.005
    j = 1 - u * u
    rise = offset * (0.37 * j + 0.63 * (1 - u**8))
    # Bow the windscreen well forward of the wipers' pivots.
    c = (
      mix(-0.124, -0.064, (z - foot) / (fore - foot))
      if z < fore
      else mix(-0.064, 0.045, (z - fore) / (aft - fore))
      if z < aft
      else mix(0.045, 0.061, (z - aft) / (heel - aft))
    )
    return x * u, h + rise, z + c * j

  return cross


def glass(c, m, name, start, stop, point, breadth):
  rows = []
  count = 37

  def clip(z):
    dz = min(abs(z - start), abs(z - stop))
    r = 0.063
    return r - sqrt(max(0, r * r - (max(0, r - dz)) ** 2))

  zs = [mix(start, stop, 0.5 - 0.5 * cos(pi * u)) for u in samples(0, 1, count)]
  for z in zs:
    gap = breadth + clip(z)
    u = 1 - gap / point(1, z)[0]
    rows.append([point(t, z) for t in samples(-u, u, 46)])
  sheet(name, rows, m['pane' if name == 'FrontGlass' else 'back'], c, flip=True)
  for j, sign in enumerate((-1, 1)):
    seam = [r[0 if sign < 0 else -1] for r in rows]
    margin = []
    for i, z in enumerate(zs):
      a = seam[i]
      rim = point(sign, z)
      margin.append([a, blend(a, rim, 0.28), blend(a, rim, 0.79), rim])
    sheet(name + 'Shoulder' + str(j), margin, m['coat'], c, flip=sign > 0)
    rail(name + 'Channel' + str(j), seam, 0.0089, m['gasket'], c)
    rail(name + 'Strip' + str(j), [e[1] for e in margin], 0.0048, m['seal'], c)
  for label, ends in [('Top', rows[-1]), ('Foot', rows[0])]:
    rail(name + label, ends, 0.0082, m['seal'], c, steps=12)
  return rows


def shell(c, trim, m, level):
  point = soffit(level)
  glass(c, m, 'FrontGlass', foot, fore, point, 0.037)
  # Bridge the last strip of cowl up to each radiused windscreen corner.
  from .boot import slope

  for k, s in (('L', -1), ('R', 1)):
    flush = []
    for u in samples(0.902, 1, 18):
      x, y, z = point(s * u, foot)
      flush.append([(x, slope(x, -0.669) - 0.0009, -0.669), (x, y - 0.0016, z)])
    sheet('Gusset' + k, flush, m['coat'], c, flip=s > 0)
  rear = glass(c, m, 'Backlight', aft, heel, point, 0.072)
  for i, row in enumerate(rear[2:-2:3]):
    rail(
      'Heater' + str(i),
      [(x, y + 0.0007, z + 0.00055) for x, y, z in row],
      0.00092,
      m['copper'],
      c,
      steps=5,
    )
  rows = [[point(x, z) for x in samples(-1, 1, 54)] for z in samples(fore, aft, 45)]
  sheet('RoofSkin', rows, m['coat'], c, flip=True)
  sheet('RoofCloth', [[(x, y - 0.0035, z) for x, y, z in row] for row in rows], m['liner'], trim)
  for i, run in enumerate((rows[0], rows[-1])):
    rail('InnerValance' + str(i), [(x, y - 0.011, z) for x, y, z in run], 0.019, m['port'], trim)
  for k, s in (('L', -1), ('R', 1)):
    railpath = [point(s, z) for z in samples(foot, heel, 88)]
    rail('Gutter' + k, railpath, 0.0079, m['coat'], c, steps=12)
    rail(
      'SealLip' + k, [(x - s * 0.005, y - 0.008, z) for x, y, z in railpath], 0.0046, m['seal'], c
    )
    rail('Drip' + k, [(x + s * 0.006, y + 0.004, z) for x, y, z in railpath], 0.0039, m['coat'], c)
    # Continuous A-pillar behind the removable black window frame.
    front = [point(s, z) for z in samples(foot, fore, 30)]
    rail(
      'Post' + k,
      [(x - s * 0.012, y - 0.008, z) for x, y, z in front],
      0.022,
      m['coat'],
      c,
      steps=16,
    )
    rail(
      'MattPost' + k,
      [(x - s * 0.023, y - 0.021, z + 0.009) for x, y, z in front],
      0.024,
      m['seal'],
      trim,
      steps=12,
    )
    rail(
      'HeadRoll' + k,
      [(x - s * 0.01, y - 0.011, z) for x, y, z in railpath if fore <= z <= aft],
      0.017,
      m['port'],
      trim,
    )
