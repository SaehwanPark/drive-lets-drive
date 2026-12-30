"""Foamed bucket in the survival cell, knee bolsters and battery enclosure."""

from flugplatz.form import billet, pair, path, print_on
from galgenkopf.drive import can
from kit import material, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin, xyz

# Height, back z at the spine, half-width, distance to front of bolsters.
UPRIGHT = [
  (163, 81, 192, 161),
  (204, 151, 221, 215),
  (274, 195, 225, 290),
  (351, 229, 216, 262),
  (419, 250, 204, 225),
  (499, 268, 224, 219),
  (590, 278, 242, 212),
  (654, 283, 235, 163),
  (714, 290, 175, 38),
  (789, 291, 131, 22),
  (861, 302, 101, 25),
]


def back(y, u, h=0):
  z, w, b = curve(UPRIGHT, y)
  t = abs(u)
  a = curve(
    [(0, 0.0), (0.4, 0.027), (0.695, 0.079), (0.804, 0.159), (0.868, 0.34), (0.94, 0.861), (1, 1)],
    t,
  )[0]
  return (w * u, y, z - a * b - h)


def bucket(p, m):
  us = run(-1, 1, 52)
  ys = run(163, 861, 66)
  shell = [[back(y, u) for u in us] for y in ys]
  skin('BucketBack', shell, m['carbon'], p, both=True)
  skin('ShellPadding', [[back(y, u, 17) for u in us] for y in ys], m['seatPad'], p, both=True)
  for s, k in pair():
    skin(
      'SideReturn' + k, [[back(y, s, h) for h in (0, 21)] for y in ys], m['carbon'], p, both=True
    )
    seam('WingEdge' + k, [back(y, s, 17) for y in ys], 8.3, m['velour'], p)
    seam('SupportPipe' + k, [back(y, 0.722 * s, 18.4) for y in ys], 3.84, m['grasp'], p)
    for j in range(4):
      y = 279 + j * 89
      billet(
        'Foam' + k + str(j),
        back(y, 0.34 * s, 19),
        (126, 79, 33),
        m['seatPad'],
        p,
        12,
        (0.214, 0, 0),
      )
    # Stitching follows the high edge that wraps around each shoulder.
    seam(
      'SeatEdge' + k, [back(y, 0.935 * s, 17.35) for y in run(245, 701, 42)], 1.32, m['chalk'], p, 6
    )
    billet(
      'SidePadding' + k, (s * 180, 207, -177), (41, 111, 392), m['seatPad'], p, 19, (-0.168, 0, 0)
    )
  molded(
    'SeatPan',
    [
      [(x, y, z) for x, y in boxpath(0, h, r, d, 14)]
      for z, r, h, d in (
        (-393, 125, 238, 18),
        (-351, 157, 239, 29),
        (-244, 168, 208, 32),
        (-59, 177, 187, 35),
        (75, 190, 172, 32),
        (162, 194, 166, 15),
      )
    ],
    m['seatPad'],
    p,
  )
  for i in range(6):
    z = -337 + i * 56
    seam(
      'PanSeam' + str(i),
      [(x, 243 - z * 0.186 - 37, z) for x in (-125, 0, 125)],
      1.24,
      m['grasp'],
      p,
    )
  billet('Recess', (0, 757, 265), (264, 220, 74), m['seatPad'], p, 35)
  # The scoop and curved door impose a taper on the upper ear.
  for s, k in pair():
    ear = []
    for y in run(673, 860, 23):
      z, w, a = curve(
        [
          (673, 217, 163, 56),
          (721, 140, 189, 134),
          (795, 148, 186, 158),
          (836, 159, 180, 122),
          (860, 192, 151, 52),
        ],
        y,
      )
      ear.append([(s * x, y, z0) for x, z0 in boxpath(w, z, 21, a, 16)])
    molded('HeadPad' + k, ear, m['seatPad'], p)
    seam('SafetyYellow' + k, [a[0] for a in ear], 7.61, m['yellow'], p)
    molded(
      'Restraint' + k,
      [
        [(s * (x + 6), y, z) for x, z in boxpath(w, 215, 13, 72, 10)]
        for y, w in ((674, 192), (740, 213), (799, 202), (835, 174), (853, 141))
      ],
      m['yellow'],
      p,
    )
    billet('BeltGuide' + k, (s * 96, 617, 222), (87, 36, 67), m['tray'], p, 14)
    billet('WebSlot' + k, (s * 96, 620, 187), (71, 19, 10), m['void'], p, 4)
  seam(
    'HeadTrim',
    [(-131, 868, 239), (-105, 890, 266), (0, 895, 263), (105, 890, 266), (131, 868, 239)],
    11.7,
    m['yellow'],
    p,
  )


def energy(par, m):
  billet('CellTray', (-260, 251, -176), (221, 233, 593), m['carbon'], par, 24)
  billet('PowerLid', (-260, 367, -176), (227, 23, 583), m['tray'], par, 10)
  for s, k in pair():
    billet('BatteryFlange' + k, (-260 + s * 91, 380, -162), (19, 7, 521), m['mg'], par, 2)
    for i, z in enumerate(run(-390, 82, 8)):
      can(
        'Torx' + k + str(i),
        (-260 + s * 91, 384, z),
        [(-4, 0.1), (-4, 4), (2, 4), (2, 0.1)],
        m['nut'],
        par,
        1,
      )
    seam(
      'BatteryFeed' + k,
      path(
        [
          (-256 + s * 51, 246, -454),
          (-269 + s * 35, 256, -599),
          (-289 + s * 27, 186, -662),
          (-281 + s * 22, 149, -835),
        ]
      ),
      13.4,
      m['hv'],
      par,
    )
  print_on(
    'EnergyType',
    'HV  PACK',
    lambda u, v: (-257 + u, 381, -194 - v),
    17,
    m['ice'],
    par,
    0.139,
    0.137,
    0.928,
  )
  print_on('Isolate', 'ISOLATE', lambda u, v: (-257 + u, 381, -241 - v), 11, m['lemon'], par)
  can(
    'Interlock',
    (-243, 380, -324),
    [(-4, 1), (-4, 37), (6, 37), (13, 31), (15, 19), (15, 1)],
    m['yellow'],
    par,
    1,
  )
  billet('SafetyPlug', (-243, 406, -324), (49, 38, 36), m['web'], par, 11)
  # Circular vent and short corrugated supply hose beside the battery.
  q = mount('DuctSocket', xyz((-258, 475, -583)), par)
  q.rotation_euler.z = 0.383
  q.rotation_euler.x = -0.294
  for i, (r0, r1, d, mat) in enumerate(
    ((37, 46, -6, 'mg'), (30, 38, -1, 'lip'), (0.4, 30, -8, 'void'))
  ):
    can('Nozzle' + str(i), (0, 0, d), [(-72, r0), (-72, r1), (2, r1), (3, r0)], m[mat], q)
  for i in range(5):
    a = (i - 2) * 10
    l = (29**2 - a * a) ** 0.5
    seam('Deflector' + str(i), [(-l, a, -3), (l, a, -3)], 1.76, m['lip'], q)
  seam(
    'DuctTube',
    path([(-258, 455, -633), (-304, 431, -713), (-273, 377, -767)]),
    41,
    m['tray'],
    par,
    16,
  )
  for i in range(8):
    can(
      'DuctRib' + str(i), (0, 0, -20 - i * 9), [(-2, 42), (-2, 48), (2, 48), (2, 42)], m['tray'], q
    )


def cell(trim, m):
  m.update(
    yellow=material('HeadStripe', 0xFAD520, 0.546, 0.19),
    seatPad=material('ConformalFoam', 0x34353B, 0.95),
  )
  p = mount('Seat', xyz((92, 0, 0)), trim)
  bucket(p, m)
  energy(trim, m)
  # Black rear wall behind the restraint, with an inspection shelf.
  molded(
    'Bulkhead',
    [
      [(x, y, z) for x, y in boxpath(0, h, w, d, r)]
      for z, w, h, d, r in (
        (393, 368, 467, 343, 84),
        (437, 379, 462, 344, 64),
        (566, 364, 451, 359, 92),
      )
    ],
    m['well'],
    trim,
  )
  billet('FuseShelf', (-247, 514, 180), (182, 56, 387), m['carbon'], trim, 18)
  for i in range(3):
    can(
      'Socket' + str(i),
      (-287 + 46 * i, 548, 118),
      [(-5, 1), (-5, 14), (7, 14), (11, 9), (11, 1)],
      m['dark'],
      trim,
      1,
    )
    seam(
      'Lead' + str(i),
      path([(-287 + 46 * i, 550, 118), (-286 + 48 * i, 594, 223), (-318 + 44 * i, 510, 391)]),
      6,
      m['mg'],
      trim,
    )
  for s, k in pair():
    seam(
      'RollStructure' + k,
      path(
        [
          (s * 311, 232, 346),
          (s * 310, 626, 374),
          (s * 240, 831, 374),
          (s * 151, 874, 374),
          (0, 900, 374),
        ]
      ),
      20,
      m['tray'],
      trim,
    )
