"""Fixed rear plane on two hollow uprights. K4, K5, K7, B51, B98 and B99."""

from math import pi, sin

from kit import lathe, mount

from .form import boxpath, curve, molded, run, seam, skin, xyz
from .grille import contour, radius


def spar(parent, m, s, k):
  # Each CNC opening is cut through both walls. Leave the return faces,
  # even on the inside of the small upper slot, and the lower clamping shoe.
  def bridge(up, u, v, d):
    t = (1 + v) / 2
    a = (1 + u) / 2
    if not up:
      y = 883 - 107 * a + (227 + 248 * a / 2) * t
      low = 1773 + 155 * t + 9 * sin(t * pi)
      high = 2189 + 46 * t - 26 * sin(t * pi)
      z = low + a * (high - low)
      x = 554 - 34 * (1 - a) ** 3 * (1 - t) ** 2
    else:
      z = 1928 + 307 * a + (-18 - 2 * a) * t
      y = 1110 + 17 * a + t * (126 + 19 * a)
      x = 554
    return s * (x + d), y, z

  def step(u, v, a, b):
    f, g = radius(u, v, 0.21, 0.4)
    if b:
      u1 = f * 0.707 - 0.019
      v1 = g * 0.587 + 0.062
    else:
      u1 = f * 0.734 - 0.028
      v1 = g * 0.608 + 0.044
    return u + (u1 - u) * a, v + (v1 - v) * a

  loop = contour(35)
  for upper in (0, 1):
    rows = []
    for u, v in loop:
      rows.append(
        [
          bridge(upper, *step(u, v, t, upper), h)
          for t, h in (
            (0, 4.6),
            (0.008, 5.7),
            (0.041, 6.1),
            (0.52, 6.1),
            (0.964, 6.1),
            (0.999, 5.5),
            (1, 4),
            (1, -4),
            (0.98, -6),
            (0.52, -6),
            (0.026, -6),
            (0, -5),
          )
        ]
      )
    skin('Stay' + k + str(upper), rows + [rows[0]], m['fast'], parent, s < 0, True)
    for j in (0, 5):
      seam(
        'Milled' + str(upper) + str(j) + k,
        [r[j] for r in rows] + [rows[0][j]],
        0.95,
        m['rim'],
        parent,
        6,
      )
  # Under-wing pads clamp the two sides of the upper window. The aft
  # fastener sits higher as the wing sweeps into the trailing edge.
  for j, z in enumerate((1930, 2201)):
    rows = []
    for kZ in run(z - 41, z + 41, 12):
      x, y, _ = foil(554 * s, kZ, -1)
      rows.append([(x + a, y + h, kZ) for a, h in boxpath(0, -3, 22, 13, 6)])
    molded('PitchPad' + str(j) + k, rows, m['weave'], parent)
  shoe = []
  for t in run(0, 1, 32):
    x, y, z = bridge(0, 2 * t - 1, -1, 0)
    z -= 19 * t**8
    shoe.append([(x + s * a, y + b, z) for a, b in boxpath(0, 4, 16, 16, 5)])
  molded('StayFoot' + k, shoe, m['fast'], parent)
  for j, (up, u, v) in enumerate(
    (
      (0, 0.874, -0.877),
      (0, 0.879, -0.52),
      (0, -0.872, -0.854),
      (1, -0.83, 0.644),
      (1, 0.83, 0.665),
    )
  ):
    pos = xyz(bridge(up, u, v, 6))
    lathe(
      'SparBolt' + k + str(j),
      [
        (s * x, y)
        for x, y in [
          (-0.002, 0.002),
          (-0.002, 0.008),
          (0.001, 0.008),
          (0.002, 0.006),
          (0.002, 0.003),
        ]
      ],
      m['dark'],
      parent,
      0,
      pos,
      steps=24,
    )
    lathe(
      'SparHex' + k + str(j),
      [
        (s * x, y)
        for x, y in [(0.0001, 0.0003), (0.001, 0.0033), (0.0022, 0.0033), (0.0022, 0.0003)]
      ],
      m['throat'],
      parent,
      0,
      pos,
      steps=6,
    )


CAP = (
  (1859, 1182, 1211),
  (1865, 1165, 1264),
  (1877, 1144, 1299),
  (1895, 1128, 1319),
  (1933, 1094, 1324),
  (1987, 1061, 1324),
  (2054, 1045, 1324),
  (2149, 1044, 1324),
  (2219, 1044, 1324),
  (2248, 1045, 1319),
  (2260, 1048, 1275),
  (2268, 1057, 1257),
  (2271, 1073, 1248),
)


def endcap(parent, m, s, k):
  sections = []
  for z in sorted({*run(1859, 2271, 55), *(p[0] for p in CAP)}):
    a, b = curve(CAP, z)
    sections.append(
      [(s * (831 + u), y, z) for u, y in boxpath(0, (a + b) / 2, 4, (b - a) / 2, 2, 9)]
    )
  molded('WingEnd' + k, sections, m['weave'], parent)
  for j in (0, 1):
    seam(
      'PlateEdge' + k + str(j),
      [(s * 832, curve(CAP, z)[j], z) for z in run(1861, 2269, 73)],
      1.51,
      m['dry'],
      parent,
    )
  for j, z in enumerate((1928, 2075, 2224)):
    p = foil(s * 830, z)
    lathe(
      'Anchor' + k + str(j),
      [(s * x * 0.001, y * 0.001) for x, y in ((3, 1), (3, 6), (6, 5), (6, 2))],
      m['fast'],
      parent,
      0,
      xyz(p),
      steps=12,
    )


# z, mean height, half thickness. The underside is more strongly bowed.
FOIL = (
  (1872, 1243, 2),
  (1876, 1245, 10),
  (1892, 1245, 16),
  (1924, 1241, 22),
  (1970, 1235, 24),
  (2032, 1234, 22),
  (2111, 1241, 16),
  (2199, 1258, 9),
  (2250, 1275, 5),
  (2257, 1278, 2),
)


def foil(x, z, f=0):
  y, h = curve(FOIL, z)
  return x, y + f * h + 11 * (x / 831) ** 2, z


def aero(waist, m):
  parent = mount('FixedWing', parent=waist)
  for s, k in ((-1, 'L'), (1, 'R')):
    spar(parent, m, s, k)
    endcap(parent, m, s, k)
  zs = sorted({*run(1872, 2257, 50), *(p[0] for p in FOIL)})
  molded(
    'WingShell',
    [
      [foil(x, z, 1) for z in zs] + [foil(x, z, -1) for z in reversed(zs)]
      for x in run(-831, 831, 49)
    ],
    m['weave'],
    parent,
  )
  rows = []
  for x in run(-831, 831, 60):
    _, y, z = foil(x, 2255, 1)
    rows.append([(x, y + h, z + u) for h, u in boxpath(7, 1, 13, 3.1, 2)])
  molded('TrailingWicker', rows, m['dry'], parent)
  for j, z in enumerate((2229, 2241)):
    seam('Spill' + str(j), [foil(x, z, 1.1) for x in run(-829, 829, 57)], 2.15, m['gloss'], parent)
