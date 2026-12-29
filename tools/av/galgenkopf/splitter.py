"""Pressure lip, cooler screens and the curved dividers of the nose."""

from flugplatz.form import pair, path, print_on
from meuspath.form import curve, molded, outer, run, seam, skin
from meuspath.grille import screen

from .headlamp import surface
from .section import TIP, shoulders, steps


def zface(x):
  return -2332 + 0.000207 * x * x


def lip_y(x):
  return curve(
    [(0, 202), (338, 205), (436, 201), (491, 186), (587, 125), (659, 92), (782, 87), (885, 82)], x
  )[0]


def bead(s, x, h, d=0):
  return s * x, h, zface(x) + d


def central(front, m):
  def grille(u, v, d):
    x = (462 - 51 * v) * u
    return x, 267 + v * 67, zface(x) + 26 + d

  screen('Trapezoid', front, grille, m['rim'], m['darken'], 444, 67, 18, 1.7)

  def stamp(x, h):
    return -x, 267 + h, zface(x) + 21

  print_on('MeshMark', 'APEX', stamp, 68, m['frost'], front, 0.166, 0.165, 1.2)
  screen(
    'FloorSlot',
    front,
    lambda u, v, d: (593 * u, 126 + 55 * v, zface(593 * u) + 127 + d),
    m['tray'],
    m['darken'],
    566,
    55,
    19,
    1.45,
  )
  for i, x in enumerate(run(-492, 492, 6)):
    molded(
      'NoseRib' + str(i),
      [
        [(u, h, zface(x) + d) for u, d in [(x - 5, 174), (x - 4, 2), (x + 5, 2), (x + 6, 174)]]
        for h in [75, lip_y(abs(x)) - 9]
      ],
      m['tray'],
      front,
      2,
    )
  molded(
    'Splitter',
    [
      [
        (x, y, z)
        for y, z in [
          (61, -2265 + 0.000231 * x * x),
          (62, -2374 + 0.000237 * x * x),
          (65, -2378 + 0.000237 * x * x),
          (72, -2378 + 0.000237 * x * x),
          (76, -2374 + 0.000237 * x * x),
          (80, -2298 + 0.00022 * x * x),
          (81, -1840),
          (58, -1840),
        ]
      ]
      for x in run(-949, 949, 52)
    ],
    m['tray'],
    front,
  )


def arch(s, k, front, m):
  curve_xy = path(
    [(0, 333), (296, 332), (418, 337), (571, 375), (737, 385), (829, 377), (871, 348), (898, 308)],
    5,
  )
  # Roll from the upper surface down and slightly underneath. The
  # dividing line widens at the outer corners of each opening.
  chin = []
  for x, y in curve_xy:
    a = surface(s, TIP, min(0.999999, x / 898))
    b = bead(s, x, y)
    chin.append(
      [a, outer(a, b, 0.23), outer(a, (b[0], b[1], b[2] - 5), 0.57), b, bead(s, x, y - 4, 12)]
    )
  skin('NoseTurn' + k, chin, m['coat'], front, flip=s > 0)
  # The extension around the outer corner returns to the leading arch.
  wing = []
  for z in steps():
    if TIP <= z <= -1712:
      x, h, v = shoulders(s, z)[-1]
      t = (z - TIP) / 600
      w = abs(x)
      wing.append(
        [
          (x, h, v),
          (s * (w + 6 - 10 * t), h - 63, v + 6),
          (s * (w + 8 - 19 * t), 153, v + 8),
          (s * (w + 6 - 29 * t), 88, v + 5),
        ]
      )
  skin('BowCheek' + k, wing, m['carbon'], front, both=True)
  winglet = [bead(s, x, y, 2) for x, y in curve_xy[12:]]
  border = path(
    [
      (425, 324),
      (518, 348),
      (687, 363),
      (810, 361),
      (859, 335),
      (887, 270),
      (893, 175),
      (869, 120),
      (806, 107),
      (664, 126),
      (579, 154),
      (502, 223),
      (425, 313),
    ],
    4,
  )
  rings = []
  for depth, scale in [
    (-8, 1.122),
    (-15, 1.082),
    (-19, 1.048),
    (-15, 1.02),
    (3, 0.987),
    (67, 0.944),
    (143, 0.921),
  ]:
    rings.append(
      [bead(s, 665 + (x - 665) * scale, 231 + (y - 231) * scale, depth) for x, y in border]
    )
  skin('ScoopFrame' + k, rings, m['carbon'], front, wrap=True, both=True)
  skin(
    'CornerBridge' + k,
    [winglet, [outer(p, bead(s, 676, 211, 6), 0.177) for p in winglet]],
    m['tray'],
    front,
    both=True,
  )
  # Separate light guides in the carbon border remain visible from low angles.
  seam('RunningStrip' + k, rings[2][9:24], 5.36, m['head'], front, 10)
  seam(
    'StripBase' + k, [(x, y + 1, z + 5.5) for x, y, z in rings[2][9:24]], 6.74, m['silver'], front
  )

  def air(u, v, d, side=s):
    x = 665 + side * (178 + v * 20) * u
    return bead(side, x, 232 + 113 * v, 143 + d)

  screen('Outer' + k, front, air, m['mg'], m['darken'], 184, 109, 14, 1.33)
  for n, y in enumerate([208, 273]):
    vane = []
    for x in run(522 if n == 0 else 463, 875, 12):
      vane.append(
        [bead(s, x, y + h, d) for h, d in [(-3, 27), (3, 24), (8, 50), (2, 137), (-4, 141)]]
      )
    molded('DuctFoil' + k + str(n), vane, m['tray'], front)
    seam('LeadingLip' + k + str(n), [row[1] for row in vane], 2.14, m['mg'], front)
  for i, x in enumerate([546, 665, 773]):
    molded(
      'Stator' + k + str(i),
      [
        [bead(s, x + q + u, h, d) for q, d in [(-3, 25), (3, 25), (4, 136), (-3, 136)]]
        for h, u in [(276, 0), (341, 42)]
      ],
      m['tray'],
      front,
    )
  mould = []
  for x in run(0, 892, 34):
    h = lip_y(x)
    mould.append(
      [
        bead(s, x, h + y, d)
        for y, d in [(-21, 113), (-21, -6), (-17, -13), (-8, -14), (0, 3), (0, 128)]
      ]
    )
  molded('SplitterArch' + k, mould, m['carbon'], front)
  seam(
    'ColourEdge' + k,
    [bead(s, x, lip_y(x) - 4, -12) for x in run(0, 884, 32)],
    5.23,
    m['accent'],
    front,
  )
  molded(
    'ThroatWall' + k,
    [
      [bead(s, x + off, h, d) for off, d in [(-6, 2), (6, 0), (12, 141), (-9, 141)]]
      for x, h in [(421, 334), (466, 267), (532, 180), (661, 91)]
    ],
    m['carbon'],
    front,
  )
  # A second skin below the arch turns up towards the wheelhouse.
  skin(
    'ApronReturn' + k,
    [[bead(s, x, y, 6), bead(s, x, y, 159)] for x, y in border[25:]],
    m['tray'],
    front,
    both=True,
  )


def nose(front, m):
  central(front, m)
  for s, k in pair():
    arch(s, k, front, m)
