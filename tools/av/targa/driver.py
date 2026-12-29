"""Seated driver for the low wheel, with arm lengths measured to the glove cuffs."""

from math import cos, pi, sin

from kit import block, lathe, local, mount, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples, stations


def lid(hip, m):
  p = mount('Helmet', (-0.343, 1.075, 0.056), hip)
  sections = [
    (-0.148, 0.073, 0.086, -0.016),
    (-0.125, 0.122, 0.131, -0.023),
    (-0.094, 0.133, 0.164, -0.012),
    (-0.066, 0.136, 0.168, -0.011),
    (0.022, 0.136, 0.156, 0.0),
    (0.069, 0.131, 0.146, 0.003),
    (0.117, 0.097, 0.11, 0.006),
    (0.137, 0.067, 0.078, 0.008),
    (0.145, 0.018, 0.028, 0.009),
  ]
  profile = stations(sections)

  def point(t, y, r):
    a, b, c = profile(y)
    return a * r * sin(t), y, c - b * r * cos(t)

  closed(
    'CrashLiner',
    [[point(t, y, 1) for t in samples(-pi, pi, 64)[:-1]] for y in samples(-0.148, 0.132, 32)],
    m['hide'],
    p,
  )
  closed(
    'CrashCap',
    [[point(t, y, 1.009) for t in samples(-pi, pi, 64)[:-1]] for y in samples(0.058, 0.145, 18)],
    m['alloy'],
    p,
  )
  for tag, lo, hi, r, mat in [
    ('Foam', -0.069, 0.064, 1.014, 'gasket'),
    ('Visor', -0.06, 0.056, 1.024, 'lens'),
  ]:
    sheet(
      tag,
      [
        [
          point(1.37 * u, lo + (hi - lo) * v + 0.022 * u**4 * (1 - 2 * v), r)
          for u in samples(-1, 1, 44)
        ]
        for v in samples(0, 1, 13)
      ],
      m[mat],
      p,
      flip=True,
    )
  for j, y in enumerate((-0.101, -0.112)):
    rail(
      'HelmetTape' + str(j),
      [point(t, y, 1.008) for t in samples(-pi, pi, 64)],
      0.0034,
      m['blade' if j == 0 else 'roll'],
      p,
    )
  for s, k in [(-1, 'L'), (1, 'R')]:
    lathe(
      'Cover' + k,
      [
        (s * x, y)
        for x, y in [(0.128, 0.021), (0.141, 0.019), (0.144, 0.012), (0.144, 0.002), (0.13, 0.002)]
      ],
      m['jacket'],
      p,
      center=(0, -0.012, -0.032),
      steps=24,
    )
    rail(
      'Dart' + k,
      [point(s * (1.533 + 0.772 * t), 0.074 + 0.045 * t, 1.018) for t in samples(0, 1, 18)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'Slot' + k,
      [point(s * (0.244 + 0.31 * t), -0.083 + 0.002 * t, 1.013) for t in samples(0, 1, 13)],
      0.004,
      m['gasket'],
      p,
    )
  block('HingeStop', (0, -0.073, -0.181), (0.049, 0.017, 0.009), m['seal'], p, 0.004)


def torso(hip, m):
  levels = [
    (0.401, 0.128, 0.096, 0.047),
    (0.504, 0.142, 0.104, 0.05),
    (0.601, 0.147, 0.109, 0.062),
    (0.754, 0.176, 0.123, 0.077),
    (0.843, 0.198, 0.118, 0.094),
    (0.902, 0.175, 0.096, 0.103),
    (0.941, 0.087, 0.077, 0.098),
    (0.987, 0.071, 0.064, 0.079),
  ]
  closed(
    'Suit',
    [[(-0.343 + a * u, y, z + b * v) for u, v in oval(36, 0.811)] for y, a, b, z in levels],
    m['seat'],
    hip,
  )
  rail(
    'Zipper',
    [
      (-0.343, 0.934, 0.015),
      (-0.343, 0.853, -0.024),
      (-0.343, 0.763, -0.049),
      (-0.343, 0.664, -0.054),
      (-0.343, 0.512, -0.066),
    ],
    0.0042,
    m['neutral'],
    hip,
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'Piping' + k,
      [
        (-0.343 + s * x, y, z)
        for x, y, z in [
          (0.081, 0.932, 0.051),
          (0.079, 0.86, -0.016),
          (0.074, 0.756, -0.035),
          (0.085, 0.634, -0.035),
          (0.076, 0.586, -0.037),
        ]
      ],
      0.0032,
      m['roll'],
      hip,
    )
    for tag, x, y, z, x2, y2, z2, r1, r2 in [
      ('Thigh', s * 0.078, 0.487, 0.048, s * 0.109, 0.513, -0.311, 0.092, 0.073),
      ('Shin', s * 0.109, 0.513, -0.311, s * 0.099, 0.338, -0.523, 0.069, 0.045),
    ]:
      closed(
        tag + 'Suit' + k,
        [
          [(-0.343 + xx + r * a, yy + r * b, zz) for a, b in oval(22)]
          for xx, yy, zz, r in [(x, y, z, r1), (x2, y2, z2, r2)]
        ],
        m['seat'],
        hip,
      )
    closed(
      'Shoe' + k,
      [
        [(-0.343 + s * 0.096 + 0.049 * u, y + h * v, z) for u, v in oval(22, 0.569)]
        for z, y, h in [
          (-0.471, 0.342, 0.034),
          (-0.517, 0.347, 0.063),
          (-0.596, 0.38, 0.049),
          (-0.655, 0.407, 0.044),
        ]
      ],
      m['gasket'],
      hip,
    )
  path = [
    (-0.654, 0.911, 0.655),
    (-0.558, 0.932, 0.289),
    (-0.489, 0.932, 0.097),
    (-0.459, 0.899, -0.011),
    (-0.361, 0.776, -0.062),
    (-0.24, 0.606, -0.064),
    (-0.161, 0.51, 0.023),
    (-0.123, 0.451, 0.152),
  ]
  strip = [[(x + 0.018 * i, y + 0.014 * i, z) for i in [-1, 1]] for x, y, z in path]
  sheet('ShoulderBelt', strip, m['gasket'], hip)
  sheet('ShoulderBack', strip, m['gasket'], hip, flip=True)
  lid(hip, m)


def glove(pilot, spec, m, s, k):
  palm = mount('Grip' + k, (-0.343 + s * spec['rim'], 0.751089, -0.355), pilot)
  cuff = (s * 0.032, -0.009, 0.078)
  mount('Cuff' + k, cuff, palm)
  closed(
    'Palm' + k,
    [
      [(s * (x + a * w), y + b * h, z) for a, b in oval(24, 0.713)]
      for z, x, y, w, h in [
        (-0.006, 0.032, 0.002, 0.014, 0.044),
        (0.009, 0.024, 0.005, 0.026, 0.054),
        (0.037, 0.014, 0.003, 0.037, 0.057),
        (0.062, 0.027, -0.003, 0.032, 0.046),
        (0.078, 0.032, -0.009, 0.035, 0.039),
      ]
    ],
    m['glove'],
    palm,
  )
  closed(
    'Wrist' + k,
    [
      [(s * (0.032 + a * w), -0.009 + b * h, z) for a, b in oval(24, 0.779)]
      for z, w, h in [
        (0.062, 0.034, 0.044),
        (0.07, 0.04, 0.045),
        (0.091, 0.041, 0.044),
        (0.098, 0.039, 0.042),
      ]
    ],
    m['hide'],
    palm,
  )
  rail(
    'WristTape' + k,
    [(s * (0.032 + 0.041 * u), -0.009 + 0.045 * v, 0.077) for u, v in oval(26, 0.779) + [(1, 0)]],
    0.0021,
    m['welt'],
    palm,
  )
  fingers = mount('Fingers' + k, (s * 0.034, 0, 0.009), palm)
  for j, y in enumerate([0.038, 0.013, -0.011, -0.032]):
    w = [0.012, 0.012, 0.011, 0.009][j]
    points = [
      (s * (x - 0.034), y + rise, z - 0.009)
      for x, z, rise in [
        (0.034, 0.027, 0.003),
        (0.037, -0.004, 0.001),
        (0.025, -0.023, 0),
        (0.004, -0.031, -0.001),
        (-0.018, -0.026, -0.002),
        (-0.026, -0.014, 0),
      ]
    ]
    rail(f'Finger{j}' + k, points, w, m['glove'], fingers, steps=12)
    rail(
      f'Pip{j}' + k,
      [(s * 0.001, y + 0.003, 0.026), (s * 0.008, y + 0.003, 0.009), (s * 0.01, y, -0.012)],
      0.0029,
      m['roll'],
      fingers,
      steps=7,
    )
  rail(
    'Thumb' + k,
    [
      (s * x, y, z)
      for x, y, z in [
        (0.018, 0.009, 0.041),
        (-0.004, 0.021, 0.042),
        (-0.021, 0.04, 0.028),
        (-0.023, 0.05, 0.011),
        (-0.013, 0.053, 0.002),
      ]
    ],
    0.0157,
    m['glove'],
    palm,
    steps=14,
  )
  for j, d in enumerate([-0.012, 0.009, 0.03]):
    rail(
      'DartGlove' + str(j) + k,
      [
        (s * x, y + d, z)
        for x, y, z in [(0.046, 0.001, 0.02), (0.041, 0.002, 0.055), (0.033, 0.001, 0.069)]
      ],
      0.002,
      m['welt'],
      palm,
      steps=6,
    )
  return palm.location + Vector(local(cuff))


def person(cabin, origin, spec, m):
  pilot = mount('Pilot', [-v for v in origin], cabin)
  hip = mount('Hip', parent=pilot)
  torso(hip, m)
  for s, k in [(-1, 'L'), (1, 'R')]:
    wrist = glove(pilot, spec, m, s, k)
    a, b = 0.305, 0.29
    shoulder = Vector(local((-0.343 + s * 0.174, 0.858, 0.113)))
    delta = wrist - shoulder
    normal = delta.normalized()
    power = Vector(local((s * 0.248, -1, 0.083)))
    pole = (power - normal * normal.dot(power)).normalized()
    h = (a * a - b * b + delta.length_squared) / (2 * delta.length)
    joint = shoulder + normal * h + pole * (a * a - h * h) ** 0.5
    for name, pt, end, span, shape in [
      (
        'Upper',
        shoulder,
        joint,
        a,
        [
          (-0.054, 0.025),
          (-0.019, 0.063),
          (0.047, 0.072),
          (0.187, 0.061),
          (0.266, 0.054),
          (0.299, 0.058),
          (0.33, 0.022),
        ],
      ),
      (
        'Lower',
        joint,
        wrist,
        b,
        [
          (-0.031, 0.029),
          (-0.011, 0.054),
          (0.052, 0.059),
          (0.112, 0.058),
          (0.197, 0.047),
          (0.239, 0.041),
          (0.296, 0.033),
        ],
      ),
    ]:
      pin = mount(name + k, parent=pilot)
      pin.location = pt
      pin['span'] = span
      pin.rotation_mode = 'QUATERNION'
      pin.rotation_quaternion = Vector(local((0, 0, 1))).rotation_difference(end - pt)
      closed(
        name + 'Sleeve' + k,
        [[(a1 * w, b1 * w, z) for a1, b1 in oval(20)] for z, w in shape],
        m['seat'],
        pin,
      )
      for j, x in enumerate((0.61, 0.71)):
        rail(
          name + f'Seam{j}' + k,
          [(s * x * w, -((1 - x * x) ** 0.5) * w, z) for z, w in shape],
          0.0021,
          m['roll'],
          pin,
          steps=6,
        )
