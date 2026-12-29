"""Twin dark outlets, scavenge mesh and low diffuser from B95, 127, 227–235."""

from math import cos, hypot, pi, sin

from kit import block, lathe, material, mesh, mount

from .form import boxpath, molded, outer, run, seam, skin, xyz
from .grille import contour, radius, screen
from .quarters import edge
from .service import panels
from .tail import end, opening

PORT = 582
HEIGHT = 266
TIP = 2176


def bell(parent, m, s, k):
  origin = (s * PORT, HEIGHT, TIP)
  path = contour()

  def row(u, v):
    a = end(s * (578 + 133 * u), HEIGHT + 102 * v)

    def ring(r, z):
      x = u * r / hypot(u, v)
      return s * (PORT + x), HEIGHT + v * r / hypot(u, v), TIP + z - 0.233 * x

    rim = ring(98, 3)
    ang = u / hypot(u, v)
    near = end(s * (589 + 98 * ang), rim[1])
    walls = []
    for t in (0, 0.09, 0.21, 0.41, 0.61, 0.756, 0.85, 0.933):
      x = 578 + 133 * u
      proj = end(s * (x + (589 + 98 * ang - x) * t), a[1] + t * (near[1] - a[1]))
      walls.append(outer(proj, outer(a, rim, t), t**3))
    return [
      *walls,
      rim,
      ring(94, 6),
      ring(88, 8),
      ring(85, 6),
      ring(82, 1),
      ring(81, -14),
      ring(80, -49),
    ]

  skin('Outlet' + k, [row(u, v) for u, v in path + [path[0]]], m['dry'], parent, s > 0)

  def turn(name, profile, kind, n=69):
    lathe(
      name + k,
      [(z * 0.001, r * 0.001) for z, r in profile],
      m[kind],
      parent,
      2,
      xyz(origin),
      steps=n,
    )

  turn('Soot', [(-92, 2), (-77, 83), (-47, 91), (-40, 83), (-58, 51), (-64, 2)], 'throat')
  turn(
    'Tip',
    [(-153, 41), (-87, 64), (-32, 68), (-3, 68), (0, 66), (-1, 64), (-27, 64), (-99, 52)],
    'fast',
  )
  turn(
    'Rolled', [(-19, 65), (-13, 66), (-3, 65.5), (0.8, 63), (1, 61.7), (-2, 60), (-13, 60)], 'rim'
  )
  turn('Inner', [(-46, 42), (-37, 62), (-6, 61), (-2, 60), (-3, 56), (-97, 43)], 'deposit')
  mesh(
    'CarbonBlack' + k,
    [
      xyz((s * PORT + 59 * cos(a), HEIGHT + 59 * sin(a), TIP - 51)) for a in run(0, 2 * pi, 62)[:-1]
    ],
    [list(range(62))],
    m['deposit'],
    parent,
  )
  # A bent titanium link between the transverse can and the independent tailpiece.
  path = [
    (335, 222, 1930),
    (432, 222, 1930),
    (508, 228, 1950),
    (548, 242, 1988),
    (571, 258, 2037),
    (581, HEIGHT, 2085),
  ]
  seam('Gases' + k, [(s * x, y, z) for x, y, z in path], 41, m['tempered'], parent, 32)
  for j in (0, 1):
    x = 394 + j * 47
    lathe(
      'Joint' + k + str(j),
      [(-0.007, 0.038), (-0.006, 0.048), (0.005, 0.048), (0.007, 0.037)],
      m['ti'],
      parent,
      0,
      xyz((s * x, 222, 1930)),
      steps=32,
    )
    block(
      'Clamp' + k + str(j), xyz((s * x, 181, 1954)), (0.016, 0.019, 0.036), m['ti'], parent, 0.004
    )


def vents(parent, m):
  def port(u, v, d):
    a, b = radius(u, v, 0.197, 0.591 if v > 0 else 0.184)
    return end((392 - 33 * b) * a, 246 + 50 * b - 11 * a * a, d)

  opening('Ejector', parent, m, 1, (-445, 445, 164, 313), port, 'dry', -43)
  screen(
    'Ejector',
    parent,
    lambda u, v, d: port(u, v, -35 - d),
    m['rim'],
    m['throat'],
    387,
    51,
    10,
    1.13,
    True,
  )
  for s, k in ((-1, 'L'), (1, 'R')):

    def corner(u, v, d, s=s):
      a, b = radius(u, v, 0.37, 0.36)
      return end(s * (784 + 61 * a + 9 * b), 253 + 59 * b + 6 * a, d)

    opening('Side' + k, parent, m, s, (711, 866, 164, 368), corner, 'dry', -56)
    screen(
      'Side' + k,
      parent,
      lambda u, v, d, corner=corner: corner(u, v, -39 - d),
      m['wire'],
      m['throat'],
      82,
      63,
      9,
      1.31,
      s > 0,
    )
    reach = [end(s * x, 164) for x in run(435, 866, 52)]
    reach.extend([edge(s, z, 164) for z in run(1957, 1641, 33)])
    rows = []
    for x, _, z in reach:
      rows.append(
        [
          (x + s * a, y, z + max(b, 1639 - z))
          for a, y, b in (
            (-32, 146, -120),
            (-16, 142, 2),
            (1, 144, 9),
            (4, 153, 10),
            (1, 165, 3),
            (-2, 167, -5),
            (-60, 169, -36),
          )
        ]
      )
    molded('TraySide' + k, rows, m['dry'], parent)

    def apron(z, t, d=0, s=s):
      top = 508 - 140 * ((z - 1641) / 319) ** 1.6
      return edge(s, z, 164 + t * (top - 164), d)

    skin(
      'Deflector' + k,
      [[apron(z, t, 2.6) for t in run(0, 1, 18)] for z in run(1641, 1960, 27)],
      m['dry'],
      parent,
      s < 0,
    )
    seam('PadSeal' + k, [apron(1960, t, 3) for t in run(0, 1, 17)], 1.9, m['gasket'], parent)
    seam(
      'PadJoint' + k, [apron(z, 0.613, 3) for z in run(1641, 1960, 25)], 1.95, m['black'], parent
    )


def belly(parent, m):
  # Low flat floor ends before the rear silencer. Keep the two small
  # fore-and-aft ribs separate from the long pair of vertical fences.
  for j, (a, b, w, mat) in enumerate(
    (
      (-2111, -1654, 699, 'weave'),
      (-1661, -788, 433, 'blanket'),
      (-794, 852, 788, 'blanket'),
      (837, 1078, 492, 'forged'),
      (1043, 1704, 532, 'dry'),
    )
  ):
    ys = []
    for z in run(a, b, 12):
      y = 116 + (16 * ((z - 1050) / 690) ** 2 if j == 4 else 0)
      width = w - (93 if j == 0 else 55) * ((z - a) / (b - a)) ** 6
      ys.append([(x, y + v, z) for x, v in boxpath(0, 0, width, 12, 18, 7, 3)])
    molded('Floor' + str(j), ys, m[mat], parent)
  block('TransmissionPlate', (0, 0.197, 1.755), (0.848, 0.043, 0.182), m['rim'], parent, 0.013)
  block('HeatShield', (0, 0.385, 1.814), (1.129, 0.277, 0.421), m['blanket'], parent, 0.032)
  for s, k in ((-1, 'L'), (1, 'R')):
    block(
      'FloorSide' + k, (s * 0.667, 0.206, 1.823), (0.278, 0.058, 0.322), m['dry'], parent, 0.019
    )
    for i in range(2):
      seam(
        'FloorRib' + k + str(i),
        [(s * (66 + 135 * i), 105 + 23 * t * t, 1059 + 623 * t) for t in run(0, 1, 16)],
        6,
        m['rim'],
        parent,
        7,
      )
    for j, x in enumerate((175, 397)):
      rows = []
      for t in run(0, 1, 16):
        z = 1216 + 958 * t
        x1 = x + 19 * t * t
        h = 134 + 52 * t**2
        y = 108 - 23 * sin(t * pi) ** 2 - 19 * t**8
        rows.append(
          [(s * (x1 + q), p, z) for q, p in boxpath(0, (y + h) / 2, 3.8, (h - y) / 2, 2, 5, 3)]
        )
      molded('Strake' + k + str(j), rows, m['weave'], parent)
  # Oxide colours localized to the hot centre of the silencer.
  profile = [(-368, 77), (-332, 89), (-297, 97), (297, 97), (332, 89), (368, 77)]

  def tube(x, r, a):
    return x, 222 + 0.717 * r * cos(a), 1930 + 1.18 * r * sin(a)

  molded(
    'Transverse',
    [[tube(x, r, a) for a in run(0, 2 * pi, 52)[:-1]] for x, r in profile],
    m['ti'],
    parent,
  )
  for i, x in enumerate((-292, -174, -127, 0, 127, 174, 292)):
    size = 22 if i not in (0, 6) else 9
    rows = [
      [tube(x + q, r, a) for a in run(0, 2 * pi, 47)[:-1]]
      for q, r in ((-size, 96), (-size * 0.68, 99), (size * 0.7, 99), (size, 96))
    ]
    molded('Anneal' + str(i), rows, m['tempered' if i % 2 else 'forged'], parent)
  molded(
    'Guard',
    [
      [
        (x, y, z)
        for y, z in boxpath(151 - 5 * (x / 443) ** 2, 2117 - 33 * (x / 443) ** 2, 13, 96, 6, 6, 3)
      ]
      for x in run(-444, 444, 25)
    ],
    m['dry'],
    parent,
  )
  seam(
    'Finish',
    [(x, 164, 2219 - 42 * (x / 438) ** 2) for x in run(-441, 441, 48)],
    7,
    m['dry'],
    parent,
  )


def exhaust(waist, m):
  parent = mount('Underbody', parent=waist)
  m['deposit'] = material('CarbonDeposit', 0x030303, 0.991)
  m['deposit'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
  m['tempered'] = material('Tempered', 0x645370, 0.385, 0.748)
  vents(parent, m)
  for s, k in ((-1, 'L'), (1, 'R')):
    bell(parent, m, s, k)
  belly(parent, m)
  panels(parent, m)
