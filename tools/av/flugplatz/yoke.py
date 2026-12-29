"""Flat racing yoke. The light row and the LCD carrier turn with the grips."""

from math import cos, sin, tau

from kit import lathe, material, mount
from meuspath.form import boxpath, curve, molded, run, seam, xyz

from .form import billet, pair, print_on

PITCH = -0.392
HUB = -0.561


def wheel(cabin, m):
  col = mount('Column', (0, -0.355, HUB), cabin)
  col.rotation_euler.x = PITCH
  lathe(
    'RackTunnel',
    [
      (-0.251, 0.028),
      (-0.159, 0.038),
      (-0.147, 0.067),
      (-0.119, 0.057),
      (-0.112, 0.036),
      (-0.112, 0.022),
    ],
    m['floor'],
    col,
    2,
    steps=32,
  )
  lathe(
    'Shaft',
    [
      (-0.197, 0.022),
      (-0.113, 0.027),
      (-0.088, 0.027),
      (-0.079, 0.035),
      (-0.041, 0.036),
      (-0.022, 0.032),
      (-0.022, 0.012),
      (-0.197, 0.012),
    ],
    m['hub'],
    col,
    2,
    steps=36,
  )
  for i in range(6):
    t = tau * i / 6
    lathe(
      'Cleat' + str(i),
      [(-0.126, 0.003), (-0.116, 0.006), (-0.111, 0.005), (-0.111, 0.002)],
      m['mg'],
      col,
      2,
      (0.047 * sin(t), 0.047 * cos(t), 0),
      steps=6,
    )
  wheel = mount('Handwheel', parent=col)
  lathe(
    'LockRing',
    [
      (-0.087, 0.034),
      (-0.087, 0.041),
      (-0.080, 0.046),
      (-0.076, 0.046),
      (-0.071, 0.041),
      (-0.052, 0.041),
      (-0.045, 0.044),
      (-0.039, 0.039),
      (-0.039, 0.029),
    ],
    m['gold'],
    wheel,
    2,
    steps=50,
  )
  for i in range(16):
    t = tau * i / 16
    lathe(
      'RingBore' + str(i),
      [(-0.0876, 0.001), (-0.0876, 0.0031), (-0.085, 0.0031), (-0.085, 0.001)],
      m['void'],
      wheel,
      2,
      (0.0372 * cos(t), 0.0372 * sin(t), 0),
      steps=10,
    )
  m.update(
    grasp=material('PitGrip', 0x27272B, 0.857),
    screen=material('InactiveLCD', 0x060E14, 0.839, 0.416),
    screenInk=material('LCDInk', 0xACC3DB, 0.49, 0.04, 0x6A8AA6),
    get=material('Charge', 0x17BF9B, 0.236, 0.165, 0x08EEBE),
    send=material('Discharge', 0xDEF636, 0.267, 0.115, 0xD2FC35),
    open=material('WingLED', 0x4A95EA, 0.26, 0.13, 0x009EFA),
  )
  cuts = [
    (-105, 71),
    (-85, 89),
    (-44, 88),
    (-35, 84),
    (36, 84),
    (45, 88),
    (86, 89),
    (105, 71),
    (106, 31),
    (94, 6),
    (102, -28),
    (103, -55),
    (79, -82),
    (42, -78),
    (29, -68),
    (-29, -68),
    (-42, -78),
    (-79, -82),
    (-103, -55),
    (-102, -28),
    (-94, 6),
    (-106, 31),
  ]
  molded('Rim', [[(x, y, z) for x, y in cuts] for z in (-36, 12)], m['carbon'], wheel, 3.41, False)
  billet('DisplayCase', (0, 6, 11), (141, 94, 17), m['gloss'], wheel, 6.6)
  billet('PanelLCD', (0, 6, 19), (133, 84, 5), m['screen'], wheel, 2.1)
  mount('DialMount', (0, 0.006, 0.024), wheel)['movingLCD'] = True
  shroud = [(x, y + 1, 22) for x, y in boxpath(0, 6, 67.5, 42.8, 4, steps=5)]
  seam('Bezel', [*shroud, shroud[0]], 1.4, m['mg'], wheel)
  for s, k in pair():
    grip(s, k, wheel, m)
    switches(s, k, wheel, m)
  matrix(wheel, m)


def grip(s, k, wheel, m):
  hull = [
    (-91, 63, -3, 6, 10),
    (-82, 106, -1, 12, 14),
    (-71, 126, 1, 20, 17),
    (-47, 137, 2, 18, 17),
    (-24, 139, -2, 17, 17),
    (8, 139, -2, 18, 19),
    (34, 136, 0, 20, 19),
    (58, 132, 5, 20, 21),
    (81, 126, 1, 18, 16),
    (96, 111, -6, 13, 13),
    (105, 93, -8, 7, 11),
  ]
  rows = []
  for y in run(-91, 105, 59):
    x, z, r, a = curve(hull, y)
    rows.append([(s * (x + r * cos(t)), y, z + a * sin(t)) for t in run(0, tau, 25)[:-1]])
  molded('Saddle' + k, rows, m['grasp'], wheel)
  seam('Kevlar' + k, [row[3] for row in rows], 1.12, m['weave'], wheel)
  seam('OuterBead' + k, [row[24] for row in rows], 0.84, m['hub'], wheel)
  # The upper finger bridge and the lower web both keep a free thumb opening.
  for j, n in enumerate([-1, 1]):
    molded(
      'Web' + k + str(j),
      [
        [(s * x, y * n, z) for y, z in [(b, -21), (a, -21), (a, 5), (b, 6)]]
        for x, b, a in (
          [(66, 65, 87), (91, 71, 111), (121, 68, 100), (131, 68, 89)]
          if n == 1
          else [(63, 60, 97), (84, 61, 99), (117, 62, 87), (132, 53, 75)]
        )
      ],
      m['carbon'],
      wheel,
      3,
    )
  for i, (y, r) in enumerate([(46, 66), (-42, 68)]):
    billet('Inset' + k + str(i), (s * r, y, 14), (7, 6, 10), m['hub'], wheel, 2)


def switches(s, k, wheel, m):
  for j, (x, y) in enumerate([(94, 79), (83, 53), (81, 19), (83, -16), (91, -49)]):
    b = mount('Key' + k + str(j), xyz((s * x, y, 12)), wheel)
    b.rotation_euler.z = s * 0.085
    lathe(
      'KeyRing' + k + str(j),
      [(-0.006, 0.007), (-0.004, 0.014), (0.014, 0.013), (0.016, 0.010), (0.013, 0.007)],
      m['seal'],
      b,
      2,
      steps=22,
    )
    lathe(
      'Push' + k + str(j),
      [(0.012, 0.004), (0.012, 0.010), (0.018, 0.010), (0.020, 0.008), (0.021, 0.001)],
      m['hot' if j == 0 else 'dial'],
      b,
      2,
      steps=22,
    )
    if j == 0:
      billet('IndexTab' + k, (0, 6, 21), (2, 7, 2), m['stripe'], b, 0.62)
  rotary = mount('Mix' + k, xyz((s * 51, -56, 12)), wheel)
  lathe(
    'Radial' + k,
    [
      (0, 0.006),
      (0.001, 0.018),
      (0.007, 0.017),
      (0.008, 0.011),
      (0.016, 0.01),
      (0.023, 0.008),
      (0.023, 0.001),
    ],
    m['rubber'],
    rotary,
    2,
    steps=35,
  )
  billet(
    'Dial' + k,
    (0, 0, 22),
    (11, 28, 12),
    m['pull' if s > 0 else 'gold'],
    rotary,
    3,
    (0, 0, s * 0.55),
  )
  for j, t in enumerate(run(-2.2, 2.2, 11)):
    seam(
      'Detent' + k + str(j),
      [(sin(t) * r, cos(t) * r, 8.4) for r in [13.2, 16.8]],
      0.9,
      m['dial'],
      rotary,
      6,
    )
  print_on(
    'Order' + k,
    'MAP' if s < 0 else 'TC',
    lambda x, y: (s * 56 + x, y - 75, 13.4),
    5,
    m['dial'],
    wheel,
  )


def matrix(wheel, m):
  for j in range(10):
    p = mount('Socket' + str(j), xyz(((j - 4.5) * 11, 66, 13)), wheel)
    lathe(
      'Drill' + str(j),
      [(-0.003, 0.002), (0.001, 0.005), (0.004, 0.0045), (0.005, 0.001)],
      m['void'],
      p,
      2,
      steps=18,
    )
    for key, mat in [('Draw', 'send'), ('Harvest', 'get')]:
      lamp = lathe(
        key + str(j),
        [(0.0045, 0.0017), (0.006, 0.0036), (0.007, 0.003), (0.007, 0.001)],
        m[mat],
        p,
        2,
        steps=16,
      )
      lamp.hide_render = True
  # LCD windows in mm relative to the dial datum. The driver can see
  # the physical row and charge scale even with the numerical HUD active.
  for label, x, y, h in [('KM/H', -49, 16, 8), ('RPM', -50, -19, 7)]:
    print_on(
      'LCD' + label.replace('/', ''),
      label,
      lambda u, v, x=x, y=y: (x + u, y + 6 + v, 22.6),
      h,
      m['screenInk'],
      wheel,
    )
  billet('Divide', (0, 3, 22.25), (118, 1.21, 0.74), m['screenInk'], wheel)
  billet('Reserve', (0, 41, 22.3), (116, 5, 1), m['mg'], wheel)
  for x in [-58, 0, 58]:
    billet('Half' + str(x), (x, 41, 23), (1.18, 9, 1), m['dial'], wheel)
  charge = mount('StateOfCharge', (-0.058, 0.041, 0.0234), wheel)
  billet('ChargeBand', (58, 0, 0), (116, 4.6, 0.63), m['get'], charge)
  print_on('DRSOff', 'DRS', lambda u, v: (43 + u, -13 + v, 22.55), 10, m['mg'], wheel)
  print_on('DRSOn', 'DRS', lambda u, v: (43 + u, -13 + v, 23.18), 10, m['open'], wheel)
  drs = mount('FlapTravel', (0.030, -0.025, 0.0227), wheel)
  billet('LiftBand', (13, 0, 0), (26, 3.1, 0.5), m['open'], drs)
