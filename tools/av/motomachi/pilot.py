"""The left-seat pilot is posed against the actual tilt, gate and three pedals."""

from math import cos, pi, sin, sqrt

from kit import lathe, local, material, mount, rail, sheet
from mathutils import Vector
from profiles import closed, mix, oval, samples, stations


def helmet(hip, x, m):
  head = mount('Helmet', (x, 1.1, 0.348), hip)
  bands = stations(
    [
      (-0.133, 0.043, 0.069, -0.028),
      (-0.118, 0.086, 0.109, -0.024),
      (-0.087, 0.103, 0.123, -0.017),
      (-0.031, 0.112, 0.13, -0.004),
      (0.043, 0.109, 0.128, 0),
      (0.085, 0.093, 0.113, 0.004),
      (0.122, 0.064, 0.079, 0.007),
      (0.133, 0.039, 0.052, 0.008),
      (0.138, 0.009, 0.014, 0.008),
    ]
  )

  def at(a, h, d=0):
    w, l, z = bands(h)
    return (w + d) * sin(a), h, z - (l + d) * cos(a)

  closed(
    'ShellCap',
    [[at(a, y) for a in samples(-pi, pi, 56)[:-1]] for y in samples(-0.133, 0.138, 32)],
    m['cap'],
    head,
  )
  az = samples(-1.543, 1.543, 48)

  def glass(a, t):
    return at(a, mix(-0.051 + 0.024 * abs(a) ** 1.81, 0.06 + 0.005 * a * a, t), 0.004)

  sheet(
    'VisorPanel', [[glass(a, t) for a in az] for t in samples(0, 1, 16)], m['lens'], head, flip=True
  )
  for j in [0, 1]:
    rail('GoggleRubber' + str(j), [glass(a, j) for a in az], 0.003, m['gasket'], head)
    rail(
      'CrownStripe' + str(j),
      [at(a, 0.089 + j * 0.009, 0.0007) for a in samples(-pi, pi, 51)],
      0.0036,
      m['weft'],
      head,
    )
  for a in [-1, 1]:
    lathe(
      'BoltEye' + str(a + 1),
      [
        (a * d, r)
        for d, r in [(0.107, 0.02), (0.115, 0.021), (0.117, 0.017), (0.117, 0.002), (0.107, 0.002)]
      ],
      m['dark'],
      head,
      center=(0, 0.024, -0.018),
      steps=24,
    )
  for j in range(5):
    rail(
      'Breather' + str(j),
      [at(0.077 * (j - 2), y, 0.0014) for y in samples(-0.108, -0.084, 5)],
      0.0026,
      m['gasket'],
      head,
      steps=7,
    )


def driver(hip, x, m):
  closed(
    'Suit',
    [
      [(x + u * w, y, z + v * d + 0.033 * u * u) for u, v in oval(42, 0.879)]
      for y, w, z, d in [
        (0.407, 0.166, 0.335, 0.119),
        (0.478, 0.178, 0.313, 0.146),
        (0.562, 0.14, 0.317, 0.117),
        (0.625, 0.133, 0.31, 0.119),
        (0.764, 0.159, 0.32, 0.128),
        (0.889, 0.202, 0.327, 0.13),
        (0.954, 0.175, 0.336, 0.1),
        (0.985, 0.102, 0.336, 0.083),
        (1.039, 0.072, 0.332, 0.071),
      ]
    ],
    m['suit'],
    hip,
  )
  # The belt follows the outer side of the chest and returns below
  # the right elbow to the inboard buckle.
  points = [
    (x - 0.38, 1.067, 0.689),
    (x - 0.193, 0.953, 0.303),
    (x - 0.146, 0.943, 0.245),
    (x - 0.092, 0.89, 0.206),
    (x - 0.068, 0.853, 0.192),
    (x + 0.012, 0.739, 0.183),
    (x + 0.093, 0.64, 0.212),
    (x + 0.115, 0.609, 0.243),
    (x + 0.194, 0.49, 0.293),
  ]
  sheet(
    'Harness',
    [[(a + 0.012 * t, b + 0.014 * t, c - 0.009) for a, b, c in points] for t in [1, 0, -1]],
    m['seal'],
    hip,
  )
  rail(
    'SeamSuit',
    [(x, 0.526, 0.177), (x, 0.619, 0.19), (x, 0.746, 0.187), (x, 0.882, 0.19), (x, 0.965, 0.251)],
    0.004,
    m['weft'],
    hip,
  )
  for key, s in [('L', -1), ('R', 1)]:
    closed(
      'Trouser' + key,
      [
        [(x + s * a + w * u, h + r * v, z) for u, v in oval(28, 0.743)]
        for z, a, h, w, r in [
          (-0.532, 0.129, 0.397, 0.042, 0.056),
          (-0.436, 0.109, 0.436, 0.056, 0.064),
          (-0.321, 0.125, 0.456, 0.062, 0.061),
          (-0.175, 0.13, 0.526, 0.067, 0.063),
          (-0.069, 0.122, 0.547, 0.07, 0.068),
          (0.044, 0.104, 0.523, 0.084, 0.079),
          (0.262, 0.092, 0.484, 0.089, 0.087),
          (0.413, 0.095, 0.482, 0.078, 0.059),
        ]
      ],
      m['suit'],
      hip,
    )
    foot = x + (0.096 if s > 0 else -0.173)
    closed(
      'DrivingShoe' + key,
      [
        [(foot + u * w, h + d * v, z) for u, v in oval(28, 0.712)]
        for z, h, w, d in [
          (-0.606, 0.427, 0.046, 0.033),
          (-0.57, 0.402, 0.053, 0.046),
          (-0.501, 0.375, 0.049, 0.055),
          (-0.441, 0.348, 0.041, 0.036),
        ]
      ],
      m['rubber'],
      hip,
    )
  helmet(hip, x, m)


def sleeve(key, s, upper, pilot, a, b, span, m):
  link = mount(('Upper' if upper else 'Lower') + key, a, pilot)
  link['span'] = span
  start = Vector(local((0, 0, 1)))
  link.rotation_mode = 'QUATERNION'
  link.rotation_quaternion = start.rotation_difference(Vector(local(b - a)))
  widths = (
    [
      (-0.04, 0.028),
      (-0.027, 0.058),
      (0.018, 0.069),
      (0.054, 0.062),
      (0.061, 0.067),
      (0.115, 0.057),
      (0.167, 0.056),
      (0.208, 0.054),
      (0.228, 0.061),
      (0.25, 0.055),
      (0.301, 0.052),
      (0.341, 0.042),
      (0.355, 0.022),
    ]
    if upper
    else [
      (-0.046, 0.027),
      (-0.015, 0.052),
      (0.031, 0.057),
      (0.078, 0.059),
      (0.103, 0.054),
      (0.134, 0.051),
      (0.137, 0.054),
      (0.171, 0.044),
      (0.199, 0.043),
      (0.207, 0.047),
      (0.244, 0.04),
      (0.29, 0.038),
      (0.316, 0.031),
    ]
  )
  closed(
    'Jersey' + link.name,
    [[(u * w * 0.93, v * w, z) for u, v in oval(30, 0.858)] for z, w in widths],
    m['suit'],
    link,
  )
  if upper:
    rail(
      'ShoulderPiping' + key,
      [(s * w * 0.937, -0.008, z) for z, w in widths],
      0.004,
      m['weft'],
      link,
      steps=6,
    )
  else:
    closed(
      'Gauntlet' + key,
      [
        [(u * w, v * w * 0.923, z) for u, v in oval(30, 0.878)]
        for z, w in [
          (0.198, 0.042),
          (0.2, 0.051),
          (0.211, 0.051),
          (0.248, 0.045),
          (0.294, 0.041),
          (0.33, 0.034),
        ]
      ],
      m['glove'],
      link,
    )
    for j, z in enumerate([0.211, 0.221]):
      lathe(
        'CuffStripe' + key + str(j),
        [
          (z, 0.049 - j * 0.0012),
          (z, 0.052 - j * 0.0012),
          (z + 0.006, 0.052 - j * 0.0012),
          (z + 0.006, 0.049 - j * 0.0012),
        ],
        m['weft'],
        link,
        axis=2,
        steps=34,
      )


def fingers(side, key, grip, m):
  s = side
  closed(
    'Palm' + key,
    [
      [(s * (x + u * w), y + v * h, z) for u, v in oval(30, 0.673)]
      for z, x, y, w, h in [
        (-0.014, 0.03, 0.002, 0.011, 0.032),
        (0.003, 0.029, 0.002, 0.019, 0.046),
        (0.022, 0.022, 0.001, 0.022, 0.049),
        (0.039, 0.021, -0.006, 0.024, 0.044),
        (0.056, 0.024, -0.012, 0.032, 0.037),
        (0.092, 0.022, -0.025, 0.033, 0.028),
      ]
    ],
    m['glove'],
    grip,
  )
  knuckles = mount('Fingers' + key, (s * 0.033, 0.002, 0.006), grip)
  for i in range(4):
    y = 0.032 - i * 0.0215
    r = 0.0103 - i * 0.00028
    reach = 1 - 0.084 * abs(i - 1)
    closed(
      f'Finger{key}{i}',
      [
        [(s * (x + r * u * cos(a)), y + r * v, z + r * u * sin(a)) for u, v in oval(16, 0.772)]
        for x, z, a in [
          (0.003, 0.007, 0.04),
          (0.007, -0.009, 0),
          (0.002, -0.022, -0.486),
          (-0.008, -0.032, -0.984),
          (-0.026, -0.038, -1.495),
          (-0.043 * reach, -0.036, -1.882),
          (-0.056 * reach, -0.028, -2.464),
          (-0.061 * reach, -0.018, -2.965),
        ]
      ],
      m['glove'],
      knuckles,
    )
    rail(
      f'FingerPipe{key}{i}',
      [(s * 0.044, y, -0.01), (s * 0.042, y, 0.011), (s * 0.036, y, 0.026)],
      0.00136,
      m['weft'],
      grip,
      steps=6,
    )
  closed(
    'Opposition' + key,
    [
      [(s * x, y + 0.014 * u, z + 0.014 * v) for u, v in oval(20, 0.789)]
      for x, y, z in [
        (0.031, -0.013, 0.043),
        (0.014, 0.003, 0.048),
        (-0.007, 0.013, 0.042),
        (-0.021, 0.019, 0.035),
        (-0.04, 0.042, 0.026),
        (-0.044, 0.049, 0.018),
      ]
    ],
    m['glove'],
    grip,
  )
  rail(
    'ThumbSeam' + key,
    [(s * 0.018, 0.011, 0.059), (-s * 0.015, 0.027, 0.051), (-s * 0.043, 0.053, 0.032)],
    0.0021,
    m['weft'],
    grip,
    steps=6,
  )
  mount('Cuff' + key, (s * 0.022, -0.021, 0.079), grip)


def arm(key, s, x, center, pilot, m):
  a = Vector((x + 0.177 * s, 0.899, 0.335))
  r = 0.177
  angle = 0.138
  p = center + Vector(
    (s * r * cos(angle), r * sin(angle) * cos(0.201), -r * sin(angle) * sin(0.201))
  )
  grip = mount('Grip' + key, p, pilot)
  fingers(s, key, grip, m)
  b = p + Vector((s * 0.022, -0.021, 0.079))
  d = b - a
  u = d.normalized()
  pole = Vector((s * 0.214, -1, 0.12))
  pole = (pole - u * pole.dot(u)).normalized()
  upper, fore = 0.326, 0.313
  v = (upper**2 - fore**2 + d.length**2) / 2 / d.length
  joint = a + u * v + pole * sqrt(upper**2 - v**2)
  sleeve(key, s, True, pilot, a, joint, upper, m)
  sleeve(key, s, False, pilot, joint, b, fore, m)


def build(cabin, eye, spec, m):
  pilot = mount('Pilot', tuple(-c for c in eye), cabin)
  hip = mount('Hip', parent=pilot)
  m.update(
    suit=material('Indigo', 0x2B293C, 0.823),
    weft=material('GoldThread', 0xBB9959, 0.632, 0, 0x2A1C0E),
    glove=material('DrivingHide', 0x343644, 0.579, 0, 0x11101A),
    cap=material('PorcelainBlue', 0x343D58, 0.291, 0.176),
  )
  x, y, z = eye
  driver(hip, x, m)
  center = Vector((x, y - spec['drop'], z - 0.54))
  for key, s in [('L', -1), ('R', 1)]:
    arm(key, s, x, center, pilot, m)
