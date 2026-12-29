"""Windshield, hardtop and tapering engine fairing share one upper seal."""

from math import pi, sin

from kit import lathe, material, mount
from meuspath.form import outer, run, seam, skin, tint, xyz

from .form import pair, print_on
from .stations import spine


def crown(s, a, t):
  # a runs from the centreline to the cant rail. t runs towards the tail.
  x = a * (366 + 7 * sin(t * pi) - 16 * t)
  h = 979 - 42 * ((t - 0.5) / 0.5) ** 2 - 30 * a * a - 36 * a**7
  z = (-333 + 208 * a**2.45) * (1 - t) + (399 + 32 * a * a) * t
  return s * x, h, z


def lower(s, a):
  z = -940 + 439 * a**2.73
  return spine(s, 478 * a, z)


def windshield(s, a, t):
  x, h, z = outer(lower(s, a), crown(s, a, 0), t)
  f = t * (1 - t)
  return x + s * 138 * a * f, h + (117 - 48 * a) * f, z - 155 * f


def wall(s, t, p):
  """Exact edges are shared with the rounded front glass and hardtop."""
  x0, y0, z0 = windshield(s, 1, t)
  base = spine(s, 478 - 7 * p, -501 + 1030 * p)
  top = crown(s, 1, p)
  return tuple(
    v + q - (a * (1 - t) + b * t)
    for v, q, a, b in zip((x0, y0, z0), outer(base, top, t), lower(s, 1), crown(s, 1, 0))
  )


def boot(s, a, p):
  x, y, z = crown(s, a, 1)
  v = outer((x, y, z), spine(s, 370 * a, 1728 - 190 * a * a), p)
  f = p * (1 - p)
  return v[0] + s * 100 * f * a, v[1] + 143 * f - 105 * f * a * a, v[2]


def tail_window(s, t, p):
  x, y, z = wall(s, t, 1)
  foot = spine(s, 471 - 90 * p, 529 + 1009 * p)
  head = boot(s, 1, p)
  x1, h1, z1 = outer(foot, head, t)
  x0, h0, z0 = outer(wall(s, 0, 1), wall(s, 1, 1), t)
  return x1 + (x - x0) * (1 - p), h1 + (y - h0) * (1 - p), z1 + (z - z0) * (1 - p)


def windshield_bar(s, x, y):
  u = abs(x) / 388
  a, h, z = windshield(s, u, 0.911 + y / 508)
  return a, h + 2.9, z - 3.4


def enclosure(front, rear, m):
  m.update(
    poly=tint(material('Lexan', 0x6893AB, 0.112, 0.39), 0.237),
    frit=material('Frit', 0x121820, 0.171, 0.31),
  )
  roof = mount('Bubble', parent=front)
  for s, k in pair():
    across = run(0, 1, 38)
    for i, (a, b, key) in enumerate(
      [(0, 0.035, 'frit'), (0.035, 0.845, 'poly'), (0.845, 1, 'frit')]
    ):
      rows = [[windshield(s, r, t) for r in across] for t in run(a, b, 21 if i == 1 else 5)]
      skin('Windscreen' + k + str(i), rows, m[key], roof, flip=s > 0, both=True)
    for i, (a, b, key) in enumerate([(0, 0.088, 'stripe'), (0.088, 1, 'carbon')]):
      rows = [[crown(s, r, t) for r in across] for t in run(a, b, 28 if i else 4)]
      skin('Roof' + k + str(i), rows, m[key], roof, flip=s > 0, both=True)
    skin(
      'Spine' + k,
      [[boot(s, r, t) for r in across] for t in run(0, 1, 52)],
      m['graphite'],
      rear,
      flip=s > 0,
      both=True,
    )
    lining = []
    for p in run(0, 1, 23):
      row = []
      for u in across:
        x, y, z = crown(s, u, p)
        row.append((x, y - 10.5, z + 14 * (1 - p)))
      lining.append(row)
    skin('InnerShell' + k, lining, m['liner'], roof, both=True)
    skin('Bonding' + k, [lining[0], [crown(s, a, 0) for a in across]], m['seal'], roof, both=True)
    seam('CrashPad' + k, lining[0], 8, m['fabric'], roof)
    side(s, k, roof, rear, m)
    sill(s, k, roof, rear, m)
    instruments(s, k, roof, m)
  print_on(
    'TopStrip',
    'VOLT MOTORSPORT',
    lambda x, y: windshield_bar(1 if x < 0 else -1, x, y),
    38,
    m['stripe'],
    roof,
    0.082,
    0.183,
  )
  sign(roof, m)
  aerial(roof, m)


def side(s, k, roof, rear, m):
  for i, (start, end, key) in enumerate(
    [(0, 0.07, 'frit'), (0.07, 0.942, 'poly'), (0.942, 1, 'frit')]
  ):
    skin(
      'DoorGlass' + k + str(i),
      [[wall(s, t, p) for p in run(start, end, 26)] for t in run(0, 1, 21)],
      m[key],
      roof,
      flip=s > 0,
      both=True,
    )
  for i, (start, end, key) in enumerate(
    [(0, 0.10, 'carbon'), (0.10, 0.65, 'stripe'), (0.65, 1, 'graphite')]
  ):
    skin(
      'RearQuarter' + k + str(i),
      [[tail_window(s, t, p) for p in run(start, end, 19)] for t in run(0, 1, 24)],
      m[key],
      rear,
      flip=s > 0,
      both=True,
    )
  seam('Cant' + k, [crown(s, 1, t) for t in run(0, 1, 24)], 9.4, m['carbon'], roof)
  seam('Apost' + k, [wall(s, t, 0) for t in run(0, 1, 25)], 9.5, m['graphite'], roof)
  seam('Bpost' + k, [wall(s, t, 1) for t in run(0, 1, 28)], 14, m['frit'], roof)
  seam('EndRail' + k, [boot(s, 1, t) for t in run(0, 1, 36)], 5.6, m['graphite'], rear)
  seam('FritLine' + k, [crown(s, u, 1) for u in run(0, 1, 28)], 2, m['frit'], roof)
  for j, p in enumerate([0.122, 0.889]):
    seam('Glide' + k + str(j), [wall(s, t, p) for t in run(0, 1, 21)], 3.3, m['dark'], roof)
  foot = [lower(s, u) for u in run(0, 1, 38)] + [wall(s, 0, t) for t in run(0.025, 1, 40)]
  seam('Bond' + k, foot, 8.3, m['seal'], roof)
  seam('Resin' + k, [(x + s * 4, h + 4, z - 4) for x, h, z in foot], 2.6, m['frit'], roof)
  for j in range(8):
    x, h, z = wall(s, 0.068, 0.083 + 0.108 * j)
    lathe(
      'GlazingPeg' + k + str(j),
      [(-0.003, 0.002), (-0.002, 0.004), (0.002, 0.004), (0.003, 0.0017)],
      m['mg'],
      roof,
      0,
      xyz((x, h, z)),
      steps=9,
    )
  rows = []
  for t in [0, 0.10, 0.156]:
    rows.append([wall(s, t, p) for p in run(0, 1, 32)])
  skin(
    'Strip' + k,
    [[(x + s * 2, h, z) for x, h, z in row] for row in rows],
    m['frit'],
    roof,
    both=True,
  )

  def patch(u, v):
    x, h, z = wall(s, 0.085 + v / 382, 0.722 - s * u / 985)
    return x + s * 5, h, z

  print_on('Number' + k, 'VX 06', patch, 32, m['stripe'], roof, 0.085, 0.166)


def sill(s, k, roof, rear, m):
  # An eye-shaped cowl surrounds the curved foot of the windscreen.
  skin(
    'Scuttle' + k,
    [[spine(s, 478 * a, z) for z in run(-940, lower(s, a)[2], 18)] for a in run(0.018, 1, 38)],
    m['carbon'],
    roof,
    both=True,
  )
  skin(
    'ForwardShoulder' + k,
    [[spine(s, x, z) for x in run(478, 570, 8)] for z in run(-940, -501, 26)],
    m['coat'],
    roof,
    flip=s > 0,
    both=True,
  )
  skin(
    'DoorBase' + k,
    [
      [spine(s, x, z) for x in run(478 - 7 * p, 570, 9)]
      for p, z in ((p, -501 + 1030 * p) for p in run(0, 1, 48))
    ],
    m['coat'],
    roof,
    flip=s > 0,
    both=True,
  )
  p1 = (785 - 529) / 1009
  skin(
    'DoorBack' + k,
    [[spine(s, x, 529 + 1009 * p) for x in run(471 - 90 * p, 570, 10)] for p in run(0, p1, 19)],
    m['graphite'],
    rear,
    flip=s > 0,
    both=True,
  )


def aerial(root, m):
  for i, (a, t, l) in enumerate([(0.0, 0.26, 158), (0.128, 0.77, 84)]):
    x, h, z = crown(1, a, t)
    lathe(
      'Base' + str(i),
      [(-0.006, 0.016), (0.009, 0.016), (0.015, 0.008), (0.015, 0.003), (-0.006, 0.003)],
      m['seal'],
      root,
      1,
      xyz((x, h, z)),
      steps=18,
    )
    seam(
      'Whip' + str(i),
      [(x, h + 8, z), (x, h + 31, z + 4), (x, h + l, z + 0.215 * l)],
      1.57,
      m['gloss'],
      root,
    )


def sign(roof, m):
  from math import cos

  def station(x, z):
    a, t = abs(x) / 360, (z + 333) / 732
    for _ in range(4):
      a = abs(x) / (366 + 7 * sin(t * pi) - 16 * t)
      t = (z + 333 - 208 * a**2.45) / (732 + 32 * a * a - 208 * a**2.45)
    u, y, v = crown(-1 if x < 0 else 1, a, t)
    return u, y + 0.88, v

  # Offset the open sectors to clear the two antenna glands.
  for j, (start, stop, pigment) in enumerate(
    [(-1.272, 1.021, 'stripe'), (1.455, 4.80, 'stripe'), (4.84, 4.946, 'coat')]
  ):
    skin(
      'Arc' + str(j),
      [[station(r * cos(t), 66 + r * sin(t)) for r in (150, 165)] for t in run(start, stop, 65)],
      m[pigment],
      roof,
      flip=True,
      both=True,
    )
  for j, (a, b, c, d) in enumerate(
    [
      ((-50, 189), (22, 189), (-116, 52), (-38, 52)),
      ((-116, 52), (-91, 101), (83, 52), (108, 101)),
      ((27, 65), (93, 65), (-51, -55), (-36, -55)),
    ]
  ):
    skin(
      'Bolt' + str(j),
      [
        [station(*outer(outer(a, c, t), outer(b, d, t), u)) for u in run(0, 1, 5)]
        for t in run(0, 1, 22)
      ],
      m['stripe'],
      roof,
      both=True,
    )


def instruments(s, k, roof, m):
  from math import cos

  from meuspath.form import curve

  from .stations import trace

  rows = []
  for z in run(-954, -654, 27):
    x, r, h = curve(
      [
        (-954, 258, 18, 0),
        (-890, 268, 48, 33),
        (-796, 283, 59, 69),
        (-725, 298, 68, 51),
        (-654, 309, 69, 1),
      ],
      z,
    )
    rows.append([trace(s, x + r * cos(a), z, -7 + h * sin(a) ** 1.53) for a in run(0, pi, 25)])
  skin('Blister' + k, rows, m['carbon'], roof, both=True)
  # A small service cutout beside each shoulder. Black base liner,
  # rolled upper ledge, insulated loop and corner locks.
  loops = []
  for scale, rise in [(1.15, 1.8), (1.045, 14), (1, 16), (0.919, 9), (0.896, 3), (0.17, 2.6)]:
    ring = []
    for a in run(0, 2 * pi, 42)[:-1]:
      z = -739 + scale * 120 * sin(a)
      x = 497 + sin(a) * 22 + scale * (40 + 11 * sin(a)) * cos(a)
      ring.append(trace(s, x, z, rise + (5 + sin(a) * 6) * max(0, min(1, (scale - 0.901) * 9))))
    loops.append(ring)
  skin('LipMould' + k, loops[:3], m['ink'], roof, wrap=True, both=True)
  skin('Insulation' + k, loops[2:5], m['carbon'], roof, wrap=True, both=True)
  skin('Well' + k, loops[4:], m['void'], roof, wrap=True, both=True)
  seam(
    'Lead' + k,
    [
      trace(s, 497 + 22 * cos(t) + 10 * sin(t), -726 + 39 * sin(t), 9 + 25 * cos(t) ** 2)
      for t in run(-pi / 2, pi / 2, 17)
    ],
    5,
    m['pull'],
    roof,
  )
  lathe(
    'ServiceCap' + k,
    [(0, 0.004), (0.021, 0.014), (0.026, 0.014), (0.027, 0.001)],
    m['mg'],
    roof,
    1,
    xyz(trace(s, 496, -716)),
    steps=12,
  )
  for j in range(3):
    for p in range(3 - j):
      lathe(
        'Ports' + k + str(j) + str(p),
        [(-0.003, 0.009), (0.004, 0.008), (0.004, 0.001)],
        m['graphite'],
        roof,
        1,
        xyz(trace(s, 440 + j * 47, -934 - p * 59 - 21 * j)),
        steps=14,
      )
