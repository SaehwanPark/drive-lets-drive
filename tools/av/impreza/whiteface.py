"""Separate printed scales, two short gauges, live pointers and game windows."""

from itertools import pairwise
from math import cos, hypot, pi, sin

from kit import block, lathe, mesh, mount, sheet

from .metal import press, roll, steps

# Hand-lettered strokes in a two by three grid. Keep the counters open.
PRINT = {
  '0': [
    (0, 2.4),
    (0.45, 3),
    (1.55, 3),
    (2, 2.4),
    (2, 0.55),
    (1.55, 0),
    (0.45, 0),
    (0, 0.55),
    (0, 2.4),
  ],
  '1': [(0.21, 2.24), (1.2, 3), (1.2, 0)],
  '2': [(0, 2.38), (0.32, 3), (1.69, 3), (2, 2.45), (1.78, 1.92), (0, 0.06), (2, 0.06)],
  '3': [
    (0, 2.97),
    (1.98, 2.97),
    (0.84, 1.72),
    (1.63, 1.72),
    (2, 1.17),
    (1.77, 0.34),
    (1.3, 0),
    (0.45, 0),
    (0, 0.44),
  ],
  '4': [(1.55, 0), (1.55, 3), (0, 0.9), (2.1, 0.9)],
  '5': [
    (2, 3),
    (0.19, 3),
    (0, 1.61),
    (1.44, 1.79),
    (2, 1.31),
    (1.85, 0.35),
    (1.36, 0),
    (0.33, 0),
    (0, 0.47),
  ],
  '6': [
    (1.93, 2.64),
    (1.55, 3),
    (0.56, 3),
    (0, 2.31),
    (0, 0.49),
    (0.46, 0),
    (1.55, 0),
    (2, 0.51),
    (1.9, 1.29),
    (1.5, 1.76),
    (0.58, 1.76),
    (0, 1.15),
  ],
  '7': [(0, 3), (1.99, 3), (0.44, 0)],
  '8': [
    (1, 1.56),
    (0.25, 1.97),
    (0.05, 2.5),
    (0.49, 3),
    (1.53, 3),
    (1.97, 2.52),
    (1.72, 1.94),
    (0.33, 1.22),
    (0, 0.47),
    (0.5, 0),
    (1.54, 0),
    (2, 0.55),
    (1.66, 1.2),
    (1, 1.56),
  ],
  '9': [
    (0, 0.31),
    (0.45, 0),
    (1.56, 0),
    (2, 0.48),
    (2, 2.42),
    (1.55, 3),
    (0.58, 3),
    (0, 2.46),
    (0, 1.75),
    (0.47, 1.27),
    (1.47, 1.27),
    (2, 1.82),
  ],
  'k': [(0, 3), (0, 0), (0, 0.81), (1.7, 2.19), (0.53, 1.16), (1.83, 0)],
  'm': [(0, 0), (0, 2), (1, 1.97), (1, 0), (1, 2), (2, 2), (2, 0)],
  '/': [(0, 0), (2, 3)],
  'h': [(0, 3), (0, 0), (0, 1.74), (1.51, 2), (1.87, 1.67), (1.87, 0)],
  'x': [(0, 2), (2, 0), (1, 1), (0, 0), (2, 2)],
  'r': [(0, 0), (0, 2), (0, 1.35), (1, 2), (1.82, 2)],
  'p': [(0, -1), (0, 2), (1.51, 2), (2, 1.46), (1.71, 0.18), (0, 0)],
}


def glyphs(node, tag, text, x, y, h, m):
  points, faces = [], []
  d = h / 3
  for j, c in enumerate(text):
    ox = x + d * (3.06 * (j - (len(text) - 1) * 0.5) - 1.14)
    path = [(ox + d * (a + 0.106 * b), y + d * (b - 1.5)) for a, b in PRINT[c]]
    for (u, v), (a, b) in pairwise(path):
      dx, dy = a - u, b - v
      k = d * 0.164 / hypot(dx, dy)
      n = len(points)
      points.extend(
        [
          (cx + k * (p * dx - q * dy), cy + k * (p * dy + q * dx), -0.0044)
          for cx, cy, p, q in [(u, v, -0.9, -1), (a, b, 0.9, -1), (a, b, 0.9, 1), (u, v, -0.9, 1)]
        ]
      )
      faces.append((n, n + 1, n + 2, n + 3))
  mesh('Legend' + tag, points, faces, m, node)


def dial(board, tach, m):
  tag = 'EngineSpeed' if tach else 'RoadSpeed'
  cx = -0.06 if tach else 0.06
  face = mount(tag + 'Scale', (cx, 0.031, 0), board)
  lathe(
    tag + 'Ring',
    [
      (-0.016, 0.049),
      (-0.016, 0.058),
      (-0.003, 0.057),
      (-0.001, 0.056),
      (-0.001, 0.053),
      (-0.005, 0.051),
    ],
    m['dot'],
    face,
    2,
    steps=78,
  )
  lathe(
    tag + 'Print',
    [(-0.009, 0.001), (-0.009, 0.055), (-0.0049, 0.055), (-0.0049, 0.001)],
    m['light'],
    face,
    2,
    steps=78,
  )
  start = pi * 1.246
  arc = pi * 1.492
  for i in range(46):
    a = start - arc * i / 45
    mat = m['scar' if tach and i >= 40 else 'pit']
    w = 0.0067 if i % 5 == 0 else 0.0038
    r = 0.051 - w * 0.5
    block(
      tag + 'Tick' + str(i),
      (r * cos(a), r * sin(a), -0.0044),
      (w, 0.00168 if i % 5 == 0 else 0.0008, 0.00062),
      mat,
      face,
      0,
      (0, 0, a),
    )
    if i % 5 == 0:
      label = str(i // 5 if tach else 4 * i)
      q = 0.036 if tach else 0.034
      glyphs(face, tag + label, label, q * cos(a), q * sin(a), 0.0078 if tach else 0.00574, mat)
  if tach:
    sheet(
      'Redline',
      [
        [(r * cos(a), r * sin(a), -0.0042) for r in [0.044, 0.047]]
        for a in steps(start - arc, start - arc * 8 / 9, 30)
      ],
      m['scar'],
      face,
    )
  glyphs(face, tag + 'Unit', 'x1000rpm' if tach else 'km/h', 0, 0.019, 0.0036, m['pit'])
  block(
    tag + 'Window',
    (0, -0.0386, -0.004),
    (0.048 if tach else 0.044, 0.02, 0.007),
    m['pit'],
    face,
    0.002,
  )
  pivot = mount(tag, parent=face)
  pivot['start'] = start
  pivot['sweep'] = arc * (8 / 9 if tach else 320 / 180)
  pivot['windowX'] = round(cx * 1000)
  pivot['windowY'] = -7.6
  if not tach:
    pivot['limitFraction'] = 180 / 320
  pivot.rotation_euler.y = -start
  press(
    tag + 'Pointer',
    [
      [(x, y, z) for y, z in roll(w, 0.0021, 0.00064)]
      for x, w in [(-0.012, 0.0043), (0.012, 0.003), (0.049, 0.00142)]
    ],
    m['orange'],
    pivot,
  )
  lathe(
    tag + 'Centre',
    [(-0.003, 0.001), (-0.003, 0.009), (0.003, 0.0085), (0.005, 0.006), (0.005, 0.001)],
    m['crush'],
    pivot,
    2,
    steps=32,
  )


def cluster(cabin, eye, m):
  board = mount('DialMount', (0, 0.928 - eye[1], -0.354 - eye[2]), cabin)
  board.rotation_euler.x = -0.19
  nest = mount('Nest', parent=board)
  rings = []
  for z, w, h, r in [
    (-0.219, 0.277, 0.108, 0.047),
    (-0.142, 0.338, 0.173, 0.067),
    (-0.038, 0.396, 0.224, 0.092),
    (0.021, 0.391, 0.218, 0.088),
    (0.034, 0.388, 0.211, 0.082),
    (0.033, 0.371, 0.193, 0.074),
    (0.023, 0.36, 0.183, 0.068),
    (-0.018, 0.345, 0.17, 0.062),
  ]:
    rings.append(
      [
        (-0.038 + u, 0.011 + v - 0.97 * (u - 0.016) ** 2 * max(0, v * 9), z - max(0, v) * 0.066)
        for u, v in roll(w, h, r, 12)
      ]
    )
  sheet('Binnacle skin', rings, m['vinyl'], nest, flip=False, wrap=True)
  press('Binnacle back', [rings[1], rings[-1]], m['pit'], nest)
  block('Mask', (-0.035, 0.003, -0.022), (0.327, 0.157, 0.021), m['felt'], nest, 0.01)
  block('Range display', (0, -0.001, -0.005), (0.019, 0.028, 0.009), m['pit'], nest, 0.004)
  block('Warnings', (-0.15, -0.018, -0.008), (0.066, 0.021, 0.009), m['pit'], nest, 0.004)
  for tag, x, a in [('Water', -0.168, 1.48), ('Fuel', -0.133, 0.953)]:
    lathe(
      tag + 'White',
      [(-0.017, 0.001), (-0.017, 0.016), (-0.005, 0.016), (-0.005, 0.001)],
      m['light'],
      nest,
      2,
      (x, 0.023, 0),
      32,
    )
    for j, v in enumerate(steps(0.426, 2.74, 6)):
      block(
        tag + str(j),
        (x + 0.013 * cos(v), 0.023 + 0.013 * sin(v), -0.004),
        (0.004, 0.001, 0.001),
        m['crush'],
        nest,
        0,
        (0, 0, v),
      )
    block(
      tag + 'Indicator',
      (x + 0.007 * cos(a), 0.023 + 0.007 * sin(a), -0.002),
      (0.018, 0.0018, 0.002),
      m['orange'],
      nest,
      0,
      (0, 0, a),
    )
  dial(board, True, m)
  dial(board, False, m)
