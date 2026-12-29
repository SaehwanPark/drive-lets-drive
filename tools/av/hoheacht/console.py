"""Short PDK tower, centre bridge and ribbed aluminium foot controls."""

from math import cos, pi, sin, tau

from kit import lathe, mount
from lettering import printline
from meuspath.form import boxpath, molded, run, seam, skin, xyz

from .cell import pad
from .surface import sides


def tower(trim, m):
  # z, lower width, height at top of bridge, half width at the seam
  bays = [
    (-505, 158, 459, 143),
    (-379, 157, 497, 147),
    (-312, 148, 482, 139),
    (-243, 133, 470, 126),
    (-169, 117, 451, 112),
    (-74, 113, 430, 103),
    (-28, 112, 413, 98),
    (-17, 110, 396, 93),
    (-8, 110, 323, 90),
    (35, 109, 306, 86),
    (136, 111, 302, 84),
    (159, 112, 342, 91),
    (163, 112, 372, 96),
    (215, 112, 370, 93),
    (375, 113, 399, 99),
    (450, 131, 444, 110),
    (503, 160, 474, 126),
  ]
  rows = []
  for z, b, y, a in bays:
    rows.append(
      [
        (x, h, z)
        for x, h in (
          (-b, 149),
          (-b, min(y - 60, 295)),
          (-a, y - 43),
          (-a, y - 14),
          (-a + 8, y - 4),
          (-a + 16, y),
          (a - 16, y),
          (a - 8, y - 4),
          (a, y - 14),
          (a, y - 43),
          (b, min(y - 60, 295)),
          (b, 149),
        )
      ]
    )
  molded('TransmissionTunnel', rows, m['hide'], trim)
  for s, k in sides():
    seam(
      'TunnelBind' + k, [(s * (a - 7), y - 6, z) for z, b, y, a in bays[:8]], 4.4, m['alloy'], trim
    )
    section = [
      (-425, 154, 363, 474),
      (-371, 162, 366, 471),
      (-267, 139, 354, 446),
      (-214, 125, 351, 425),
      (-159, 121, 345, 409),
      (-132, 119, 354, 397),
      (-117, 118, 364, 384),
    ]
    molded(
      'KneeRest' + k,
      [
        [
          (s * (u - 0.029 * (v - b)), v, z)
          for u, v in boxpath(a, (b + h) / 2, 14, (h - b) / 2, 11, 14)
        ]
        for z, a, b, h in section
      ],
      m['velvet'],
      trim,
    )
    for j in range(2):
      seam(
        'KneeThread' + str(j) + k,
        [(s * (a + 13), max(h - 16 - 5 * j, b + 4), z) for z, a, b, h in section],
        0.92,
        m['thread'],
        trim,
      )
    # Outboard flange holds the cup recess to the armrest.
    molded(
      'Bridge' + k,
      [
        [(s * x, v, z) for x, v in boxpath(a, (y + 291) / 2, 15, (y - 291) / 2, 6)]
        for a, y, z in (
          (99, 416, -76),
          (91, 409, -29),
          (88, 399, 9),
          (87, 378, 127),
          (87, 371, 168),
          (95, 383, 212),
        )
      ],
      m['resin'],
      trim,
    )
  pad('Armrest', 0, 396, 303, 206, 92, 267, 43, m['velvet'], trim, (-0.079, 0, 0))
  for s, k in sides():
    seam(
      'RestSeam' + k,
      [
        (s * x, h, z)
        for x, h, z in (
          (71, 386, 170),
          (77, 414, 176),
          (82, 427, 194),
          (82, 432, 226),
          (81, 443, 352),
          (78, 447, 407),
        )
      ],
      1.1,
      m['thread'],
      trim,
    )


def cup(trim, m):
  support = mount('BottleWell', xyz((0, 389, 73)), trim)
  support.rotation_euler.x = 0.155
  # Cut through the deck and seat the rolled lip over the opening.
  rays = [(cos(t), sin(t)) for t in run(0, tau, 64)[:-1]]

  def edge(r, h):
    return [(x * r, h, z * r) for x, z in rays]

  def outside(h):
    return [(x * r, h, z * r) for x, z in rays for r in (86 / (x**8 + z**8) ** 0.125,)]

  skin(
    'CupDeck',
    [edge(53.3, -13), outside(-13), outside(-2), edge(53.3, -2), edge(53.3, -13)],
    m['resin'],
    support,
    flip=True,
    wrap=True,
    smooth=False,
  )
  lathe(
    'RoundRecess',
    [
      xyz(q)
      for q in (
        (-100, 0.23),
        (-98, 47),
        (-12, 53),
        (14, 56),
        (21, 55),
        (25, 51),
        (25, 47),
        (23, 44),
        (18, 44),
        (-79, 41),
        (-85, 0.3),
      )
    ],
    m['deep'],
    support,
    1,
  )
  lathe(
    'CupBead',
    [xyz(q) for q in ((17, 56), (21, 56), (24, 54), (25, 51), (25, 48), (21, 48), (17, 51))],
    m['lip'],
    support,
    1,
  )
  for i in range(3):
    t = tau * i / 3
    pad(
      'CupTab' + str(i),
      41 * sin(t),
      -2,
      41 * cos(t),
      12,
      37,
      9,
      3.1,
      m['gun'],
      support,
      (0.049, t, 0),
    )


def gate(trim, m):
  p = mount('PdkTop', xyz((0, 458, -174)), trim)
  p.rotation_euler.x = 0.216
  molded(
    'ConsoleGlass',
    [
      [(x, y, z) for x, y in boxpath(0, -6, a, b, 8, 6)]
      for z, a, b in (
        (-205, 118, 11),
        (-189, 128, 14),
        (-84, 115, 14),
        (-5, 99, 14),
        (113, 92, 14),
        (142, 86, 11),
        (157, 76, 3),
      )
    ],
    m['piano'],
    p,
  )
  for i in range(3):
    x = (i - 1) * 31
    pad('Roller' + str(i), x, 19, -139, 22, 22, 28, 7, m['gun'], p)
    for n in range(4):
      pad('Knurl' + str(i) + '_' + str(n), x + 4 * n - 6, 28, -139, 1.6, 4, 15, 0.73, m['bell'], p)
  for s, k in sides():
    lathe(
      'SeatHeat' + k,
      [xyz(q) for q in [(2, 1), (3, 18), (24, 18), (27, 15), (27, 1)]],
      m['gun'],
      p,
      1,
      xyz((s * 89, 0, -143)),
      32,
    )
    pad('HeatMark' + k, s * 89, 27, -153, 2.5, 2, 6, 0.8, m['cnc'], p)
  pad('ShiftFrame', 0, 15, 0, 144, 17, 205, 8, m['bell'], p)
  pad('ShiftSurround', 0, 23, 0, 135, 9, 197, 4.3, m['velvet'], p)
  border = [(x, 27.34, z) for x, z in boxpath(0, 0, 57, 89, 9)]
  seam('ShiftBind', border + [border[0]], 0.93, m['thread'], p)
  pad('ShiftInner', 0, 26, 0, 92, 5.3, 164, 2.54, m['deep'], p)
  readout = mount('Range', xyz((-49, 30, 0)), p)
  readout.rotation_euler.x = -pi / 2
  for i, letter in enumerate('PRND'):
    printline('Range' + letter, letter, 0, 21 - 14 * i, 0.45, 6.92, m['porcelain'], readout)
  indicator = mount('Selected', xyz((-41, 30, 21)), p)
  pad('DriveMark', 0, 0, 0, 4.21, 2.45, 6, 1.1, m['lampYellow'], indicator)
  selector = mount('Selector', xyz((0, 26, 21)), p)
  rings = []
  for h, b, l, sl in (
    (-3, 38, 55, 0),
    (5, 37, 50, 1),
    (17, 31, 41, 3),
    (33, 24, 29, 0),
    (50, 19, 22, -2),
    (65, 18, 19, 0),
  ):
    rings.append(
      [
        (
          (b + 2 * cos(t * 7 + sl)) * cos(t),
          h + 2 * sin(4 * t),
          (l + 2 * sin(t * 6 + sl)) * sin(t) + h * 0.145,
        )
        for t in run(0, tau, 36)[:-1]
      ]
    )
  molded('ShiftBag', rings, m['velvet'], selector)
  stalk = mount('PdkLever', xyz((0, 61, 8)), selector)
  stalk.rotation_euler.x = 0.146
  lathe(
    'Ferrule',
    [xyz(q) for q in [(-6, 2), (-5, 18), (4, 19), (37, 24), (45, 23), (45, 1)]],
    m['alloy'],
    stalk,
    1,
  )
  for s, k in sides():
    pad('FingerInset' + k, s * 20, 19, 0, 5, 25, 11, 2.43, m['gun'], stalk, (0, 0, -s * 0.132))
  molded(
    'Knob',
    [
      [(x, h, z) for x, z in boxpath(0, 0, u, v, u * 0.85, v * 0.855, 8)]
      for h, u, v in [
        (37, 23, 22),
        (41, 29, 31),
        (53, 33, 34),
        (68, 30, 32),
        (76, 26, 27),
        (78, 23, 23),
      ]
    ],
    m['velvet'],
    stalk,
  )
  lathe(
    'ShiftTop',
    [xyz(q) for q in [(77, 0.16), (77, 23), (79, 23), (81, 21), (82, 0.12)]],
    m['piano'],
    stalk,
    1,
  )
  label = mount('GearScript', xyz((0, 82.33, 0)), stalk)
  label.rotation_euler.x = -pi / 2
  printline('ShiftTag', 'PDK', 0, 0, 0, 7, m['thread'], label, 0.127)
  pad('CoinTray', 0, 6, 123, 86, 12, 36, 5, m['deep'], p)


def pedals(p, m):
  foot = mount('PedalBox', xyz((-348, 0, 0)), p)
  for key, x, y, z, w, h, a in (
    ('FootRest', -165, 198, -412, 79, 211, -0.381),
    ('ServicePedal', -21, 296, -459, 97, 53, -0.273),
    ('AcceleratorPedal', 105, 205, -431, 58, 178, -0.231),
  ):
    base = mount(key, xyz((x, y, z)), foot)
    base.rotation_euler.x = a
    pad(key + 'Backing', 0, h / 2, -6, w + 5, h + 5, 17, 6, m['rubber'], base)
    pad(key + 'Alloy', 0, h / 2, 3, w, h, 5, 2.46, m['cnc'], base)
    for i in range(4 if w > 90 else 3):
      pad(
        key + 'Tread' + str(i),
        w * 0.239 * (i - (1.5 if w > 90 else 1)),
        h / 2,
        6,
        8,
        h - 13,
        4,
        1.88,
        m['deep'],
        base,
      )
    if key == 'ServicePedal':
      seam('ControlRod', [(0, 20, -15), (0, 47, -55), (0, 157, -71)], 11, m['gun'], base)
    else:
      pad(key + 'Pivot', 0, -4, -5, 68, 28, 63, 11, m['gun'], base)


def console(p, m):
  tower(p, m)
  cup(p, m)
  gate(p, m)
  pedals(p, m)
