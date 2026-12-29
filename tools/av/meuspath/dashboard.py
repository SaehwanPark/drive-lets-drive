"""Swept upper pad, deep eyebrow, four vents and the separate stopwatch."""

from kit import block, lathe, mount

from .form import boxpath, curve, ease, molded, run, seam, skin, xyz
from .instruments import dial, printline, ticks


def shape(x):
  d = abs(x + 342)
  arch = curve(
    ((0, 916), (45, 911), (108, 888), (188, 851), (226, 828), (263, 811), (303, 805)), d
  )[0]
  deflect = ease(265, 65, d)
  height = 813 - 11 * ease(488, 682, abs(x))
  brow = max(arch, height)
  front = -388 - 3 * deflect + 18 * (x / 700) ** 2
  return front, height, brow


def crown(parent, m):
  rows = []
  lid = []
  # The upper pad curls down over the dials. Its lower surface stays
  # above all five lips while receding into shadow at the bulkhead.
  for x in run(-685, 685, 154):
    z, base, h = shape(x)
    edge = -753 + 118 * (x / 689) ** 2
    rows.append(
      [
        (x, y, p)
        for p, y in (
          (edge, base - 87),
          (edge, base - 11),
          (edge + 24, base - 4),
          (edge + 57, base - 1),
          (-588, base),
          (-548, base + (h - base) * 0.235),
          (-502, base + (h - base) * 0.61),
          (z - 84, h - 3.4),
          (z - 52, h + 1),
          (z - 23, h + 1.1),
          (z - 9, h - 0.7),
          (z - 2, h - 4),
          (z, h - 10),
          (z - 5, h - 16),
          (z - 14, h - 19),
          (z - 47, h - 20),
          (-526, h - 25),
          (-552, base - 71),
          (-554, base - 123),
          (edge + 63, base - 128),
        )
      ]
    )
    lid.append((x, h + 2, z - 56))
  molded('InstrumentPad', rows, m['seat'], parent)
  seam('DoubleSewn', lid, 1.04, m['yarn'], parent, 6)
  seam('LowerSewn', [(x, y, z - 5.5) for x, y, z in lid], 1, m['yarn'], parent, 6)
  # Dark recess behind the five separate instruments.
  back = []
  for x in run(-586, -95, 46):
    z, base, h = shape(x)
    back.append([(x, y, q) for y, q in boxpath((h + 636) / 2, -536, (h - 636) / 2, 29, 16)])
  molded('DialCavity', back, m['channel'], parent)
  for s in (-1, 1):
    molded(
      'BrowReturn' + str(s),
      [[(x, y, z) for x, z in boxpath(-342 + 235 * s, -462, 9, 61, 7)] for y in (665, 811)],
      m['channel'],
      parent,
    )
  for s, k in ((-1, 'L'), (1, 'R')):
    seam(
      'Demist' + k,
      [(s * x, shape(s * x)[1] + 1, -687 + x * x * 0.000214) for x in run(116, 555, 35)],
      6,
      m['gasket'],
      parent,
    )
    seam('DashEnd' + k, [(s * 664, y, -418) for y in run(542, 788, 12)], 7, m['trim'], parent)
  # One continuous curved knee shelf, lower on the passenger side.
  cards = []
  for x in run(-683, 683, 113):
    d = abs(x + 342)
    h = 695 - 23 * ease(293, 45, d)
    z = -385 + 19 * (x / 688) ** 2
    cards.append(
      [
        (x, y, q)
        for y, q in (
          (h - 4, -565),
          (h, -520),
          (h, z - 25),
          (h - 4, z - 6),
          (h - 14, z),
          (h - 30, z + 3),
          (h - 108, z - 2),
          (h - 142, z - 26),
          (h - 179, z - 89),
          (h - 210, z - 146),
          (h - 218, -564),
          (h - 191, -636),
          (h - 71, -624),
        )
      ]
    )
  molded('KneeBolster', cards, m['seat'], parent)
  for k, a, b in (('Drivers', -681, -112), ('Passenger', 107, 678)):
    strip = []
    for x in run(a, b, 63):
      z = -379 + 19 * (x / 688) ** 2
      h = 677 - 23 * ease(293, 45, abs(x + 342))
      strip.append([(x, y, q) for y, q in boxpath(h, z, 21, 12, 9)])
    molded('Fascia' + k, strip, m['weave'], parent)
    seam(
      'Joint' + k,
      [(x, y - 4, z - 1) for (x, y, z) in [r[13] for r in strip]],
      1.45,
      m['gasket'],
      parent,
    )
  # An unbroken leather surface over the passenger airbag.
  cards = []
  for x in run(103, 674, 51):
    z, base, h = shape(x)
    cards.append([(x, y, q) for y, q in boxpath((h + 665) / 2, z - 61, (h - 665) / 2, 60, 21)])
  molded('PassengerPad', cards, m['seat'], parent)
  molded(
    'GloveLid',
    [
      [(x, y, z + 0.13 * (y - 619)) for x, y in boxpath(346, 593, 224, 59, 13)]
      for z in (-407, -363, -355)
    ],
    m['basket'],
    parent,
  )
  block('LatchPocket', (0.356, 0.614, -0.347), (0.123, 0.03, 0.016), m['gasket'], parent, 0.007)
  block('GlovePull', (0.356, 0.617, -0.337), (0.107, 0.011, 0.014), m['forged'], parent, 0.004)
  block('Plaque', (0.421, 0.68, -0.358), (0.106, 0.032, 0.008), m['forged'], parent, 0.002)
  printline('Kit', 'GT2-R', 421, 680, -353, 11, m['seal'], parent, 0.28)


def nozzle(parent, m, key, center, width, skew=0):
  group = mount('Nozzle' + key, xyz(center), parent)

  def points(w, h, z):
    return [(x + y * skew, y, z) for x, y in boxpath(0, 0, w, h, 9)]

  molded(
    'Barrel' + key,
    [points(width + 11, 54, -66), points(width + 10, 51, -13), points(width + 4, 44, -7)],
    m['seat'],
    group,
  )
  molded('AirSlot' + key, [points(width, 41, -9), points(width, 41, -6)], m['throat'], group)
  edge = points(width + 2, 42, 4)
  seam('VentFrame' + key, edge + [edge[0]], 3.2, m['forged'], group)
  skin(
    'VentEdge' + key,
    [points(width + 1, 42, 5), points(width, 40, -9)],
    m['gasket'],
    group,
    wrap=True,
  )
  for j in range(5):
    y = 14 * j - 28
    block(
      'Vane' + key + str(j),
      xyz((y * skew, y, -1)),
      xyz((2 * width - 6, 2.85, 8.5)),
      m['trim'],
      group,
      0.0013,
      (-0.16, 0, 0),
    )
  block('AirLever' + key, (0, 0, 0.005), (0.033, 0.012, 0.012), m['piping'], group, 0.003)
  block('AirKey' + key, (0, 0.002, 0.011), (0.029, 0.004, 0.004), m['forged'], group, 0.0015)


def timer(parent, m):
  group = mount('Stopwatch', (0, 0.813, -0.548), parent)
  # Two flat banks with the small raised circular timer between.
  for s in (-1, 1):
    key = str(s)
    block(
      'Demister' + key,
      (s * 0.083, 0.001, -0.018),
      (0.081, 0.008, 0.173),
      m['channel'],
      group,
      0.003,
    )
    for j in range(12):
      block(
        'TopLouvre' + key + str(j),
        xyz((s * 85, 6, -93 + j * 13.6)),
        (0.073, 0.006, 0.003),
        m['trim'],
        group,
        0.001,
        (-0.33, 0, 0),
      )
  rows = []
  for z in run(-110, 69, 31):
    a = ease(-112, 37, z)
    rows.append([(x, y, z) for x, y in boxpath(0, 5 + 18 * a, 37 + 18 * a, 15 + 54 * a, 39, 56)])
  molded('TimerHood', rows, m['seat'], group)
  o = mount('Cover', (0, 0.041, 0.085), group)
  o.rotation_euler.x = -0.236
  clock = dial('Chrono', o, 0, 0, 0, 38, m, m['field'])
  ticks(
    clock,
    m,
    33,
    90,
    360,
    60,
    5,
    ['60', '5', '10', '15', '20', '25', '30', '35', '40', '45', '50', '55', ''],
    4,
    7,
    3.9,
  )
  second = mount('ChronoSecond', (0, 0, 0.006), clock)
  seam('StopHand', [(0, -6, 0), (0, 31, 0)], 0.87, m['orange'], second)
  lathe(
    'ChronoPin',
    [(0.004, 0.0002), (0.004, 0.002), (0.008, 0.0019), (0.009, 0.0002)],
    m['forged'],
    clock,
    2,
    steps=16,
  )
  lathe(
    'InsetDial',
    [(0.001, 0.0001), (0.001, 0.011), (0.002, 0.011), (0.002, 0.0001)],
    m['seal'],
    clock,
    2,
    (0, -0.013, 0),
    steps=28,
  )
  for key, length, width, z in (('Hour', 6, 0.89, 3), ('Minute', 9, 0.67, 4)):
    pivot = mount('Chrono' + key, xyz((0, -13, z)), clock)
    seam('Clock' + key, [(0, -2, 0), (0, length, 0)], width, m['chalk'], pivot)
  printline('ChronoText', 'GT', 0, 11, 1, 4.1, m['chalk'], clock)


def dashboard(trim, m):
  parent = mount('Dash', parent=trim)
  crown(parent, m)
  timer(parent, m)
  nozzle(parent, m, 'Left', (-614, 751, -363), 43, -0.123)
  nozzle(parent, m, 'Right', (614, 751, -363), 43, 0.123)
  block('VentL', (-0.621, 0.719, -0.489), (0.118, 0.142, 0.188), m['seat'], parent, 0.016)
  block('CentreFace', (0, 0.733, -0.451), (0.235, 0.15, 0.138), m['seat'], parent, 0.02)
  for s, k in ((-1, 'L'), (1, 'R')):
    nozzle(parent, m, 'Main' + k, (s * 53, 751, -368), 49, 0.069 * s)
    block(
      'VentPillar' + k, (s * 0.008, 0.75, -0.362), (0.016, 0.081, 0.012), m['trim'], parent, 0.003
    )
    block(
      'VentScroll' + k, (s * 0.007, 0.751, -0.356), (0.01, 0.041, 0.008), m['forged'], parent, 0.003
    )
  molded(
    'SwitchSurround',
    [[(x, y, z) for x, y in boxpath(-585, 638, 88, 53, 37)] for z in (-397, -367, -359)],
    m['weave'],
    parent,
    smooth=False,
  )
  for x, k in ((-627, 'Lights'), (-543, 'Start')):
    lathe(
      'Switch' + k,
      [
        (q * 0.001, r * 0.001)
        for q, r in ((-29, 2), (-31, 38), (-15, 39), (-2, 36), (0, 33), (0, 2))
      ],
      m['gloss'],
      parent,
      2,
      xyz((x, 632, -354)),
      steps=38,
    )
    lathe(
      'SwitchRing' + k,
      [(q * 0.001, r * 0.001) for q, r in ((-7, 35), (-6, 37), (1, 36), (2, 34), (0, 33))],
      m['forged'],
      parent,
      2,
      xyz((x, 632, -354)),
      steps=38,
    )
    block(
      'Ignition' + k,
      xyz((x, 632, -351)),
      (0.017, 0.049, 0.026),
      m['piping'],
      parent,
      0.006,
      (0, 0, 0.39 if x > -600 else -0.13),
    )
    block('Dot' + k, xyz((x, 645, -337)), (0.005, 0.013, 0.004), m['forged'], parent, 0.001)
