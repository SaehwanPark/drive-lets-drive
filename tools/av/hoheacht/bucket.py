"""Rigid two-piece racing shells. Independent foam pads leave the shoulder
belt slots open, and slide hardware remains attached to the floor."""

from math import pi, sin

from kit import mount
from meuspath.form import boxpath, curve, molded, run, seam, xyz

from .cell import pad
from .surface import sides


def back(y):
  # recline and width as measured in the silhouette plane
  return curve(
    [
      (238, 236, 211),
      (424, 239, 215),
      (568, 278, 205),
      (750, 321, 245),
      (805, 328, 251),
      (837, 337, 235),
      (877, 345, 165),
      (962, 364, 159),
      (1030, 388, 139),
      (1162, 419, 127),
    ],
    y,
  )


def bucket(s, k, parent, m):
  p = mount('Bucket' + k, xyz((348 * s, 0, 0)), parent)
  for d, j in sides():
    pad('Track' + k + j, d * 172, 214, 61, 43, 46, 491, 8, m['gun'], p)
    pad('Runner' + k + j, d * 172, 234, 61, 41, 12, 438, 5, m['cnc'], p)
    pad('Tilt' + k + j, d * 185, 269, 131, 21, 92, 266, 7, m['cf'], p, (-0.104, 0, 0))
  cradle = []
  for z in run(-205, 253, 27):
    w = 213 + 19 * sin(pi * (z + 205) / 458)
    y = 269 - 0.073 * z
    cradle.append(
      [
        (w * u, y + h, z)
        for u, h in (
          (-1.02, 57),
          (-1.015, 32),
          (-0.91, 17),
          (-0.74, -11),
          (0.74, -11),
          (0.91, 17),
          (1.015, 32),
          (1.02, 57),
          (0.911, 47),
          (0.736, 22),
          (-0.736, 22),
          (-0.911, 47),
        )
      ]
    )
  molded('Pan' + k, cradle, m['resin'], p)
  fronts = []
  for z in run(-191, 184, 20):
    y = 324 - 0.113 * z
    n = (z + 191) / 375
    a = 131 + 9 * sin(pi * n)
    fronts.append([(x, h, z) for x, h in boxpath(0, y, a, 28, 26, 17)])
  molded('Squab' + k, fronts, m['hound'], p)
  pad('KneePad' + k, 0, 335, -189, 402, 76, 96, 32, m['velvet'], p, (-0.198, 0, 0))
  for d, j in sides():
    rows = []
    for z in run(-207, 267, 32):
      h = curve(
        [(-207, 372), (-134, 439), (27, 458), (128, 457), (192, 393), (244, 424), (267, 468)], z
      )[0]
      y = 298 - 0.092 * z
      rows.append(
        [
          (d * x, v, z)
          for x, v in (
            (129, y),
            (136, y + 0.31 * (h - y)),
            (158, y + 0.821 * (h - y)),
            (169, h - 5),
            (183, h + 2),
            (207, h + 2),
            (215, h - 6),
            (229, h - 59),
            (222, y + 2),
            (197, y - 16),
          )
        ]
      )
    molded('Thigh' + k + j, rows, m['hide'], p)
    seam('ThighBind' + k + j, [r[4] for r in rows], 1.18, m['thread'], p)
    seam('ThighTrim' + k + j, [r[5] for r in rows], 2.3, m['velvet'], p)
  # A thin moulding wraps forward into the two bolsters. Stop before
  # the yoke to let the straps run through four real apertures.
  shell = []
  for y in run(282, 873, 35):
    z, w = back(y)
    f = 53 + 39 * sin((y - 282) * pi / 591)
    shell.append(
      [
        (w * u, y, z + d * f)
        for u, d in (
          (-1, -1.37),
          (-1.026, -1.1),
          (-0.98, -0.35),
          (-0.84, 0.145),
          (-0.61, 0.46),
          (0, 0.658),
          (0.61, 0.46),
          (0.84, 0.145),
          (0.98, -0.35),
          (1.026, -1.1),
          (1, -1.37),
          (0.944, -1.075),
          (0.83, -0.19),
          (0.546, 0.22),
          (0, 0.36),
          (-0.546, 0.22),
          (-0.83, -0.19),
          (-0.944, -1.075),
        )
      ]
    )
  molded('CFRP' + k, shell, m['resin'], p)
  for i, (a, b) in enumerate(((363, 529), (530, 659), (660, 789))):
    sections = []
    for y in run(a, b, 16):
      z, w = back(y)
      v = (y - a) / (b - a)
      radius = (126 + 10 * sin(pi * v) ** 0.5) * (0.935 if i == 2 else 1)
      d = 18 + 8 * sin(pi * v) ** 0.583
      sections.append([(x, y, q) for x, q in boxpath(0, z - 17, radius, d, 23, 14)])
    molded('InsertPad' + k + str(i), sections, m['hound'], p)
  for d, j in sides():
    cheek = []
    for y in run(351, 858, 32):
      z, w = back(y)
      r = curve([(351, 106), (601, 110), (715, 117), (781, 102), (824, 66), (858, 33)], y)[0]
      cheek.append(
        [
          (d * x, y, z - t)
          for x, t in (
            (116, -1),
            (123, 41),
            (146, 0.641 * r),
            (w - 52, r - 4),
            (w - 29, r + 7),
            (w - 14, r + 5),
            (w - 5, r - 3),
            (w, r - 13),
            (w, 0.43 * r),
            (w - 25, -10),
            (125, -23),
          )
        ]
      )
    molded('ShoulderBolster' + k + j, cheek, m['hide'], p)
    for n in (0, 1):
      seam('Bind' + k + j + str(n), [r[4 + n] for r in cheek], 0.982, m['thread'], p)
  pad('NeckPad' + k, 0, 817, 288, 303, 91, 67, 32, m['hide'], p, (-0.219, 0, 0))
  pad('CentreYoke' + k, 0, 924, 345, 53, 164, 68, 21, m['resin'], p, (0.145, 0, 0))
  for d, j in sides():
    for n, (h, r) in enumerate(((894, 27), (954, 25))):
      collar = [(d * (101 + w), y, back(y)[0] - 22) for w, y in boxpath(0, h, 67, r, 21, 14, 6)]
      seam('HarnessEye' + k + j + str(n), collar + [collar[0]], 8.74, m['trim'], p, 11)
    seam(
      'OutsideYoke' + k + j,
      [
        (d * x, y, z)
        for x, y, z in (
          (187, 823, 290),
          (178, 882, 327),
          (170, 925, 338),
          (155, 967, 354),
          (106, 993, 368),
        )
      ],
      17.8,
      m['resin'],
      p,
      14,
    )
  rear = []
  for y in run(979, 1172, 22):
    z, w = back(y)
    w -= 37 * ((y - 979) / 193) ** 6
    rear.append(
      [
        (u * w, y, z + h)
        for u, h in (
          (-1, -41),
          (-1.028, -23),
          (-0.958, 3),
          (-0.68, 22),
          (0.68, 22),
          (0.958, 3),
          (1.028, -23),
          (1, -41),
        )
      ]
    )
  molded('HeadShell' + k, rear, m['resin'], p)
  sections = []
  for y in run(978, 1166, 22):
    z, w = back(y)
    w -= 46 * ((y - 978) / 188) ** 5
    sections.append([(x, y, q) for x, q in boxpath(0, z - 39, w, 30, 22, 26)])
  molded('Restraint' + k, sections, m['hide'], p)
  for d, j in sides():
    seam(
      'HeadCord' + k + j,
      [(d * (abs(row[0][0]) - 7), row[0][1], row[0][2] - 24) for row in sections],
      1.2,
      m['thread'],
      p,
    )
  # Red buckle and retained three-point belt on the unoccupied side.
  pad('CatchSeat' + k, -s * 222, 431, 132, 28, 37, 62, 9, m['rubber'], p, (-0.46, 0, 0))
  pad('CatchTab' + k, -s * 222, 446, 124, 18, 13, 49, 4, m['belt'], p, (-0.468, 0, 0))
  if s > 0:
    tape = []
    for y, x, z in (
      (269, 256, 192),
      (465, 257, 127),
      (623, 254, 119),
      (784, 251, 159),
      (883, 274, 269),
      (957, 309, 431),
      (1018, 348, 493),
    ):
      tape.append([(x + u, y, z + q) for u, q in boxpath(0, 0, 4, 24, 2)])
    molded('BeltParked', tape, m['thread'], p)
    pad('SeatAdjuster', 278, 913, 340, 22, 33, 71, 7, m['black'], p, (-0.372, 0, 0))


def cage(parent, m):
  p = mount('Cage', parent=parent)
  path = [
    (s * x, y, z)
    for s in (-1,)
    for x, y, z in (
      (542, 315, 532),
      (555, 855, 569),
      (501, 1096, 614),
      (467, 1133, 619),
      (394, 1152, 627),
      (253, 1163, 636),
    )
  ]
  seam('HalfCage', path + [(-x, y, z) for x, y, z in reversed(path)], 22.5, m['gun'], p, 16)
  seam('HarnessBar', [(-537, 833, 564), (537, 833, 564)], 19, m['cf'], p)
  for s, j in sides():
    seam(
      'BraceBack' + j,
      [(s * 483, 1121, 617), (s * 466, 1014, 734), (s * 435, 791, 930)],
      17.5,
      m['cf'],
      p,
      14,
    )
    seam(
      'RollBar' + j,
      [(s * 489, 844, 563), (s * 207, 702, 552), (-s * 411, 391, 538)],
      14.3,
      m['gun'],
      p,
      14,
    )
