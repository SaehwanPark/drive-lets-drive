"""Open twill spoke boxes, suede grips, yellow index and two PDK paddles."""

from math import cos, pi, radians, sin

from kit import block, lathe, material, mount

from .form import boxpath, molded, run, seam, skin, xyz
from .instruments import printline

COLUMN = -0.481
TILT = -0.357


def cover(wheel, m, radius):
  def tip(a, t, u=0):
    squeeze = max(0, cos(a * 2)) ** 6
    thumb = max(0, cos(4 * (abs(sin(a)) - 0.332))) ** 7 * squeeze
    r = radius + cos(t) * (17 + squeeze * 1.2 + u) - thumb * 5.3
    return (r * cos(a), r * sin(a), sin(t) * (18 + 2.5 * squeeze + u))

  cross = run(0, 2 * pi, 24)[:-1]
  # Separate the narrow band so there is no decal or z-fighting.
  for i, (a, b, n, mat) in enumerate(((91.6, 448.4, 173, 'ultra'), (88.4, 91.6, 5, 'index'))):
    rows = [[tip(radians(theta), t) for t in cross] for theta in run(a, b, n)]
    skin('HandRim' + str(i), rows, m[mat], wheel, True, True)
  for i, d in enumerate((36, 87.85, 92.15, 144, 232, 308)):
    seam(
      'GripJoint' + str(i),
      [tip(radians(d), t, 0.07) for t in run(0, 2 * pi, 24)],
      0.52,
      m['channel'],
      wheel,
      6,
    )
  for i in range(2):
    seam(
      'CrossLace' + str(i),
      [tip(a, pi - 0.22 + i * 0.172, 0.36) for a in run(0, 2 * pi, 160)],
      0.46,
      m['yarn'],
      wheel,
      5,
    )


def spoke(wheel, m, key, angle, slope):
  deck = mount('Spoke' + key, parent=wheel)
  deck.rotation_euler.y = -radians(angle)

  def row(w, h, r, z, delta):
    return [
      (x, y + slope * (x - 47), z - (x - 56) * 0.256 + delta * y)
      for x, y in boxpath(107, 0, w, h, r, steps=6)
    ]

  # Return the inside walls all the way to the back of each opening.
  rows = [
    row(*p)
    for p in (
      (60, 29, 12, -1, 0),
      (60, 28, 11, 11, 0),
      (60, 27, 11, 23, 0),
      (58, 25, 10, 26, 0),
      (48, 18, 8, 26.3, 0),
      (46, 16, 7, 25, 0),
      (45, 15, 6, 21, 0),
      (45, 15, 6, 4, 0),
      (46, 16, 7, 1, 0),
      (47, 18, 8, -1, 0),
      (57, 28, 10, -2, 0),
    )
  ]
  skin('WindowSpoke' + key, rows + [rows[0]], m['weave'], deck, wrap=True)
  seam('SpokeLip' + key, rows[5] + [rows[5][0]], 1.76, m['gasket'], deck)


def stalk(column, m, s, k):
  seam(
    'SwitchArm' + k,
    [(s * 29, 7, -94), (s * 64, 16, -87), (s * 103, 27, -68)],
    10,
    m['seal'],
    column,
  )
  molded(
    'Lever' + k,
    [[(s * x, y, z) for y, z in boxpath(29, -69, 16, 23, 8)] for x in (96, 149, 156)],
    m['trim'],
    column,
  )
  for j in range(4):
    seam(
      'Setting' + k + str(j),
      [(s * 134, 22 + 4 * j, -45), (s * (140 + 3 * (j % 2)), 22 + 4 * j, -45)],
      0.76,
      m['chalk'],
      column,
      5,
    )
  block('Tap' + k, xyz((s * 148, 29, -69)), (0.006, 0.033, 0.048), m['seal'], column, 0.002)
  if s == 1:
    seam('TripStem', [(36, -24, -91), (62, -35, -89), (89, -41, -76)], 7, m['seal'], column)
    block('TripLever', (0.108, -0.044, -0.072), (0.047, 0.021, 0.031), m['trim'], column, 0.007)
    printline('TripSelect', '+ / -', 108, -44, -55, 4, m['chalk'], column)


def paddle(parent, m, s, key):
  root = mount('Paddle' + key, xyz((s * 65, 0, -36)), parent)
  molded(
    'ShiftArm' + key,
    [[(s * x, y, z) for y, z in boxpath(4, 0, 16, 7, 4)] for x in (-19, 41)],
    m['trim'],
    root,
  )
  rows = []
  for y in run(-51, 63, 28):
    f = y / 65
    x = 53 - 14 * f * f
    w = 13 - 4 * f**6
    rows.append([(s * u, y, z) for u, z in boxpath(x, 7 + 6 * f * f, w, 4, 4, 3)])
  molded('Blade' + key, rows, m['piping'], root)
  seam('BladeEdge' + key, [r[0] for r in rows], 1.5, m['forged'], root, 6)
  printline('Change' + key, '+' if s > 0 else '-', s * 45, 46, 15, 10, m['chalk'], root)


def steering(spec, cabin, m):
  m['ultra'] = material('Ultrasuede', 0x313137, 0.94, 0.03)
  m['index'] = material('YellowStripe', 0xFFC714, 0.683)
  column = mount('Column', (0, -spec['drop'], COLUMN), cabin)
  column.rotation_euler.x = TILT
  wheel = mount('Handwheel', parent=column)
  cover(wheel, m, spec['rim'] * 1000)
  for key, angle, slope in (('L', 180, -0.071), ('R', 0, 0.071), ('Low', -90, 0)):
    spoke(wheel, m, key, angle, slope)
  for s, k in ((-1, 'L'), (1, 'R')):
    paddle(wheel, m, s, k)
    stalk(column, m, s, k)
  lathe(
    'Sleeve',
    [
      xyz((a, b))
      for a, b in ((-186, 3), (-182, 40), (-143, 43), (-90, 42), (-65, 43), (-53, 43), (-49, 1))
    ],
    m['trim'],
    column,
    2,
  )
  lathe(
    'Boss',
    [
      xyz((a, b))
      for a, b in (
        (-60, 8),
        (-59, 42),
        (-23, 44),
        (-10, 55),
        (11, 67),
        (21, 70),
        (25, 67),
        (28, 48),
        (28, 11),
      )
    ],
    m['gasket'],
    wheel,
    2,
  )
  lathe(
    'AirbagRing',
    [xyz((a, b)) for a, b in ((17, 62), (20, 67), (27, 67), (33, 61), (34, 56), (23, 57))],
    m['seat'],
    wheel,
    2,
  )
  lathe(
    'HornRim',
    [xyz((a, b)) for a, b in ((24, 50), (27, 56), (35, 55), (35, 51))],
    m['forged'],
    wheel,
    2,
  )
  rows = []
  for z, r in ((20, 47), (32, 51), (36, 50), (40, 42), (43, 24), (44, 9)):
    rows.append([(r * cos(t), r * sin(t), z) for t in run(0, 2 * pi, 66)[:-1]])
  molded('HornPad', rows, m['ultra'], wheel)
  # A game identity in the centre. No crest artwork.
  printline('DriverMark', 'GT2-R', 0, 0, 45, 9, m['forged'], wheel, 0.21)
