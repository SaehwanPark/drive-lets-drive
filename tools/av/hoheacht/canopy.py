"""Steep sill-to-roof tumblehome with a deep, arced front screen.

The sill, shoulder glass and roof meet along two section rails. Keep the
black pillar and fixed rear quarter when the frameless door moves away.
"""

from math import pi, sin

from kit import material, mount
from meuspath.form import curve, ease, molded, run, seam, skin, tint

from .extractor import lid
from .surface import rail, sides

# z, x where roof turns into upper side, its height, height on centreline
STOPS = [
  (-713, 757, 882, 896),
  (-658, 729, 923, 940),
  (-487, 687, 1026, 1052),
  (-300, 654, 1135, 1172),
  (-137, 622, 1219, 1265),
  (15, 599, 1251, 1306),
  (188, 590, 1261, 1320),
  (361, 591, 1254, 1322),
  (507, 593, 1237, 1307),
  (687, 597, 1197, 1263),
  (910, 599, 1130, 1188),
  (1174, 594, 1049, 1090),
  (1380, 591, 963, 991),
  (1517, 588, 910, 942),
]


def crown(s, u, z, d=0):
  x, h, mid = curve(STOPS, z)
  ramp = ease(-713, -420, z) * ease(290, -147, z)
  blend = ease(-713, -647, z)
  y = mid - (mid - h) * (0.68 * u * u + 0.32 * u**7)
  if blend < 1:
    y += (1 - blend) * (lid(s, u, -713)[1] - 896 + 14 * (0.68 * u * u + 0.32 * u**7))
  return s * x * u, y + d, z - 54 * (1 - u * u) * ramp


def rake(s, v, z, d=0):
  # v traces the window height. Its rear edge inclines with the B post.
  w = z + 89 * v * ease(105, 453, z) * ease(968, 453, z)
  x, y = rail(w)
  a, h, _ = curve(STOPS, w)
  x += (a - x) * (0.728 * v + 0.272 * v**2.6)
  return s * (x + d), y + v * (h - y), w


def hoop(s, j, p, door, m):
  bounds = [-712, -626, 453, 1162, 1517]
  values = [
    (-626, 0.056, 0.135),
    (-600, 0.067, 0.32),
    (-517, 0.062, 0.588),
    (-333, 0.04, 0.762),
    (-208, 0.036, 0.809),
    (-59, 0.031, 0.84),
    (159, 0.029, 0.859),
    (421, 0.035, 0.853),
    (453, 0.039, 0.836),
    (557, 0.049, 0.823),
    (791, 0.075, 0.795),
    (1008, 0.13, 0.705),
    (1139, 0.223, 0.513),
    (1162, 0.323, 0.419),
  ]

  def q(z):
    return curve(values, z)

  for i in (0, 3):
    skin(
      'Post' + j + str(i),
      [[rake(s, v, z) for v in run(0, 1, 17)] for z in run(bounds[i], bounds[i + 1], 18)],
      m['coat'],
      p,
      flip=s < 0,
    )
  lip = 'WindowTrim' + j
  trail = []
  for i in (1, 2):
    steps = run(bounds[i], bounds[i + 1], 58)
    for upper in (True, False):
      groups = [[], [], [], []]
      for z in steps:
        start, end = q(z)
        gap = curve(STOPS, z)[1] - rail(z)[1]
        r = min(10 / gap, 0.058) if upper else min(4 / gap, 0.014)
        a, b, c, t = (1, end + r, end, -1) if upper else (0, start - r, start, 1)
        groups[0].append([rake(s, v, z) for v in run(a, b, 5)])
        groups[1].append([rake(s, b, z), rake(s, c, z, 2), rake(s, c, z, -6)])
        groups[2].append(
          [rake(s, c, z, -6), rake(s, c + 0.012 * t, z, -11), rake(s, c + 0.018 * t, z, -17)]
        )
        groups[3].append([rake(s, b, z, -3), rake(s, b, z, -24), rake(s, a, z, -27)])
      for h, (rows, color) in enumerate(zip(groups, ('coat', 'gloss', 'gasket', 'liner'))):
        skin(
          lip + str(i) + str(h) + str(int(upper)),
          rows,
          m[color],
          door if i == 1 and not upper else p,
          flip=(s < 0) != upper,
        )
      if upper:
        trail.extend(r[-1] for r in groups[0])
  seam('RainEdge' + j, trail[:59] + trail[60:], 3.22, m['gasket'], p)
  # The glass is inset. Add a shadow reveal at the nose and the tail.
  for n, z in enumerate((-626, 1162)):
    start, end = q(z)
    path = [rake(s, v, z) for v in run(start, end, 8)]
    seam('Frit' + j + str(n), path, 5, m['gasket'], p)
    skin(
      'WindowEnd' + j + str(n),
      [path, [rake(s, v, z, -28) for v in run(start, end, 8)]],
      m['liner'],
      p,
      flip=n == 1,
    )
  for n, (a, b, key, mat) in enumerate(
    (
      (-626, 397, 'DoorPane', 'smoke'),
      (397, 453, 'PostSeal', 'gloss'),
      (453, 569, 'CentrePost', 'black'),
      (569, 1162, 'Quarter', 'smoke'),
    )
  ):
    front = n == 0
    support = door if front else p
    rows = []
    for z in run(a, b, 48 if mat == 'smoke' else 7):
      bottom, top = q(z)
      rows.append([rake(s, v, z, -6 if mat == 'smoke' else -3) for v in run(bottom, top, 14)])
    skin(key + j, rows, m[mat], support, flip=s < 0)
    if front or n == 2:
      for index, z in enumerate((a, b)):
        group = support if front and index == 1 else p
        seam(
          'BlackEdge' + str(n) + j + str(index),
          [rake(s, v, z, -3) for v in run(*q(z), 18)],
          3.7,
          m['gasket'],
          group,
        )
  spine = []
  for v in run(0.012, 0.919, 18):
    spine.append(
      [
        rake(s, v, z, d)
        for z, d in ((405, -6), (413, -25), (456, -53), (521, -45), (568, -17), (564, -4))
      ]
    )
  molded('PillarB' + j, spine, m['trim'], p)


def skylight(s, j, p, waist, m):
  for h, (a, b, key, border, finish) in enumerate(
    (
      (-713, -663, 'Scuttle', 1, 'cf'),
      (-663, -156, 'Windscreen', 0.944, 'smoke'),
      (-156, 673, 'RoofSkin', 0.907, 'resin'),
      (673, 1517, 'RearBlank', 0.903, 'resin'),
    )
  ):
    values = sorted({*run(a, b, 36), *[k[0] for k in STOPS if a < k[0] < b]})
    support = p if h != 3 else waist
    for n, (u, v, col) in enumerate(
      [(0, border, finish)] if border == 1 else [(0, border, finish), (border, 1, 'coat')]
    ):
      skin(
        key + j + str(n),
        [[crown(s, t, z) for t in run(u, v, 25 if not n else 6)] for z in values],
        m[col],
        support,
        flip=s > 0,
      )
    if h:
      seam(
        key + 'Edge' + j,
        [crown(s, border, z) for z in values],
        6.9 if h == 1 else 3,
        m['gasket'],
        support,
      )
    if h == 1:
      # Insulation bonded to the A post, just visible through the door.
      rows = []
      for z in run(-683, -112, 22):
        rows.append(
          [
            crown(s, t, z, d)
            for t, d in (
              (0.989, -4),
              (0.947, -5),
              (0.925, -23),
              (0.926, -38),
              (0.94, -53),
              (0.965, -66),
              (0.99, -64),
              (0.998, -35),
            )
          ]
        )
      molded('PostLiner' + j, rows, m['trim'], p)
      for i, z in enumerate((-663, -156)):
        seam(
          'BlackBand' + j + str(i),
          [crown(s, t, z) for t in run(0, border, 40)],
          9.5,
          m['gasket'],
          p,
        )
      skin(
        'ScreenBlackout' + j,
        [[crown(s, t, z, -0.9) for t in run(0.908, 0.95, 7)] for z in run(a, b, 27)],
        m['frit'],
        p,
        flip=s > 0,
        both=True,
      )
      skin(
        'ShadeTop' + j,
        [[crown(s, t, z, -1.1) for t in run(0, 0.914, 21)] for z in run(-181, -151, 3)],
        m['frit'],
        p,
        flip=s > 0,
        both=True,
      )
    if h == 2:
      skin(
        'HeadLining' + j,
        [[crown(s, t, z, -26) for t in run(0, 0.972, 17)] for z in values],
        m['liner'],
        p,
        flip=s < 0,
      )
    if h == 3:
      seam('Keyline' + j, [crown(s, t, a) for t in run(0, 0.91, 27)], 3.5, m['gasket'], support)

  # Two staggered blades. Their pivots sit below the bottom frit.
  def wipe(u, z, h):
    return crown(-1 if u < 0 else 1, abs(u), z, h)

  a, b, c = (-0.33, 0.083, 0.852) if s > 0 else (-0.859, -0.501, 0.206)
  y = -654 if s > 0 else -634
  seam(
    'Blade' + j,
    [wipe(a + (c - a) * t, y - 14 * sin(pi * t), 7) for t in run(0, 1, 28)],
    5.1,
    m['gasket'],
    p,
  )
  seam(
    'Wiper' + j,
    [
      wipe(b - 0.31, -693, 2),
      wipe(b - 0.298, -679, 13),
      wipe(b - 0.254, -673, 14),
      wipe(b + 0.101, y, 10),
    ],
    5.7,
    m['floor'],
    p,
  )
  seam(
    'UClip' + j,
    [wipe(b + 0.101, y - 8, 4), wipe(b + 0.101, y - 7, 23), wipe(b + 0.165, y, 19)],
    6,
    m['gun'],
    p,
  )
  seam('Rocker' + j, [wipe(b - 0.31, -693, -12), wipe(b - 0.31, -693, 12)], 14, m['rubber'], p)


def roof_vanes(s, j, p, m):
  for i, u in enumerate((0.199, 0.409, 0.631, 0.868)):
    long = i == 3
    rings = []
    start = 239 if long else 346 - 15 * i
    end = 671
    for z in run(start, end, 22):
      t = (z - start) / (end - start)
      x, y, w = crown(s, u, z)
      h = (42 if long else 29) * ease(0, 0.26, t) * (1 - 0.19 * t)
      section = []
      for offset, d, b in (
        (-17, -4, 0),
        (-16, 2, 0),
        (-10, 5, 0),
        (-5, 6, 0),
        (-3, 4, 1),
        (3, 4, 1),
        (4, 6, 0),
        (9, 5, 0),
        (14, 2, 0),
        (15, -4, 0),
      ):
        section.append((x + s * offset, y + d + h * b - offset * 0.14 * u, w))
      rings.append(section)
    molded('Fence' + j + str(i), rings, m['lip'], p)


def superstructure(sight, waist, doors, m):
  m.update(
    frit=material('BlackFrit', 0x111822, 0.243, 0.174),
    smoke=tint(material('Insulated', 0x658189, 0.123, 0.417), 0.214),
    silver=material('Silvering', 0x929DAA, 0.11, 0.79),
  )
  p = mount('Hoops', parent=sight)
  for s, j in sides():
    hoop(s, j, p, doors[j], m)
    skylight(s, j, p, waist, m)
    roof_vanes(s, j, p, m)
