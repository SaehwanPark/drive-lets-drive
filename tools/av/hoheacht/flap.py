"""Fixed swan necks carry the lower element. The two upper skins, levers
and pin eyes turn together. The game already owns the deployment angle.
"""

from kit import block, lathe, mount
from meuspath.form import boxpath, curve, molded, run, seam, xyz

from .surface import sides

Y, Z = 1368, 2080
RAM_X = 371


def bush(name, x, y, z, w, r, mat, p, hole=0.9, steps=28):
  return lathe(
    name,
    [
      (a / 1000, b / 1000)
      for a, b in [(-w, hole), (-w, r - 0.8), (-w + 0.6, r), (w - 0.6, r), (w, r - 0.8), (w, hole)]
    ],
    mat,
    p,
    axis=0,
    center=xyz((x, y, z)),
    steps=steps,
  )


def stock(x):
  a = abs(x) / 939
  rings = []
  for z, y in [
    (1775, 1227),
    (1779, 1238),
    (1803, 1244),
    (1831, 1242),
    (1877, 1238),
    (1921, 1239),
    (1957, 1246),
    (2011, 1267),
    (2040, 1276),
    (2058, 1278),
    (2059, 1273),
    (2049, 1269),
    (2022, 1256),
    (1978, 1232),
    (1922, 1206),
    (1881, 1197),
    (1842, 1195),
    (1799, 1202),
    (1783, 1211),
    (1777, 1218),
  ]:
    rings.append((x, y + 9 * a * a, z + 23 * a**2))
  return rings


def aerofoil(mobile, m):
  body = mount('UpperPlane', parent=mobile)
  for s, j in sides():
    ribs = []
    for a in run(0.0017, 1, 33):
      x = 923 * a
      row = []
      for z, y in (
        (2077, 1322),
        (2082, 1331),
        (2099, 1336),
        (2127, 1343),
        (2168, 1358),
        (2207, 1378),
        (2248, 1405),
        (2262, 1416),
        (2263, 1411),
        (2248, 1396),
        (2215, 1369),
        (2171, 1338),
        (2135, 1317),
        (2108, 1309),
        (2089, 1309),
        (2080, 1313),
      ):
        row.append((s * x, y + 4 * a * a, z - 4 * a**6))
      ribs.append(row)
    molded('UpperSkin' + j, ribs, m['resin'], body)
    seam(
      'Gurney' + j,
      [(s * x, 1413 + 4 * (x / 923) ** 2, 2262 - 4 * (x / 923) ** 6) for x in run(2, 922, 24)],
      2.42,
      m['lip'],
      body,
    )
    for i, x in enumerate((325, 896)):
      # A bearing straddles each fixed horn. Its bore clears the actual pin.
      w = x + 24
      bush('Race' + j + str(i), s * w, Y, Z, 4.2, 12, m['lip'], body, 6.35)
      molded(
        'Follower' + j + str(i),
        [
          [(s * (w + u), v, sweep) for u, v in boxpath(0, level, 4.15, 8.4, 1.81)]
          for level, sweep in (
            (Y - 10, Z + 8),
            (Y - 15, Z + 14),
            (Y - 31, Z + 27),
            (Y - 43, Z + 45),
          )
        ],
        m['lip'],
        body,
      )
      block(
        'CapPlate' + j + str(i),
        xyz((s * (w - 4 * i), 1332, 2122)),
        (0.026, 0.011, 0.038),
        m['gun'],
        body,
        0.002,
        (-0.295, 0, 0),
      )
    # The U fork surrounds the outboard pin. The moving pin centre is
    # only a datum, independent of where a GLB exporter puts mesh bounds.
    for i, dx in enumerate((-9, 9)):
      w = RAM_X + dx
      bush('Clevis' + j + str(i), s * w, 1312, 2065, 2.5, 8.7, m['gun'], body, 4.12)
      molded(
        'Ear' + j + str(i),
        [
          [(s * (w + v), h, q) for v, h in boxpath(0, y, 2.5, 7.2, 1.9)]
          for q, y in ((2071, 1312), (2081, 1317), (2098, 1322))
        ],
        m['lip'],
        body,
      )
    bush('DrivePin' + j, s * RAM_X, 1312, 2065, 13.5, 4, m['cnc'], body, 1.4)
    mount('PushJoint' + j, xyz((s * RAM_X, -56, -15)), mobile.parent)


def uprights(s, j, p, m):
  x = s * 325
  guide = [
    (865, 1622, 1782, 27),
    (913, 1627, 1777, 23),
    (964, 1649, 1785, 20),
    (1053, 1688, 1801, 18),
    (1184, 1736, 1815, 17),
    (1279, 1774, 1847, 17),
    (1334, 1806, 1901, 17),
    (1353, 1839, 1943, 15),
  ]
  rings = []
  for y in run(868, 1353, 35):
    a, b, w = curve(guide, y)
    rings.append([(x + u, y, z) for u, z in boxpath(0, (a + b) / 2, w, (b - a) / 2, 5, 16)])
  molded('Neck' + j, rings, m['cf'], p)
  support = []
  for z in run(1811, 2094, 34):
    lower, upper = curve(
      [
        (1811, 1310, 1334),
        (1839, 1317, 1354),
        (1877, 1327, 1374),
        (1958, 1342, 1391),
        (2041, 1349, 1389),
        (2070, 1354, 1384),
        (2094, 1364, 1378),
      ],
      z,
    )
    support.append(
      [(x + u, y, z) for u, y in boxpath(0, (lower + upper) / 2, 16, (upper - lower) / 2, 4)]
    )
  molded('Horn' + j, support, m['lip'], p)
  seam(
    'ShoulderParting' + j,
    [
      (x + s * 16.15, y, z)
      for z, y in [
        (1811, 1324),
        (1839, 1340),
        (1877, 1362),
        (1958, 1379),
        (2041, 1378),
        (2087, 1369),
      ]
    ],
    1.6,
    m['black'],
    p,
  )
  for i, (z, y) in enumerate(
    ((1817, 1319), (1867, 1351), (1968, 1370), (2032, 1371), (1796, 1297))
  ):
    bush('Bolt' + j + str(i), x + s * 16, y, z, 2, 5.3, m['gun'], p, 2.37, 14)
  # An inclined brace closes the triangular support seen through the rear.
  br = []
  for t in run(0, 1, 17):
    br.append(
      [(x + u, 889 + 357 * t, 1831 + 74 * t + v) for u, v in boxpath(0, 0, 10, 19 - 5 * t, 5)]
    )
  molded('InclinedBrace' + j, br, m['gun'], p)
  for i, z in enumerate((1896, 1985)):
    rings = []
    for t in run(0, 1, 16):
      rings.append(
        [
          (x + u, 1227 + (111 + 11 * i) * t, z + v + 18 * t)
          for u, v in boxpath(0, 0, 12, 10 + 8 * (2 * t - 1) ** 2, 3, 6)
        ]
      )
    molded('Tie' + j + str(i), rings, m['gun'], p)
    bush('TieBolt' + j + str(i), x, 1254 + 23 * i, z + 5, 15, 6, m['alloy'], p, 2.44)
  axle = 'AxleIn' + j
  bush(axle, x + s * 6, Y, Z, 24, 5.7, m['cnc'], p, 2.63)
  bush('AxleCap' + j, x + s * 30, Y, Z, 1, 7.35, m['gun'], p, 3.23)


def piston(s, j, p, m, body):
  # Fixed cylinder and telescoping rod, with 60 mm showing at rest.
  # The rod points down +Z in model space, anchored on the exit gland.
  x = s * RAM_X
  start = mount('RamGland' + j, xyz((x, 1312, 2005)), p)
  shaft = mount('RamRod' + j, parent=start)
  shaft['reach'] = 0.060
  shaft['endClearance'] = 0.0075
  lathe(
    'BrightRod' + j,
    [(a / 1000, r / 1000) for a, r in ((-7, 1), (-7, 4.25), (51.5, 4.25), (52.5, 3), (52.5, 1))],
    m['cnc'],
    shaft,
    axis=2,
    steps=24,
  )
  lathe(
    'Barrel' + j,
    [
      (a / 1000, r / 1000)
      for a, r in (
        (-102, 5),
        (-102, 12),
        (-97, 13),
        (-9, 13),
        (-3, 12),
        (-2, 10),
        (1, 10),
        (1, 5.1),
      )
    ],
    m['gun'],
    start,
    axis=2,
    steps=36,
  )
  bush('Socket' + j, x, 1312, 1911, 33, 9, m['cf'], p)
  bush('SocketBolt' + j, x + 14 * s, 1312, 1911, 2, 6, m['alloy'], p, 3.25)
  # A free eye sits between the moving ears, on the pin itself.
  bush('JointBall' + j, x, 1312, 2065, 5, 7.35, m['alloy'], body, 4.42)


def endplate(s, j, p, m):
  shape = [
    (1632, 1206),
    (1758, 1383),
    (1794, 1416),
    (1841, 1432),
    (2242, 1470),
    (2250, 1466),
    (2240, 1408),
    (2271, 1411),
    (2257, 1225),
    (2252, 1215),
    (2155, 1168),
    (1832, 1122),
    (1638, 1152),
    (1625, 1167),
  ]
  rings = [[(s * x, y, z) for z, y in shape] for x in (938, 949)]
  molded('Endplate' + j, rings, m['resin'], p, 4, False)
  strip = [(s * 944, y, z) for z, y in shape]
  seam('MouldLine' + j, strip + [strip[0]], 5.2, m['lip'], p, 10)
  for i in (0, 1):
    z = 2111 + 85 * i
    seam(
      'ExitSlot' + j + str(i),
      [(s * 949, 1284, z - 34), (s * 949, 1261, z - 22), (s * 949, 1251, z + 31)],
      5,
      m['floor'],
      p,
    )
  w = s * 896
  ear = []
  for z in run(1781, 2097, 30):
    a, b = curve(
      [
        (1781, 1207, 1215),
        (1880, 1264, 1288),
        (1951, 1311, 1340),
        (2016, 1346, 1371),
        (2080, 1358, 1381),
        (2097, 1367, 1372),
      ],
      z,
    )
    ear.append([(w + u, y, z) for u, y in boxpath(0, (a + b) / 2, 9, (b - a) / 2, 3.4)])
  molded('OutboardHorn' + j, ear, m['lip'], p)
  bush('TipPivot' + j, w + 8 * s, Y, Z, 22, 5.7, m['gun'], p, 2.6)
  for i, (z, y) in enumerate(((1836, 1242), (1935, 1314), (2012, 1355))):
    bush('EndFastener' + j + str(i), w + 9 * s, y, z, 2, 5.3, m['alloy'], p, 1.92)


def flaps(waist, m):
  p = mount('Swans', parent=waist)
  molded('Mainfoil', [stock(x) for x in run(-939, 939, 58)], m['coat'], p)
  pivot = mount('FlapPivot', xyz((0, Y, Z)), p)
  pivot['openRadians'] = -0.52
  mobile = mount('MovingPlane', xyz((0, -Y, -Z)), pivot)
  aerofoil(mobile, m)
  for s, j in sides():
    uprights(s, j, p, m)
    endplate(s, j, p, m)
    piston(s, j, p, m, mobile)
