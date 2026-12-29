"""Wide rear cover, two aperture walls and the visibly narrower centre door."""

from math import acos, cos, exp, pi, sin, sqrt

from kit import mount

from .form import boxpath, curve, ease, molded, run, seam, skin, xyz

# z, maximum skin, shoulder, inner joint x/y, rise of the fender above the joint
SECTIONS = (
  (-1950, 868, 513, 438, 557, 24),
  (-1870, 883, 566, 458, 589, 41),
  (-1740, 899, 654, 486, 634, 52),
  (-1565, 918, 747, 524, 694, 51),
  (-1380, 929, 802, 563, 733, 42),
  (-1190, 931, 822, 600, 758, 37),
  (-984, 923, 824, 631, 786, 30),
  (-816, 897, 820, 659, 808, 23),
  (-732, 879, 815, 712, 818, 13),
  (-514, 851, 798, 744, 823, 5),
  (-140, 842, 783, 757, 821, 2),
  (141, 850, 789, 754, 827, 4),
  (459, 875, 815, 739, 844, 6),
  (682, 908, 852, 714, 861, 10),
  (865, 930, 887, 686, 888, 14),
  (1198, 940, 915, 659, 911, 18),
  (1404, 937, 904, 631, 908, 14),
  (1551, 931, 883, 609, 891, 11),
  (1732, 918, 850, 590, 859, 12),
  (1883, 890, 803, 569, 832, 15),
  (1960, 868, 775, 555, 818, 12),
)


def shape(z):
  return curve(SECTIONS, z)


def front(t):
  return -697 - 31 * sin(pi * t) ** 1.6 - 57 * t**8


def rear(t):
  return 250 + 298 * (1 - (1 - t) ** 3.65) + 19 * sin(pi * t) - 42 * t**10


def lower(z):
  if -1618 <= z <= -802:
    return 356 + 423 * sqrt(max(0, 1 - ((z + 1210) / 408) ** 2))
  if 847 <= z <= 1639:
    return 356 + 420 * sqrt(max(0, 1 - ((z - 1243) / 396) ** 2))
  return 164


def edge(s, z, y, bias=0):
  w, high, *_ = shape(z)
  side = ease(-963, -625, z) * (1 - ease(488, 1113, z))
  # The sill rolls out again and the door falls away into the side scoop.
  bottom = 7 + side * 19
  sink = (bottom + 4) * ease(576, 234, y) - bottom * 0.76 * ease(273, 164, y)
  nib = 47 * exp(-(((z - 594) / 199) ** 2) - ((y - 624) / 160) ** 2)
  handle = 29 * exp(-(((z - 383) / 101) ** 4) - ((y - 686) / 33) ** 2)
  roll = (33 + 18 * side) * exp((y - high) / 52)
  w -= sink + nib + handle + roll
  return s * (w + bias), y, z


def crown(s, z, t):
  _, hi, inside, joint, rise = shape(z)
  x = edge(1, z, hi)[0]
  relief = ease(-1357, -1313, z) * ease(-1061, -1106, z) * ease(0.02, 0.11, t) * ease(0.59, 0.47, t)
  return (
    s * (x - (x - inside) * t),
    hi + (joint - hi) * t * t * (3 - 2 * t) + rise * 4 * t * (1 - t) ** 2 * 1.6 - 23 * relief,
    z,
  )


def sill(parent, m, s, tag):
  rings = []
  for z in (-806, -788, -707, -560, -145, 280, 495, 648, 784, 846):
    w = shape(z)[0]
    rings.append(
      [
        (s * (w + x), y, z)
        for x, y in (
          (-97, 110),
          (-6, 106),
          (4, 117),
          (4, 130),
          (-4, 152),
          (-12, 181),
          (-20, 188),
          (-97, 188),
        )
      ]
    )
  molded('SillBlade' + tag, rings, m['dry'], parent, 3)
  seam(
    'SillLip' + tag,
    [(s * (shape(z)[0] + 2), 131, z) for z in run(-805, 845, 64)],
    3,
    m['weave'],
    parent,
  )
  seam(
    'Kick' + tag,
    [(s * (shape(z)[0] - 8), 166, z) for z in run(-805, 845, 64)],
    3.9,
    m['gasket'],
    parent,
  )


def tub(parent, m, s, tag, front):
  c, r, h = (-1210, 408, 423) if front else (1243, 396, 420)
  arc = [(c - r, 151), (c - r, 195), (c - r, 270)]
  arc.extend((c - r * cos(t), 356 + h * sin(t)) for t in run(0, pi, 72))
  arc.extend(((c + r, 253), (c + r, 197), (c + r, 156)))
  base = [edge(s, z, y) for z, y in arc]
  # The painted lip turns inwards before meeting the black liner.
  rows = [
    [
      (x + s * u, y - b * max(0, (y - 356) / h), z - (z - c) * b / r)
      for u, b in ((-2, -4), (1.2, -1.6), (1.1, 0.6), (-1, 2.5), (-6.3, 4.1), (-21, 3.4))
    ]
    for x, y, z in base
  ]
  skin('FoldedRim' + tag, rows, m['coat'], parent, s > 0)
  inside = 478 if front else 584

  def sink(y):
    return (145 if front else 9) * ease(519, 777, y)

  ring = [
    [
      (x - s * 11, y, z),
      (x - s * 58, y + 3, z),
      (s * 664, y, z),
      (s * (inside + 65), y + 1 - 0.64 * sink(y), z),
      (s * inside, y - sink(y), z),
    ]
    for x, y, z in base
  ]
  skin('Well' + tag, ring, m['blanket'], parent, s > 0)
  skin(
    'Liner' + tag,
    [[(s * inside, y - sink(y), z), (s * (inside - 9), y - sink(y), z)] for z, y in arc],
    m['throat'],
    parent,
    s > 0,
  )
  wall = [[(s * u, y - sink(y), z) for z, y in arc] for u in (inside - 7, inside)]
  molded('Dome' + tag, wall, m['blanket'], parent, smooth=False)
  if front:
    # Black arc aft of the three extractor vanes.
    line = []
    for a in run(1.44, 2.79, 51):
      z = c - r * cos(a) - 19 * cos(a)
      line.append(edge(s, z, 356 + (h + 16) * sin(a), 3))
    seam('ArchLine' + tag, line, 4, m['gloss'], parent)


def shoulder(parent, m, s, k, zs, bottom):
  rows = []
  for z in zs:
    hi = shape(z)[1]
    lo = bottom(z)
    rows.append(
      [edge(s, z, y) for y in run(lo, hi, 24)] + [crown(s, z, t) for t in run(0, 1, 32)[1:]]
    )
  if k.startswith(('Tip', 'Front')):
    rows = [
      [
        (
          x,
          y
          - 109
          * ease(
            0.879,
            0.713,
            sqrt(((abs(x) - 686 - 0.06 * (v + 1747)) / 136) ** 2 + ((v + 1747) / 179) ** 2),
          ),
          v,
        )
        for x, y, v in r
      ]
      for r in rows
    ]
  skin('Quarter' + k, rows, m['coat'], parent, s < 0)


def strip(parent, m, s, k):
  hinge = mount('DoorHinge' + k, xyz((s * 789, 548, -740)), parent)
  panel = mount('Panel' + k, xyz((-s * 789, -548, 740)), hinge)

  def face(t, u):
    z = front(t) + (rear(t) - front(t)) * u
    lo = 203
    hi = shape(z)[1]
    return edge(s, z, lo + t * (hi - lo))

  def fore(t, u):
    z = -802 + (front(t) + 802) * u
    return edge(s, z, 203 + t * (shape(z)[1] - 203))

  def aft(t, u):
    z = rear(t) + (598 - rear(t)) * u
    return edge(s, z, 203 + t * (shape(z)[1] - 203))

  rr = run(0, 1, 36)
  for j, (point, node, n) in enumerate(((fore, parent, 11), (face, panel, 86), (aft, parent, 16))):
    rows = [[point(t, u) for t in rr] for u in run(0, 1, n)]
    # The first and last few degrees of the rollover join the lower seal.
    for r in rows:
      r.extend(crown(s, r[-1][2], w) for w in run(0, 1, 18)[1:])
    skin('DoorSide' + k + str(j), rows, m['coat'], node, s < 0)
  # Small rolled heel below the door, above the dark side blade.
  skin(
    'Heel' + k,
    [[edge(s, z, y) for y in run(164, 203, 5)] for z in run(-802, 598, 96)],
    m['coat'],
    parent,
    s < 0,
  )
  contour = (
    [crown(s, front(1), w) for w in run(1, 0, 12)[:-1]]
    + [face(t, 0) for t in rr[::-1]]
    + [face(0, u) for u in run(0, 1, 42)[1:-1]]
    + [face(t, 1) for t in rr]
    + [crown(s, rear(1), w) for w in run(0, 1, 12)[1:]]
  )
  seam('Closure' + k, contour, 2.1, m['gasket'], panel)
  skin(
    'Return' + k,
    [
      [(x, y, z), (x - s * 48, y + (8 if y < 221 else 0), z), (x - s * 91, y + 3, z)]
      for x, y, z in contour
    ],
    m['gasket'],
    panel,
    s < 0,
  )
  handle = []
  for a in run(-1, 1, 14):
    z = 383 + 99 * a
    x = shape(z)[0] - 13 + 10 * (1 - a * a)
    handle.append(
      [
        (s * b, y, z)
        for b, y in boxpath(x, 693 + 7 * a, 9 + 6 * (1 - a**6), 5 + 10 * (1 - a**6), 5, 6, 4)
      ]
    )
  molded('FlushPull' + k, handle, m['coat'], panel)
  mount('PullPoint' + k, xyz((s * (shape(383)[0] - 1), 695, 383)), panel)
  skin(
    'PullInset' + k,
    [
      [
        edge(s, z, 686 + 24 * t * sqrt(1 - ((z - 383) / 100) ** 2) + (z - 383) * 0.065, 5.4)
        for t in run(-1, 1, 8)
      ]
      for z in run(284, 482, 19)
    ],
    m['gasket'],
    panel,
    s < 0,
  )
  seam(
    'Latch' + k,
    [(x + s * 0.4, y, z) for x, y, z in handle[10] + [handle[10][0]]],
    1,
    m['trim'],
    panel,
  )
  return panel


def side_intake(parent, m, s, k):
  # Four boundaries on the same loft. Omit the centre quads and reach in
  # toward the intercooler, preserving a genuinely open side channel.
  limits = [
    (598, 564, 564),
    (601, 540, 612),
    (623, 515, 713),
    (637, 513, 768),
    (660, 514, 791),
    (758, 541, 821),
    (821, 582, 837),
    (862, 634, 846),
    (897, 693, 845),
    (935, 765, 831),
    (943, 787, 819),
    (945, 803, 803),
  ]
  zs = sorted({*run(598, 945, 54), *(x[0] for x in limits), 847})
  # Keep the sloped upstream lip just above the lower tangent of the arch.
  floor = []
  lo = []
  hi = []
  top = []
  for z in zs:
    bottom = lower(z)
    a, b = curve(limits, z)
    a = max(a, bottom + 24)
    if a > b:
      raise ValueError(('scoop', z, a, b))
    floor.append([edge(s, z, y) for y in run(bottom, a, 16)])
    top.append(
      [edge(s, z, y) for y in run(b, shape(z)[1], 10)] + [crown(s, z, t) for t in run(0, 1, 18)[1:]]
    )
    lo.append((z, a))
    hi.append((z, b))
  # Add the vertical transition into the wheel opening at station 847.
  cut = zs.index(847)
  strip1 = floor[:cut] + [[edge(s, 847, y) for y in run(164, lo[cut][1], 16)]]
  skin('LowerCove' + k, strip1, m['coat'], parent, s < 0)
  skin('FenderCove' + k, floor[cut:], m['coat'], parent, s < 0)
  skin('UpperCove' + k, top, m['coat'], parent, s < 0)
  boundary = lo + hi[-2:0:-1]

  def rim(z, y, t, offset):
    u = 767 + (z - 767) * t
    v = 696 + (y - 696) * t
    x = min(940, edge(1, u, v)[0] + offset * (0.868 if offset > 0 else 1))
    return s * x, v, u

  skin(
    'TurboSnorkel' + k,
    [
      [
        rim(z, y, t, delta)
        for t, delta in (
          (1.015, -2),
          (1, 1),
          (0.949, 8),
          (0.87, 13),
          (0.813, 15),
          (0.777, 11),
          (0.733, 0),
          (0.69, -27),
          (0.611, -66),
          (0.56, -86),
        )
      ]
      for z, y in boundary + [boundary[0]]
    ],
    m['weave'],
    parent,
    s < 0,
  )
  faces = []
  for z, y in lo:
    a, b = curve(limits, z)
    if b - a > 0.001:
      faces.append([rim(z, t, 0.65, -80) for t in run(a, b, 7)])
  skin('TurboBlackout' + k, faces, m['throat'], parent, s < 0)
  for j in range(16):
    z = 637 + 18 * j
    a, b = curve(limits, z)
    seam(
      'ScoopFin' + k + str(j),
      [rim(z, y, 0.629, -76) for y in run(a, b, 10)],
      1.3,
      m['dry'],
      parent,
      5,
    )


def quarters(waist, m):
  for s, k in ((-1, 'L'), (1, 'R')):
    group = mount('Flank' + k, parent=waist)
    shoulder(group, m, s, 'Tip' + k, run(-1950, -1618, 32), lambda _: 164)
    shoulder(group, m, s, 'Front' + k, [-1210 - 408 * cos(a) for a in run(0, pi, 74)], lower)
    strip(group, m, s, k)
    side_intake(group, m, s, k)
    shoulder(
      group,
      m,
      s,
      'Rear' + k,
      [1243 - 396 * cos(a) for a in run(acos((1243 - 945) / 396), pi, 60)],
      lower,
    )
    shoulder(group, m, s, 'End' + k, run(1639, 1960, 23), lambda _: 164)
    outlet(group, m, s, k)
    sill(group, m, s, k)
    tub(group, m, s, 'F' + k, True)
    tub(group, m, s, 'R' + k, False)


def outlet(group, m, s, k):
  def base(z, t, dy=0):
    x, y, v = crown(s, z, t)
    return x, y + dy, v

  zs = run(-1353, -1065, 46)
  skin(
    'Extractor' + k,
    [[base(z, t, 4.65) for t in run(0.022, 0.585, 19)] for z in zs],
    m['throat'],
    group,
    s < 0,
  )
  for i in range(3):
    rings = []
    for t in run(0, 1, 26):
      u = 0.029 + 0.541 * t
      z = -1344 + i * 84 + 31 * t
      p = (1 - 0.4 * (2 * t - 1) ** 4) * (0.25 + 0.75 * sin(pi * t) ** 0.35)
      rings.append(
        [
          base(z + v, u, 3 + lift * p)
          for v, lift in (
            (-3, -1),
            (1, 4),
            (12, 13),
            (39, 22),
            (55, 26),
            (58, 24),
            (56, 21),
            (36, 14),
            (18, 4),
            (7, -1),
          )
        ]
      )
    molded('Louvre' + k + str(i), rings, m['weave'], group)
    seam('VaneEdge' + k + str(i), [r[4] for r in rings], 1.18, m['dry'], group)
  if s > 0:
    # Fuel door lies behind the outlet on the passenger wing.
    seal = []
    for t in run(0, 2 * pi, 74):
      z = -940 + 76 * cos(t)
      u = 0.188 + 0.232 * sin(t)
      seal.append(base(z, u, 1.2) if u >= 0 else edge(s, z, shape(z)[1] + 111 * u, 1))
    seam('Filler', seal, 1.68, m['gasket'], group)
  # The small clear side marker lies in the trailing seam of the nose.
  rows = []
  for t in run(0, 1, 20):
    z = -1710 + 143 * t
    y = 656 - 17 * t
    half = 3 + 12 * sin(pi * t * 0.75) ** 0.76
    rows.append([edge(s, z, y + u * half, 4) for u in run(-1, 1, 5)])
  skin('MarkerSide' + k, rows, m['reflector'], group, s < 0)
  seam(
    'SideRim' + k,
    [r[0] for r in rows] + [r[-1] for r in rows[::-1]] + [rows[0][0]],
    2.4,
    m['gloss'],
    group,
  )
  seam('MarkerLED' + k, [r[2] for r in rows[4:]], 2.7, m['head'], group)
