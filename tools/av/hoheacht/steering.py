"""360 mm wheel. Thumb scallops, four adjusters and offset magnetic paddles."""

from math import cos, pi, radians, sin, tau

from kit import material, mount
from lettering import printline
from meuspath.form import boxpath, ease, molded, run, seam, skin, xyz

from .cell import pad
from .chrono import arc, barrel
from .surface import sides


def grip(t, u):
  # Thumb rest and a fuller palm either side of the horizontal spokes.
  x, y = cos(t), sin(t)
  hollow = ease(0.28, 0.41, y) * ease(0.65, 0.452, y)
  palm = ease(0.72, 0.26, abs(y))
  r = 165 + 15 * cos(u) - (2.7 * palm + 10 * hollow) * (1 - cos(u))
  return r * x, r * y, (17.6 + 1.7 * palm) * sin(u) + 3.32 * hollow


def rim(p, m):
  start = pi / 2
  w = 0.031
  for i, (a, b, mat, n) in enumerate(
    ((start + w, start + tau - w, 'grip', 127), (start - w, start + w, 'thread', 5))
  ):
    skin(
      'RaceTex' + str(i),
      [[grip(t, u) for u in run(0, tau, 16)[:-1]] for t in run(a, b, n)],
      m[mat],
      p,
      flip=True,
      wrap=True,
    )
  for i, a in enumerate((-141, -39, 46, 134)):
    seam('RimJoint' + str(i), [grip(radians(a), t) for t in run(0, tau, 28)], 0.54, m['face'], p, 6)
  for i in range(2):
    for j, (a, b, n) in enumerate(((15, 165, 86), (185, 263, 46), (277, 355, 46))):
      points = []
      for k, t in enumerate(run(radians(a), radians(b), n)):
        x, y, z = grip(t, pi - 0.413 + (-1) ** (k + i) * 0.136)
        points.append((x * 0.9986, y * 0.9986, z + 0.11))
      seam('RimSeam' + str(i) + '_' + str(j), points, 0.547, m['thread'], p, 5)


def switches(s, k, p, m):
  # The switch packs taper towards the centre, inside a silver folded rim.
  molded(
    'WheelSpoke' + k,
    [
      [(s * x, v, d) for v, d in boxpath(y, z, h, b, 8, 10)]
      for x, y, z, h, b in (
        (35, 14, -10, 37, 20),
        (61, 18, -8, 33, 18),
        (108, 20, -5, 28, 16),
        (139, 19, -4, 28, 17),
        (160, 15, -6, 26, 14),
      )
    ],
    m['bell'],
    p,
  )
  for i, (mat, d, r) in enumerate((('deep', 13.72, 0), ('gun', 14.55, 4), ('piano', 16, 6))):
    molded(
      'SwitchPod' + k + str(i),
      [
        [
          (s * (x - 0.32 * (v - 16)), v, z)
          for x, v in boxpath(101, 18, 42 - r - j, 20 - r - j, 7, 5)
        ]
        for z, j in ((d - 9, 0), (d - 1.5, 0), (d - 0.39, 0.49), (d, 1.4))
      ],
      m[mat],
      p,
      smooth=False,
    )
  for i in range(2):
    pad('WheelKey' + k + str(i), s * 84, 10 + i * 14, 17, 17, 12, 4, 1.5, m['face'], p)
  pad('Scroller' + k, s * 107, 17, 18, 19, 11, 11, 4.3, m['gun'], p)
  for n in range(7):
    pad(
      'Diamond' + k + str(n),
      s * (100 + n * 2.3),
      17,
      23,
      1,
      8,
      1.6,
      0.46,
      m['bell'],
      p,
      (0, 0, -0.29),
    )
  for i in range(3):
    pad('Dot' + k + str(i), s * 122, 15 + i * 3, 16.25, 1.36, 1.31, 1.14, 0.31, m['cnc'], p)
  printline('Phone' + k, '+' if s < 0 else '-', s * 84, 23, 19.6, 4.33, m['porcelain'], p)
  arc('Speaker' + k, p, s * 84, 10, 19.42, 2.1, 2.87, -68, 68, m['porcelain'], 10)
  if s < 0:
    pad('DragKey', -128, 17, 18, 16, 14, 4, 1.79, m['deep'], p)
    printline('DRS', 'DRS', -128, 17, 20.21, 3.8, m['porcelain'], p)
  else:
    arc('Call', p, 129, 17, 16.5, 3.24, 4.43, -90, 230, m['porcelain'], 15)
  # A forked bottom spoke leaves the opening visible all the way to the rim.
  molded(
    'Fork' + k,
    [
      [(s * u, v, h) for u, h in boxpath(x, d, w, 10, 5)]
      for v, x, d, w in (
        (-42, 33, -15, 18),
        (-74, 29, -11, 15),
        (-121, 23, -6, 10),
        (-155, 20, -1, 8),
      )
    ],
    m['alloy'],
    p,
  )
  pad('Connector' + k, s * 52, -55, -12, 58, 12, 17, 4, m['bell'], p, (0, 0, s * 0.48))
  for i in range(2):
    x = s * (82 - 24 * i)
    y = -34 - i * 37
    name, mat = (('PASM', 'redline'), ('PTV+', 'lampBlue'), ('MODE', 'cnc'), ('ESC/TC', 'thread'))[
      (0 if s < 0 else 2) + i
    ]
    joint = k + str(i)
    seam('Yoke' + joint, [(s * 31, -30 - i * 28, -12), (x, y, -11)], 6.18, m['alloy'], p, 12)
    barrel(
      'Adjust' + joint,
      x,
      y,
      [(-18, 0.2), (-18, 11), (-12, 14), (4, 14), (7, 12), (7, 0.3)],
      m['gun'],
      p,
      32,
    )
    barrel(
      'AdjustTop' + joint, x, y, [(6, 0.18), (6, 8), (7, 8), (9, 6), (9, 0.18)], m['face'], p, 24
    )
    arc('AdjustScale' + joint, p, x, y, 7.17, 9.83, 10.77, -38, 218, m[mat], 32)
    for j, c in enumerate(name):
      # Follow the lower arc without reducing the space for the button.
      ang = (j - (len(name) - 1) * 0.5) * 0.224
      tile = mount(
        'AdjustType' + joint + '_' + str(j),
        xyz((x + 10.3 * sin(ang), y - 10.3 * cos(ang), 7.24)),
        p,
      )
      tile.rotation_euler.y = -ang
      printline('AdjustLegend' + joint + '_' + str(j), c, 0, 0, 0, 2.73, m['porcelain'], tile)


def paddle(s, k, p, m):
  # Place the pivot close to the wheel centre. The outside pad arcs towards
  # the forefinger as the magnetic switch closes.
  pivot = mount('Paddle' + k, xyz((s * 56, 11, -51)), p)
  molded(
    'MagLever' + k,
    [
      [(s * (x - 0.30 * v), v + y, h + d) for v, h in boxpath(0, 0, b, 4, 3.61)]
      for x, y, d, b in (
        (-7, 1, 4, 22),
        (16, 2, 2, 23),
        (36, 4, 2, 26),
        (50, 7, 3, 36),
        (54, 8, 3, 39),
      )
    ],
    m['alloy'],
    pivot,
  )
  molded(
    'FingerPlate' + k,
    [
      [(s * u, y, d + z) for u, z in boxpath(x, 0, r, 3.2, 4.18, 2)]
      for x, y, d, r in (
        (57, -51, 6, 8),
        (62, -48, 7, 13),
        (66, -33, 8, 14),
        (70, -9, 7, 14),
        (64, 17, 6, 14),
        (57, 37, 6, 13),
        (49, 54, 8, 14),
        (41, 63, 9, 14),
        (37, 65, 10, 11),
      )
    ],
    m['gun'],
    pivot,
  )
  printline('PaddleMark' + k, '-' if s < 0 else '+', s * 43, 55, 13.74, 8, m['lampYellow'], pivot)


def stalks(col, m):
  barrel(
    'ColumnBoot',
    0,
    -8,
    [(-192, 2), (-188, 68), (-121, 55), (-73, 54), (-68, 49), (-68, 3)],
    m['hide'],
    col,
    44,
  )
  for i, (s, y) in enumerate(((-1, 13), (-1, -52), (1, 12))):
    key = str(i)
    seam(
      'SwitchRod' + key,
      [(s * 42, y * 0.58, -98), (s * 76, y, -100), (s * 132, y, -92)],
      7.2,
      m['gun'],
      col,
      12,
    )
    pad('Stalk' + key, s * 145, y, -89, 78, 18, 28, 7, m['face'], col, (0, -s * 0.133, 0))
    pad('StalkEnd' + key, s * 171, y, -86, 5, 18, 29, 1.93, m['bell'], col, (0, -s * 0.133, 0))
    printline('StalkMarks' + key, '+ -', s * 142, y, -73, 4.32, m['dull'], col)


def steering(cabin, m):
  m.update(grip=material('RaceTex', 0x46464C, 0.914, 0.023))
  col = mount('Column', (0, -0.333, -0.481), cabin)
  col.rotation_euler.x = -0.357
  p = mount('Handwheel', parent=col)
  stalks(col, m)
  rim(p, m)
  for s, k in sides():
    switches(s, k, p, m)
    paddle(s, k, p, m)
  pad('SpokeTip', 0, -151, 1, 34, 29, 15, 6, m['bell'], p, (-0.285, 0, 0))
  barrel(
    'Boss',
    0,
    -4,
    [
      (-82, 0.3),
      (-82, 45),
      (-67, 47),
      (-41, 51),
      (-32, 62),
      (-12, 66),
      (11, 65),
      (23, 62),
      (29, 55),
      (28, 38),
      (29, 0.3),
    ],
    m['bell'],
    p,
    78,
  )
  barrel('HornRing', 0, -4, [(25, 36), (26, 54), (31, 52), (32, 46), (30, 42)], m['gun'], p, 72)
  barrel(
    'Horn', 0, -4, [(27, 0.3), (27, 44), (33, 43), (36, 39), (39, 16), (39, 0.3)], m['hide'], p, 72
  )
  # Original in-game GT3-R emblem.
  for i, (z, w, h, mat) in enumerate(((39, 14, 17, 'cnc'), (40, 12, 15, 'gun'))):
    molded(
      'Insert' + str(i),
      [
        [
          (x * w, y * h - 4, t)
          for x, y in (
            (-0.82, 1),
            (0.82, 1),
            (1, 0.48),
            (0.81, -0.53),
            (0, -1),
            (-0.81, -0.53),
            (-1, 0.48),
          )
        ]
        for t in (z - 3, z + 1)
      ],
      m[mat],
      p,
      0.38,
      False,
    )
  for i in range(3):
    pad(
      'SportSlash' + str(i),
      i * 6 - 6,
      -0.5,
      41.55,
      4,
      12,
      1,
      0.38,
      m['thread' if i != 2 else 'belt'],
      p,
      (0, 0, -0.384),
    )
  printline('HornText', 'GT3', 0, -11, 41.75, 4.46, m['porcelain'], p, 0.17)
