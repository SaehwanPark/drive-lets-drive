"""Deep racing bolster and lateral head restraint against S2184 and B156/160/164."""

from math import pi, sin

from kit import block, lathe, mount

from .form import boxpath, curve, ease, molded, outer, run, seam, skin, xyz
from .grille import contour, radius


def zback(h):
  return 397 + 0.229 * (h - 420) - 14 * sin((h - 452) / 114)


def broad(y):
  return curve(
    (
      (260, 204),
      (476, 224),
      (639, 212),
      (738, 245),
      (798, 215),
      (920, 164),
      (978, 158),
      (1151, 119),
    ),
    y,
  )[0]


def front(y, x):
  return zback(y) - 26 * (x / broad(y)) ** 2


def pan(parent, m, k):
  rows = []
  for z in run(-162, 445, 28):
    h = 314 - 83 * ease(-102, 377, z)
    r = 208 + 17 * sin(pi * (z + 162) / 607) - 51 * ease(352, 445, z)
    rows.append([(x, h + y, z) for x, y in boxpath(0, 0, r, 22, 22, 12)])
  molded('BucketPan' + k, rows, m['weave'], parent)
  for s in (-1, 1):
    name = k + str(s)
    block(
      'Runner' + name, xyz((s * 143, 208, 139)), (0.039, 0.053, 0.563), m['fast'], parent, 0.006
    )
    block(
      'Adjuster' + name, xyz((s * 143, 247, 137)), (0.03, 0.031, 0.512), m['rim'], parent, 0.006
    )
    for j, z in enumerate((-121, 380)):
      post = xyz((s * 143, 212, z))
      lathe(
        'GuidePin' + name + str(j),
        [(s * x, r) for x, r in ((0.019, 0.002), (0.019, 0.013), (0.026, 0.013), (0.027, 0.004))],
        m['forged'],
        parent,
        0,
        post,
        steps=6,
      )
    rows = []
    for z in run(-161, 397, 38):
      x = 185 + 23 * sin(pi * (z + 161) / 558)
      h = 359 + 65 * ease(-158, 115, z) - 98 * ease(193, 398, z)
      r = 11 + 28 * ease(-163, -87, z)
      rows.append([(s * (x + u), y, z) for u, y in boxpath(0, h, r, 66, 22, 36, 6)])
    molded('Thigh' + name, rows, m['seat'], parent)
    seam('ThighSeam' + name, [row[7] for row in rows], 1.2, m['yarn'], parent, 6)
  for i, (a, b) in enumerate(((-149, -7), (-5, 321))):
    rows = []
    for z in run(a, b, 24):
      h = 368 - 79 * ease(-153, 282, z) - 6 * ((2 * z - b - a) / (b - a)) ** 6
      rows.append([(x, y, z) for x, y in boxpath(0, h, 164, 44, 32, 23, 6)])
    molded('Cushion' + k + str(i), rows, m['basket'], parent)
  seam(
    'CushionCord' + k,
    [(x, 399 - 5 * (x / 151) ** 2, -7) for x in run(-158, 158, 27)],
    2,
    m['liner'],
    parent,
  )


def lightening(parent, m, k):
  def point(x, y, z):
    return x, y, front(y, x) + z

  path = contour(21)
  # The two pairs of trapezoids actually pass through the carbon shell.
  for side in (-1, 1):
    for level in (0, 1):

      def row(u, v, side=side, level=level):
        y = 847 + 85 * level
        out = point(side * broad(y + 42.5 * v) * (1 + u) / 2, y + 42.5 * v, 0)
        a, b = radius(u, v, 0.24, 0.46)
        x = side * (91 + 57 * a - 5 * b)
        inner = point(x, y + 27 * b + 10 * a, 0)
        return [
          out,
          outer(out, inner, 0.58),
          inner,
          (inner[0], inner[1], inner[2] + 21),
          (out[0], out[1], out[2] + 21),
        ]

      rows = [row(*p) for p in path]
      tag = k + str(level) + str(side)
      skin('Transfer' + tag, rows + [rows[0]], m['weave'], parent, side < 0)
      seam('Sleeve' + tag, [r[2] for r in rows] + [rows[0][2]], 8.3, m['seal'], parent)
      seam('BeltExit' + tag, [r[3] for r in rows] + [rows[0][3]], 4, m['gasket'], parent)


def bucket(trim, m, s, k):
  parent = mount('Bucket' + k, (s * 0.342, 0, 0), trim)
  pan(parent, m, k)
  lightening(parent, m, k)
  lower = []
  for y in run(249, 808, 47):
    w = broad(y)
    lower.append([(x, y, front(y, x) + z) for x, z in boxpath(0, 14, w, 18, 24, 9)])
  molded('CarbonBack' + k, lower, m['weave'], parent)
  # Three separate pads with a compressed line between the lumbar and
  # shoulder portions. A slight forward curl supports the driver's ribs.
  for j, (a, b) in enumerate(((321, 482), (484, 611), (613, 807))):
    bodies = []
    for y in run(a, b, 16):
      h = 2 * (y - a) / (b - a) - 1
      rows = []
      for x, z in boxpath(0, -21.1, 172 - 26 * ease(606, 809, y), 36 - 10 * h**6, 32, 21):
        rows.append((x, y, front(y, x) + z))
      bodies.append(rows)
    molded('Lumbar' + k + str(j), bodies, m['basket'], parent)
  for side in (-1, 1):
    rows = []
    for y in run(315, 799, 38):
      f = ease(313, 485, y) * ease(798, 683, y)
      r = broad(y) - 31
      depth = 44 + 36 * f
      rows.append(
        [(side * x, y, front(y, x) + z) for x, z in boxpath(r, -depth * 0.78, 43, depth, 29, 27, 6)]
      )
    molded('Bolster' + k + str(side), rows, m['seat'], parent)
    seam('BolsterStitch' + k + str(side), [r[15] for r in rows], 1.34, m['yarn'], parent, 6)
  head = []
  for y in run(967, 1155, 32):
    q = ease(1094, 1157, y)
    w = broad(y) - 32 * q
    head.append([(x, y, front(y, x) + z) for x, z in boxpath(0, -34, w, 71 - 22 * q, 41, 28, 7)])
  molded('HeadPad' + k, head, m['seat'], parent)
  for sign in (-1, 1):
    seam(
      'BrowThread' + k + str(sign),
      [(sign * (broad(y) - 11), y, front(y, broad(y)) - 89) for y in run(973, 1096, 31)],
      1.31,
      m['yarn'],
      parent,
    )
  if s < 0:
    # Padded side wings only on the record driver's seat.
    for j in (-1, 1):
      ribs = []
      body = []
      for z in run(244, 539, 29):
        mid = 1033 - 38 * ease(273, 481, z)
        h = 24 + 55 * ease(244, 322, z) + 24 * ease(335, 485, z)
        width = 173 - 19 * ease(304, 535, z)
        ribs.append([(j * x, y, z) for x, y in boxpath(width, mid, 31, h, 18, 22)])
        body.append([(j * x, y, z) for x, y in boxpath(width + 28, mid, 9, h * 0.913, 7, 22)])
      molded('HeadWing' + str(j), ribs, m['scuff'], parent)
      molded('HeadBrace' + str(j), body, m['weave'], parent)
  else:
    # The right side retains its black road belt and tongue.
    path = [
      (307, 978, 515),
      (302, 871, 522),
      (294, 803, 503),
      (282, 622, 478),
      (264, 425, 357),
      (238, 222, 305),
    ]
    molded(
      'PassengerBelt',
      [[(x + a, y, z + b) for a, b in boxpath(0, 0, 2, 22, 1)] for x, y, z in path],
      m['seal'],
      parent,
    )
    block('PassengerGuide', (0.309, 0.97, 0.515), (0.065, 0.049, 0.106), m['trim'], parent, 0.011)
  block(
    'Buckle' + k,
    xyz((-s * 231, 358, 249)),
    (0.041, 0.137, 0.054),
    m['gasket'],
    parent,
    0.01,
    (-0.247, 0, 0),
  )
  block(
    'BuckleKey' + k,
    xyz((-s * 231, 426, 231)),
    (0.033, 0.011, 0.037),
    m['pull'],
    parent,
    0.003,
    (-0.247, 0, 0),
  )
