"""B153–155. Two low bins, raised driveline cover, quilted bulkhead, no rear seats."""

from math import sin

from kit import block, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations
from stencil import Ink

from .press import edge
from .roof import side, soffit


def well(p, m):
  floor = stations(
    [
      (-0.859, 0.739, 0.521),
      (-0.851, 0.603, 0.552),
      (-0.819, 0.341, 0.578),
      (-0.733, 0.246, 0.622),
      (-0.683, 0.232, 0.65),
      (-0.585, 0.231, 0.678),
      (0.392, 0.231, 0.677),
      (0.481, 0.243, 0.669),
      (0.563, 0.316, 0.637),
      (0.607, 0.341, 0.616),
      (0.665, 0.348, 0.56),
      (0.755, 0.349, 0.502),
      (0.789, 0.376, 0.488),
      (0.806, 0.461, 0.486),
      (0.841, 0.538, 0.48),
      (0.881, 0.549, 0.478),
      (0.998, 0.562, 0.468),
      (1.128, 0.701, 0.469),
      (1.188, 0.765, 0.475),
      (1.227, 0.787, 0.52),
      (1.319, 0.794, 0.566),
      (1.436, 0.792, 0.557),
      (1.461, 0.795, 0.446),
    ]
  )

  def pan(u, z):
    y, w = floor(z)
    x = u * w
    h = (
      (0.096 + 0.055 * smooth((z - 0.439) / 0.293))
      * (1 - smooth((z - 0.798) / 0.074))
      * (1 - smooth((abs(x) - 0.082) / 0.065))
      * smooth((z + 0.855) / 0.153)
    )
    y += h + 0.011 * u**12
    corrugation = sin(73 * z + 6 * x) * sin(21 * x - 3 * z) + 0.44 * sin(81 * x - 3 * z)
    y += 0.0026 * corrugation * smooth((z - 0.469) / 0.217)
    return x, y, z

  zs = (
    samples(-0.859, -0.683, 18)[:-1]
    + samples(-0.683, 0.392, 14)[:-1]
    + samples(0.392, 0.746, 21)[:-1]
    + samples(0.746, 0.874, 19)[:-1]
    + samples(0.874, 1.461, 39)
  )
  sheet('Carpet', [[pan(u, z) for u in samples(-1, 1, 44)] for z in zs], m['pile'], p, flip=True)
  for k, s in [('L', -1), ('R', 1)]:
    # Door threshold, side walls over the wheel drums and top of the rear ledge.
    slab = []
    for z in zs:
      x, y, _ = pan(s, z)
      w, h = edge(z)
      d = smooth((-z - 0.646) / 0.066) + smooth((z - 0.355) / 0.234)
      top = mix(0.284, min(0.842, h - 0.016), d)
      r = 0.701 - 0.23 * smooth((z - 0.682) / 0.34) - 0.124 * smooth((-z - 0.683) / 0.154)
      t = s * (0.697 - 0.149 * smooth((z - 1.042) / 0.327))
      belly = (s * r, max(y + 0.005, mix(0.275, top - 0.064, d)), z)
      slab.append(
        [
          (x, y, z),
          (x + s * 0.014, max(y + 0.012, belly[1] - 0.137), z),
          belly,
          (mix(belly[0], t, 0.106), mix(belly[1], top, 0.76), z),
          (t, top, z),
          (s * w, top + 0.006, z),
        ]
      )
    sheet('SideTrim' + k, slab, m['liner'], p, flip=s > 0)
    rail('MatEdge' + k, [row[0] for row in slab], 0.003, m['rubber'], p)
    rail('SideBinding' + k, [row[-2] for row in slab], 0.004, m['gasket'], p)
    for j, limit in enumerate([0.142, 0.983]):
      rail(
        'Bin' + k + str(j),
        [pan(limit * s, z) for z in samples(0.593, 1.218, 57)],
        0.00234,
        m['stitch' if j else 'thread'],
        p,
      )
    rail(
      'CrownBinding' + k,
      [pan(s * (0.086 / floor(z)[1]), z) for z in samples(0.373, 0.843, 32)],
      0.0035,
      m['thread'],
      p,
    )
    mat = [(s * (0.363 + 0.22 * u), 0.235, -0.341 + 0.339 * v) for u, v in oval(58, 0.188)]
    closed('HeelMat' + k, [mat, [(x, y + 0.005, z) for x, y, z in mat]], m['liner'], p)
    rail('MatLine' + k, [(x, y + 0.005, z) for x, y, z in mat + [mat[0]]], 0.00248, m['thread'], p)
  for i, z in enumerate([0.714, 0.869, 1.194]):
    rail('Piping' + str(i), [pan(u, z) for u in samples(-1, 1, 52)], 0.0021, m['stitch'], p)
  ink = Ink(0)
  ink.text('HERITAGE 3.6', 0, 0, 0.026, slope=0.206, weight=0.154)

  def stitch(x, y, _):
    z = 1.06 + y * 0.551
    return -x, pan(-x / floor(z)[1], z)[1] + 0.0043, z

  ink.p = [stitch(*point) for point in ink.p]
  ink.apply('Silk', m['web'], p)


def visor(trim, m, s, k, height):
  level = soffit(height)

  def point(x, y, z):
    a, b, c = level(s * x / 0.59, z)
    return a, b - y, c

  # The shortened inner edge leaves a clear notch for the mirror.
  outline = [
    (0.034, -0.082),
    (0.044, -0.092),
    (0.497, -0.092),
    (0.517, -0.081),
    (0.521, -0.058),
    (0.521, 0.029),
    (0.509, 0.045),
    (0.186, 0.047),
    (0.165, 0.038),
    (0.158, 0.009),
    (0.136, -0.005),
    (0.05, -0.006),
    (0.034, -0.013),
  ]
  closed(
    'Visor' + k,
    [
      [point(mix(0.273, x, r), h, mix(-0.022, z, r) * 0.716 - 0.033) for x, z in outline]
      for r, h in [
        (0.884, 0.008),
        (0.964, 0.009),
        (1, 0.013),
        (0.994, 0.016),
        (0.94, 0.018),
        (0.796, 0.019),
      ]
    ],
    m['skin'],
    trim,
  )
  rail(
    'VisorPin' + k,
    [
      point(x, 0.021, z)
      for x, z in [(0.053, -0.089), (0.058, -0.1), (0.086, -0.1), (0.095, -0.083)]
    ],
    0.004,
    m['lug'],
    trim,
  )
  for j, z in enumerate([0.114, 0.314, 0.531]):
    rail(
      'HeadclothSeam' + k + str(j),
      [point(x, 0.004, z) for x in samples(0, 0.566, 16)],
      0.00145,
      m['pile'],
      trim,
    )


def webbing(name, p, m, points):
  closed(
    name,
    [
      [(x + dx * u + 0.00084 * v, y + dy * u, z + dz * u + 0.00091 * v) for u, v in oval(12, 0.393)]
      for x, y, z, dx, dy, dz in points
    ],
    m['web'],
    p,
  )


def belt(trim, m, s, k):
  x, y, z = side(s, 1.082, 0.665, -0.081)
  block(
    'PivotBase' + k, (x, y, z), (0.042, 0.063, 0.059), m['skin'], trim, 0.018, angles=(0.245, 0, 0)
  )
  rail(
    'DLoop' + k,
    [
      (x - s * d, y + v, z + w)
      for d, v, w in [
        (0, 0.012, 0),
        (0.024, -0.012, -0.031),
        (0.037, -0.019, -0.028),
        (0.036, -0.017, 0.032),
        (0.025, -0.008, 0.042),
        (0.003, 0.009, 0),
      ]
    ],
    0.006,
    m['trim'],
    trim,
  )
  webbing(
    'Retractor' + k,
    trim,
    m,
    [
      (x - s * 0.029, y - 0.011, z, 0, 0.002, 0.023),
      (s * 0.608, 0.981, 0.638, 0, 0.002, 0.023),
      (s * 0.644, 0.855, 0.599, 0, 0.005, 0.023),
      (s * 0.649, 0.776, 0.563, 0, 0.005, 0.023),
    ],
  )
  if k != 'R':
    return
  webbing(
    'PassengerBelt',
    trim,
    m,
    [
      (x - 0.032, y - 0.018, z, -0.021, 0.002, 0.006),
      (0.567, 1.033, 0.435, -0.022, 0.006, 0.003),
      (0.579, 0.989, 0.17, -0.022, 0.006, -0.002),
      (0.545, 0.923, 0.078, -0.022, 0.001, -0.006),
      (0.534, 0.807, 0.052, -0.022, -0.006, -0.003),
      (0.555, 0.731, 0.028, -0.018, -0.007, -0.012),
      (0.574, 0.694, 0.04, -0.009, 0.002, -0.02),
      (0.6, 0.644, 0.103, -0.011, -0.002, -0.018),
      (0.642, 0.246, 0.314, -0.009, -0.004, -0.021),
    ],
  )
  block(
    'BuckleSlide',
    (0.534, 0.807, 0.052),
    (0.061, 0.018, 0.016),
    m['rubber'],
    trim,
    0.005,
    angles=(0.134, -0.09, 0.228),
  )
  rail(
    'Tongue',
    [
      (0.534 + d, 0.802 + v, 0.052 + w)
      for d, v, w in [
        (-0.016, 0, 0),
        (-0.019, -0.024, -0.023),
        (-0.016, -0.029, -0.026),
        (0.006, -0.026, -0.026),
        (0.01, -0.021, -0.021),
        (0.013, 0.005, 0),
      ]
    ],
    0.0036,
    m['reflector'],
    trim,
    steps=8,
  )
