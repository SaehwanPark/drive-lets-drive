"""Service view below the removable intake covers.

The large foil wraps group the actual after-treatment stages. Keep three
distinct cable routes, a transverse bridge and a pair of inlet trunks.
"""

from math import cos, pi, sin

from flugplatz.form import billet, pair, path
from kit import mount
from meuspath.form import boxpath, curve, molded, run, seam, skin

from .drive import can


def foil(s, k, par, m):
  def blanket(z, t):
    x, y, r, h = curve(
      [
        (1401, 78, 537, 48, 53),
        (1468, 85, 556, 74, 80),
        (1565, 95, 557, 87, 101),
        (1747, 99, 517, 92, 138),
        (1836, 89, 476, 83, 124),
        (1923, 65, 419, 51, 79),
        (1994, 42, 329, 36, 48),
      ],
      z,
    )
    return s * (x + r * cos(t)), y + h * sin(t), z

  skin(
    'GoldFoil' + k,
    [[blanket(z, t) for t in run(0, 2 * pi, 39)[:-1]] for z in run(1401, 1994, 33)],
    m['gold'],
    par,
    wrap=True,
    flip=s < 0,
  )
  for j, z in enumerate((1492, 1601, 1746, 1855, 1895)):
    seam(
      'ShieldFold' + k + str(j), [blanket(z, t) for t in run(0, 2 * pi, 38)], 2.87, m['hot'], par
    )
  seam('LongJoint' + k, [blanket(z, 1.02) for z in run(1401, 1994, 33)], 3.71, m['hot'], par)
  seam(
    'PostTurbine' + k,
    path([(s * 31, 491, 1225), (s * 53, 529, 1303), (s * 75, 528, 1401), (s * 86, 540, 1465)]),
    39,
    m['burn'],
    par,
  )
  seam(
    'ToOutlet' + k,
    path([(s * 65, 427, 1923), (s * 45, 333, 1990), (s * 26, 238, 2065), (0, 224, 2192)]),
    38,
    m['burn'],
    par,
  )
  seam(
    'Wastegate' + k,
    path(
      [
        (s * 62, 462, 1221),
        (s * 99, 387, 1381),
        (s * 173, 327, 1590),
        (s * 148, 228, 1838),
        (s * 67, 135, 2001),
        (s * 54, 126, 2193),
      ]
    ),
    24,
    m['hot'],
    par,
  )
  for j, (z, a) in enumerate([(1581, 1.435), (1678, 1.235), (1771, 1.51)]):
    tag = k + str(j)
    x, y, q = blanket(z, a)
    billet('ShieldBoss' + tag, (x, y, q), (47, 14, 55), m['hot'], par, 5)
    can(
      'SensorThread' + tag,
      (x, y, q),
      [(3, 1), (4, 10), (19, 10), (19, 7), (27, 6), (27, 1)],
      m['mach'],
      par,
      1,
    )
    seam(
      'LambdaLead' + tag,
      path(
        [
          (x, y + 23, z),
          (x + s * 12, y + 44, z + 8),
          (s * (175 + 2 * j), 692 - 15 * j, z + 31),
          (s * (214 + 7 * j), 624, z + 22),
          (s * 222, 578, 1888),
        ]
      ),
      4.1,
      m['line'],
      par,
    )
    seam('ThermalSleeve' + tag, [(x, y + 23, z), (x + s * 12, y + 44, z + 8)], 5.78, m['burn'], par)
  rows = []
  for z in run(1449, 1918, 19):
    x = 263 + 0.113 * (z - 1449)
    rows.append(
      [
        (s * (x + a), 683 - 0.109 * (z - 1449) + b, z)
        for a, b in boxpath(0, 0, 131 - 0.094 * (z - 1449), 33, 14)
      ]
    )
  molded('AirBridge' + k, rows, m['carbon'], par)
  seam('CaseBand' + k, [r[4] for r in rows], 4, m['tray'], par)
  seam(
    'AirTrunk' + k,
    path([(s * 258, 692, 1449), (s * 271, 705, 1387), (s * 271, 746, 1371)]),
    39,
    m['under'],
    par,
  )
  seam(
    'LeadCover' + k,
    path(
      [
        (s * 361, 609, 1882),
        (s * 241, 592, 1906),
        (s * 224, 565, 1888),
        (s * 201, 565, 1677),
        (s * 197, 519, 1415),
        (s * 321, 501, 1218),
      ]
    ),
    10,
    m['wax'],
    par,
  )


def underbody(par, m):
  skin(
    'EngineTray',
    [
      [(s * x, y, z) for s, x in [(-1, h), (-1, h - 30), (-1, 40), (1, 40), (1, h - 30), (1, h)]]
      for z, h, y in [
        (-1822, 534, 123),
        (-1734, 484, 101),
        (-1567, 429, 82),
        (-1048, 439, 82),
        (-891, 589, 86),
        (1021, 614, 88),
        (1458, 621, 85),
        (1741, 622, 88),
      ]
    ],
    m['under'],
    par,
    both=True,
  )
  for s, k in pair():
    seam(
      'Skid' + k,
      [
        (s * x, y, z)
        for x, y, z in [
          (418, 99, -1746),
          (404, 80, -1570),
          (404, 80, -1131),
          (439, 84, -819),
          (479, 83, 1092),
          (479, 81, 1593),
          (554, 88, 1741),
        ]
      ],
      4.52,
      m['mg'],
      par,
    )
    skin(
      'LongStrake' + k,
      [
        [(s * x, y, z) for y in (74, 132)]
        for x, z in [(439, -1689), (439, -1420), (449, -1093), (516, -883)]
      ],
      m['tray'],
      par,
      both=True,
    )
    billet('FireWall' + k, (s * 307, 432, 639), (618, 666, 34), m['tray'], par, 12)
    billet('Cradle' + k, (s * 403, 326, 665), (58, 486, 103), m['carbon'], par, 9)
    seam(
      'TransmissionMount' + k,
      [(s * 450, 214, 638), (s * 470, 152, 869), (s * 363, 147, 1182)],
      27,
      m['tray'],
      par,
    )
    seam(
      'InnerRoofRail' + k,
      [(s * 524, 724, 682), (s * 456, 708, 1103), (s * 433, 692, 1402), (s * 441, 589, 1928)],
      15,
      m['wax'],
      par,
    )
    for n, z in enumerate((1441, 1921)):
      y = 729 if n == 0 else 638
      seam(
        'BraceMotor' + k + str(n),
        [(0, y, z), (s * 386, y - 12, z), (s * 419, y - 44, z)],
        12,
        m['tray'],
        par,
      )
      for j, x in enumerate((53, 303, 381)):
        can(
          'Fastener' + k + str(n) + str(j),
          (s * x, y - 11 * x / 386, z),
          [(1, 1), (1, 9), (12, 9), (15, 6), (15, 1)],
          m['mach'],
          par,
          1,
        )


def pack(par, m):
  frame = mount('HeatManagement', parent=par)
  for s, k in pair():
    foil(s, k, frame, m)
  underbody(frame, m)
