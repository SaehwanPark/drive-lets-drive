"""Warm 18-way sports seats and two separate folding rears (B156, B192, B243, B249)."""

from itertools import pairwise
from math import pi, sin

from kit import block, lathe, mesh, rail, sheet
from profiles import closed, mix, oval, samples, stations


def footwell(p, m):
  # Door seals and dark carpets rise into the bulkheads at either end.
  block('Carpet', (0, 0.224, -0.037), (1.363, 0.109, 1.742), m['liner'], p, 0.032)
  block(
    'Slope', (0, 0.507, -0.851), (1.375, 0.179, 0.653), m['gasket'], p, 0.062, angles=(1.433, 0, 0)
  )
  block('RearBoxing', (0, 0.421, 1.113), (1.191, 0.386, 0.307), m['seat'], p, 0.077)
  block(
    'Backboard',
    (0, 0.728, 1.105),
    (1.198, 0.358, 0.164),
    m['liner'],
    p,
    0.049,
    angles=(0.175, 0, 0),
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    block('Duff' + k, (s * 0.66, 0.263, -0.049), (0.089, 0.121, 1.484), m['seat'], p, 0.021)
    block('Inlaid' + k, (s * 0.699, 0.304, -0.128), (0.049, 0.011, 0.602), m['alloy'], p, 0.004)
    block('Mat' + k, (s * 0.367, 0.285, -0.413), (0.447, 0.022, 0.627), m['seat'], p, 0.009)
    rail(
      'Border' + k,
      [(s * (0.367 + 0.216 * u), 0.297, -0.413 + 0.302 * v) for u, v in oval(48, 0.24) + [(1, 0)]],
      0.003,
      m['liner'],
      p,
    )
    block('ToeBox' + k, (s * 0.686, 0.54, -0.794), (0.131, 0.564, 0.13), m['liner'], p, 0.036)
    closed(
      'BelowHoop' + k,
      [
        [(s * (x + 0.069 * a), 0.55 + b * h, z) for a, b in oval(20, 0.363)]
        for x, h, z in [
          (0.73, 0.299, 0.566),
          (0.72, 0.323, 0.658),
          (0.598, 0.336, 0.766),
          (0.539, 0.336, 0.858),
          (0.539, 0.326, 1.131),
        ]
      ],
      m['tan'],
      p,
    )
    closed(
      'HoopSeat' + k,
      [
        [(s * (0.641 + 0.099 * a), h + 0.067 * b, z) for a, b in oval(24, 0.544)]
        for h, z in [(0.801, 0.661), (0.807, 0.883), (0.821, 1.106)]
      ],
      m['tan'],
      p,
    )
    block('RearFoot' + k, (s * 0.552, 0.335, 0.748), (0.107, 0.292, 0.467), m['gasket'], p, 0.059)
    block(
      'RearSpeaker' + k,
      (s * 0.478, 0.532, 0.757),
      (0.026, 0.165, 0.259),
      m['seat'],
      p,
      0.012,
      angles=(0.059, 0, 0),
    )
    for i, x in enumerate([0.161, 0.516]):
      block(f'Slider{i}' + k, (s * x, 0.314, 0.04), (0.047, 0.058, 0.533), m['jacket'], p, 0.015)
    block('MotorBase' + k, (s * 0.349, 0.342, 0.016), (0.414, 0.079, 0.458), m['seat'], p, 0.032)
    block(
      'Buckle' + k,
      (s * 0.124, 0.441, 0.145),
      (0.038, 0.091, 0.072),
      m['seal'],
      p,
      0.013,
      angles=(0.195, 0, 0.173 * s),
    )
    block(
      'Tongue' + k,
      (s * 0.117, 0.487, 0.151),
      (0.028, 0.012, 0.045),
      m['brake'],
      p,
      0.004,
      angles=(0.195, 0, 0.173 * s),
    )
    block('ControlRail' + k, (s * 0.567, 0.38, 0.032), (0.056, 0.098, 0.349), m['seat'], p, 0.024)
    block('Adjuster' + k, (s * 0.595, 0.375, -0.051), (0.021, 0.025, 0.091), m['neutral'], p, 0.009)
    lathe(
      'Lumbar' + k,
      [(0, 0.023), (0.013, 0.023), (0.018, 0.019), (0.018, 0.003), (0, 0.003)],
      m['jacket'],
      p,
      center=(s * 0.59, 0.376, 0.076),
      steps=24,
    )


def textile(tag, p, m, at, across, up, flip):
  # Low relief dots on the perforated centre. Keep the edge and seams clear.
  dots = []
  faces = []
  for j, v in enumerate(samples(0.047, 0.953, up)):
    for u in samples(-0.925, 0.925, across):
      u += 0.4 / across * (j % 2)
      a = len(dots)
      for dx, dy in ((0.0067, 0), (0, 0.012), (-0.0067, 0), (0, -0.012)):
        x, y, z = at(u + dx, v + dy)
        dots.append(
          (
            x,
            y + 0.00051 if tag.startswith('Pan') else y,
            z if tag.startswith('Pan') else z - 0.00051,
          )
        )
      face = (a, a + 1, a + 2, a + 3)
      faces.append(face[::-1] if flip else face)
  mesh('Pores' + tag, dots, faces, m['roll'], p)


def cushion(p, m, s, k):
  x = s * 0.344
  levels = [
    (-0.239, 0.163, 0.476),
    (-0.142, 0.157, 0.467),
    (-0.029, 0.148, 0.448),
    (0.099, 0.139, 0.429),
    (0.205, 0.129, 0.433),
  ]
  for j, ((z, w, y), (z2, w2, y2)) in enumerate(pairwise(levels)):

    def face(u, v, z=z, w=w, y=y, z2=z2, w2=w2, y2=y2):
      thumb = sin(pi * v) ** 0.376
      return (
        x + mix(w, w2, v) * u,
        mix(y, y2, v) + 0.016 * thumb - 0.019 * (1 - u * u),
        mix(z, z2, v),
      )

    us = samples(-1, 1, 18)
    rows = [[face(u, v) for v in samples(0, 1, 18)] for u in us]
    sheet('Thigh' + str(j) + k, rows, m['tan'], p)
    sheet(
      'EdgeThigh' + str(j) + k,
      [[face(u, 0), (x + w * u, 0.357, z), (x + w2 * u, 0.357, z2), face(u, 1)] for u in us],
      m['roll'],
      p,
      flip=True,
    )
    textile('Pan' + str(j) + k, p, m, face, 32, 14, True)
    rail('CushionSeam' + str(j) + k, [face(u, 0.011) for u in us], 0.0014, m['welt'], p)
  for edge in (-1, 1):
    profile = stations(
      [
        (-0.234, 0.175, 0.429, 0.011, 0.032),
        (-0.211, 0.183, 0.446, 0.034, 0.059),
        (-0.139, 0.187, 0.448, 0.041, 0.07),
        (0.006, 0.186, 0.449, 0.051, 0.078),
        (0.133, 0.179, 0.456, 0.05, 0.064),
        (0.208, 0.16, 0.451, 0.03, 0.04),
      ]
    )
    rings = []
    stitch = []
    for z in samples(-0.234, 0.208, 33):
      a, h, b, d = profile(z)
      rings.append([(x + edge * (a + b * u), h + d * v, z) for u, v in oval(20, 0.758)])
      stitch.append((x + edge * a, h + d + 0.0005, z))
    closed('Rib' + str(edge) + k, rings, m['tan'], p)
    rail('LipRib' + str(edge) + k, stitch, 0.0012, m['welt'], p, steps=5)


def upright(p, m, s, k):
  x = s * 0.344
  curve = stations(
    [
      # y / z(front) / width / wrap / insert
      (0.386, 0.156, 0.169, 0.017, 0.13),
      (0.509, 0.148, 0.203, 0.075, 0.128),
      (0.628, 0.169, 0.227, 0.127, 0.136),
      (0.768, 0.203, 0.226, 0.13, 0.141),
      (0.868, 0.237, 0.209, 0.086, 0.144),
      (0.931, 0.259, 0.183, 0.048, 0.129),
      (0.998, 0.273, 0.144, 0.024, 0.122),
      (1.092, 0.284, 0.129, 0.009, 0.112),
      (1.151, 0.299, 0.113, 0.004, 0.092),
      (1.174, 0.32, 0.071, 0.002, 0.058),
    ]
  )
  ys = samples(0.386, 1.174, 48)
  backing = []
  for y in ys:
    z, w, _, _ = curve(y)
    r = 0.067 if y < 0.932 else max(0.029, 0.067 - 0.155 * (y - 0.932))
    backing.append([(x + 0.991 * w * u, y, z + 0.072 + r * v) for u, v in oval(28, 0.567)])
  closed('SeatShell' + k, backing, m['seat'], p)
  for j, (lo, hi) in enumerate([(0.391, 0.501), (0.501, 0.728), (0.728, 0.933), (0.933, 1.174)]):

    def seat(u, v, lo=lo, hi=hi):
      y = mix(lo, hi, v)
      z, _, _, r = curve(y)
      return x + u * r, y, z - 0.011 * u * u - 0.014 * sin(pi * v) ** 0.44

    cols = samples(-1, 1, 22)
    plate = [[seat(u, v) for u in cols] for v in samples(0, 1, 22)]
    sheet(f'Squab{j}' + k, plate, m['tan'], p, flip=True)
    for n, row in enumerate([plate[0], plate[-1]]):
      sheet(
        f'SeamEnd{n}x{j}' + k,
        [row, [(a, y, z + 0.073) for a, y, z in row]],
        m['roll'],
        p,
        flip=n == 0,
      )
    if j < 3:
      textile('Back' + str(j) + k, p, m, seat, 29, 26, True)
    rail('BackSeam' + str(j) + k, plate[0], 0.0013, m['welt'], p, steps=5)
  for edge in (-1, 1):
    rows = []
    seam = []
    for y in ys:
      z, w, r, h = curve(y)
      mid = (w + h) / 2
      a = (w - h) / 2 + 0.013
      b = 0.057 + r * 0.5
      pos = z + 0.04 - 0.5 * r
      rows.append([(x + edge * (mid + a * u), y, pos + b * v) for u, v in oval(22, 0.789)])
      seam.append((x + edge * mid, y, pos - b - 0.001))
    closed('HipPad' + str(edge) + k, rows, m['tan'], p)
    rail('HipWelt' + str(edge) + k, seam, 0.00133, m['welt'], p, steps=5)
    rail(
      'SeatTape' + str(edge) + k,
      [(x + edge * curve(y)[3], y, curve(y)[0] - 0.011) for y in ys],
      0.0021,
      m['roll'],
      p,
    )
  closed(
    'HeadTop' + k,
    [
      [(x + w * u, y, z + r * v) for u, v in oval(24, 0.631)]
      for y, w, z, r in [
        (1.134, 0.115, 0.352, 0.021),
        (1.165, 0.099, 0.352, 0.041),
        (1.178, 0.071, 0.354, 0.033),
        (1.181, 0.037, 0.354, 0.016),
      ]
    ],
    m['tan'],
    p,
  )
  # Belt presented at the forward edge of the bar, with buckle in the seat gap.
  block('BeltLoop' + k, (s * 0.655, 0.918, 0.692), (0.071, 0.062, 0.048), m['neutral'], p, 0.017)
  sheet(
    'HarnessOuter' + k,
    [
      [(s * x, y, z + w) for w in [-0.023, 0.023]]
      for x, y, z in [
        (0.651, 0.931, 0.666),
        (0.624, 0.779, 0.559),
        (0.618, 0.474, 0.457),
        (0.638, 0.302, 0.289),
      ]
    ],
    m['gasket'],
    p,
    flip=s > 0,
  )


def rear(p, m):
  closed(
    'RearTunnel',
    [
      [(0.136 * u, 0.451 + 0.119 * v, z) for u, v in oval(20, 0.464)]
      for z in [0.327, 0.578, 0.837, 0.986]
    ],
    m['tan'],
    p,
  )
  block('RearCup', (0, 0.568, 0.646), (0.081, 0.015, 0.219), m['gasket'], p, 0.007)
  for s, k in [(-1, 'L'), (1, 'R')]:
    x = 0.311 * s
    block('RearSeatBase' + k, (x, 0.388, 0.782), (0.394, 0.114, 0.436), m['tan'], p, 0.043)
    for j, z in enumerate([0.608, 0.727, 0.855]):
      closed(
        f'MiniSeat{j}' + k,
        [
          [(x + 0.174 * u, 0.452 + 0.021 * u * u + r * v, y) for u, v in oval(28, 0.516)]
          for y, r in [
            (z - 0.066, 0.026),
            (z - 0.047, 0.045),
            (z + 0.045, 0.041),
            (z + 0.063, 0.024),
          ]
        ],
        m['tan'],
        p,
      )
    block(
      'RearLowerPad' + k,
      (x, 0.514, 0.948),
      (0.40, 0.116, 0.122),
      m['tan'],
      p,
      0.039,
      angles=(0.145, 0, 0),
    )
    block(
      'RearRest' + k,
      (s * 0.276, 0.731, 1.005),
      (0.546, 0.312, 0.098),
      m['roll'],
      p,
      0.032,
      angles=(0.185, 0, 0),
    )
    for j, y in enumerate([0.635, 0.733, 0.833]):
      z = 0.939 + 0.189 * (y - 0.735)
      block(
        f'BackStrip{j}' + k,
        (x, y, z),
        (0.361, 0.104, 0.064),
        m['tan'],
        p,
        0.029,
        angles=(0.185, 0, 0),
      )
    for j, d in enumerate((-0.179, 0.206)):
      block(
        f'RearPad{j}' + k,
        (s * (0.277 + d), 0.731, 0.937),
        (0.116, 0.308, 0.101),
        m['tan'],
        p,
        0.047,
        angles=(0.187, 0, 0),
      )
    sheet(
      'RearBelt' + k,
      [
        [(s * (a + t), y, z) for t in (-0.022, 0.022)]
        for a, y, z in [
          (0.451, 0.456, 0.832),
          (0.436, 0.691, 0.846),
          (0.447, 0.889, 0.93),
          (0.462, 0.906, 1.072),
        ]
      ],
      m['gasket'],
      p,
      flip=s > 0,
    )
    block(
      'RearClip' + k,
      (s * 0.142, 0.518, 0.833),
      (0.048, 0.089, 0.051),
      m['gasket'],
      p,
      0.014,
      angles=(0.24, 0, -0.273 * s),
    )
    block(
      'RearRelease' + k,
      (s * 0.156, 0.562, 0.841),
      (0.034, 0.011, 0.036),
      m['brake'],
      p,
      0.005,
      angles=(0.24, 0, -0.273 * s),
    )
