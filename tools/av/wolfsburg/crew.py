"""Slate cloth, dark goatskin with blue stitching and a silver open collar."""

from math import cos, sin

from kit import block, local, material, mount, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples

from .multifunction import REACH, TILT


def torso(p, x, m):
  hip = mount('Hip', (x, 0, 0), p)
  closed(
    'Jacket',
    [
      [(u * w, y, z + d * v) for u, v in oval(28, 0.78)]
      for y, z, w, d in (
        (0.53, 0.154, 0.125, 0.09),
        (0.594, 0.107, 0.169, 0.131),
        (0.69, 0.092, 0.147, 0.128),
        (0.87, 0.126, 0.17, 0.126),
        (0.983, 0.145, 0.209, 0.116),
        (1.039, 0.161, 0.196, 0.104),
        (1.09, 0.181, 0.123, 0.083),
        (1.127, 0.182, 0.076, 0.069),
      )
    ],
    m['suit'],
    hip,
  )
  closed(
    'Collar',
    [
      [(0.084 * u, y, z + 0.077 * v) for u, v in oval(26)]
      for y, z in ((1.068, 0.185), (1.132, 0.181), (1.214, 0.19))
    ],
    m['seat'],
    hip,
  )
  for s, k in ((-1, 'L'), (1, 'R')):
    closed(
      'Thigh' + k,
      [
        [(s * x + u * w, y + h * v, z) for u, v in oval(20, 0.795)]
        for x, y, z, w, h in (
          (0.135, 0.614, -0.273, 0.059, 0.071),
          (0.136, 0.634, -0.225, 0.071, 0.079),
          (0.102, 0.609, 0.009, 0.086, 0.1),
          (0.092, 0.592, 0.206, 0.082, 0.084),
        )
      ],
      m['suit'],
      hip,
    )
    closed(
      'Shin' + k,
      [
        [(s * x + 0.059 * u, y, z + v * d) for u, v in oval(20)]
        for x, y, z, d in (
          (0.141, 0.332, -0.419, 0.046),
          (0.132, 0.411, -0.357, 0.06),
          (0.135, 0.571, -0.258, 0.063),
          (0.136, 0.676, -0.218, 0.056),
        )
      ],
      m['suit'],
      hip,
    )
    block(
      'Shoe' + k,
      (s * 0.14, 0.33, -0.451),
      (0.115, 0.092, 0.19),
      m['seal'],
      hip,
      0.043,
      (-0.41, 0, 0),
    )
  rail(
    'Zip',
    [(-0.006, 0.653, -0.035), (-0.003, 0.829, -0.016), (0, 0.983, 0.023), (0.002, 1.072, 0.074)],
    0.003,
    m['seal'],
    hip,
  )
  closed(
    'ThreePoint',
    [
      [
        (x + dx, y + 0.01 * dx, z + dz)
        for dx, dz in ((-0.021, -0.002), (0.021, -0.002), (0.021, 0.003), (-0.021, 0.003))
      ]
      for x, y, z in (
        (0.239, 0.58, 0.168),
        (0.163, 0.642, 0.006),
        (0.076, 0.768, -0.033),
        (-0.074, 0.967, 0.013),
        (-0.137, 1.061, 0.101),
        (-0.25, 1.149, 0.181),
        (-0.294, 1.201, 0.277),
      )
    ],
    m['tape'],
    hip,
    soft=False,
  )
  helmet = mount('Helmet', (0, 1.256, 0.18), hip)
  closed(
    'Dome',
    [
      [(u * w, y, z + v * h) for u, v in oval(32, 0.816)]
      for y, z, w, h in (
        (-0.126, -0.015, 0.096, 0.124),
        (-0.091, -0.023, 0.111, 0.151),
        (-0.037, -0.014, 0.125, 0.158),
        (0.068, 0.002, 0.133, 0.148),
        (0.107, 0.016, 0.118, 0.127),
        (0.149, 0.026, 0.079, 0.099),
        (0.164, 0.024, 0.035, 0.036),
      )
    ],
    m['rim'],
    helmet,
  )
  sheet(
    'Visor',
    [
      [((0.131 + d) * sin(t), y, -0.015 - (0.171 + d) * cos(t)) for t in samples(-1.445, 1.445, 35)]
      for y, d in ((-0.031, -0.001), (-0.024, 0.003), (0.042, 0.003), (0.067, -0.004))
    ],
    m['gloss'],
    helmet,
    flip=True,
  )
  rail(
    'SealHelmet',
    [(0.127 * sin(t), 0.067, -0.018 - 0.173 * cos(t)) for t in samples(-1.462, 1.462, 34)],
    0.006,
    m['tape'],
    helmet,
  )
  for s, k in ((-1, 'L'), (1, 'R')):
    rail(
      'Accent' + k,
      [
        (s * x, y, z)
        for x, y, z in (
          (0.062, 0.112, -0.09),
          (0.051, 0.145, -0.043),
          (0.034, 0.16, 0.038),
          (0.035, 0.138, 0.108),
          (0.036, 0.071, 0.145),
          (0.041, -0.056, 0.138),
        )
      ],
      0.007,
      m['blue'],
      helmet,
    )


def hand(p, side, key, x, y, m):
  palm = mount(
    'Grip' + key,
    (
      x + side * 0.173,
      y + 0.036 * cos(TILT) - 0.011 * sin(TILT),
      0.154 - REACH + 0.036 * sin(TILT) + 0.011 * cos(TILT),
    ),
    p,
  )
  fingers = mount('Fingers' + key, parent=palm)
  cuff = mount('Cuff' + key, (side * 0.025, -0.053, 0.069), palm)
  closed(
    'Glove' + key,
    [
      [(side * (w * u + cx), y, cz + d * v) for u, v in oval(22, 0.667)]
      for cx, y, cz, w, d in (
        (0.019, -0.064, 0.063, 0.034, 0.024),
        (0.015, -0.046, 0.053, 0.041, 0.027),
        (0.008, -0.018, 0.037, 0.041, 0.026),
        (0.009, 0.016, 0.03, 0.039, 0.023),
        (0.014, 0.039, 0.028, 0.034, 0.018),
        (0.017, 0.05, 0.025, 0.018, 0.012),
      )
    ],
    m['leather'],
    palm,
  )
  for i in range(4):
    y = 0.037 - i * 0.0197
    radius = 0.0117 - 0.00046 * i
    curl = [
      (0.024, 0.028),
      (0.037, 0.017),
      (0.042, 0.003),
      (0.036, -0.017),
      (0.024, -0.028),
      (0.007, -0.033),
      (-0.012 + 0.004 * i, -0.026),
    ]
    closed(
      f'Curve{i}' + key,
      [
        [
          (
            side * (cx + scale * radius * u * cos(a)),
            y + v * radius * scale,
            cz + scale * radius * u * sin(a),
          )
          for u, v in oval(14)
        ]
        for j, (cx, cz) in enumerate(curl)
        for a, scale in [(1.063 - j * 0.529, 0.716 if j == 6 else 0.986)]
      ],
      m['leather'],
      fingers,
    )
    knuckle = [0.046, 0.052, 0.058, 0.064][i]
    rail(
      'TopSeam' + str(i) + key,
      [
        (side * dx, y, dz)
        for dx, dz in (
          (-0.005, knuckle - 0.001),
          (0.011, knuckle + 0.002),
          (0.027, knuckle - 0.002),
          (0.04, knuckle - 0.013),
          (0.048, 0.017),
          (0.052, 0.004),
        )
      ],
      0.0011,
      m['tape'],
      palm,
      steps=6,
    )
    block(
      f'Flex{i}' + key,
      (side * 0.017, y, knuckle),
      (0.028, 0.012, 0.0065),
      m['tape'],
      palm,
      0.002,
      (-0.29, side * 0.159, 0),
    )
  rail(
    'Opposed' + key,
    [
      (side * dx, dy, dz)
      for dx, dy, dz in (
        (-0.006, -0.025, 0.046),
        (-0.024, -0.002, 0.036),
        (-0.035, 0.019, 0.024),
        (-0.035, 0.03, 0.004),
        (-0.028, 0.031, -0.008),
      )
    ],
    0.0138,
    m['leather'],
    palm,
    steps=12,
  )
  rail(
    'ThumbThread' + key,
    [
      (side * dx, dy, dz)
      for dx, dy, dz in (
        (-0.011, -0.021, 0.057),
        (-0.03, -0.003, 0.044),
        (-0.044, 0.019, 0.031),
        (-0.044, 0.029, 0.013),
      )
    ],
    0.0013,
    m['accent'],
    palm,
    steps=5,
  )
  block(
    'Backhand' + key,
    (side * 0.002, -0.032, 0.074),
    (0.042, 0.032, 0.009),
    m['tape'],
    palm,
    0.004,
    (-0.387, 0.112 * side, 0),
  )
  for i in (-1, 0, 1):
    block(
      'Pip' + str(i) + key,
      (side * (0.003 + 0.009 * i), -0.031, 0.08),
      (0.003, 0.017, 0.002),
      m['seam'] if i else m['accent'],
      palm,
      0.0008,
      (-0.387, 0.112 * side, -0.22 * side),
    )
  closed(
    'Wrist' + key,
    [
      [(u * w, v * h, z) for u, v in oval(20)]
      for z, w, h in (
        (-0.029, 0.035, 0.022),
        (-0.002, 0.042, 0.036),
        (0.022, 0.043, 0.037),
        (0.051, 0.038, 0.031),
      )
    ],
    m['seal'],
    cuff,
  )
  rail(
    'PalmEdge' + key,
    [
      (side * dx, y, z)
      for dx, y, z in (
        (-0.021, 0.034, 0.043),
        (-0.021, 0.019, 0.05),
        (-0.02, 0.002, 0.055),
        (-0.017, -0.019, 0.062),
        (-0.018, -0.034, 0.071),
      )
    ],
    0.0015,
    m['seam'],
    palm,
    steps=7,
  )
  rail(
    'BandEdge' + key,
    [(0.044 * x, 0.038 * y, 0.006) for x, y in oval(35) + [(1, 0)]],
    0.0018,
    m['accent'],
    cuff,
    steps=7,
  )
  return Vector(palm.location) + Vector(cuff.location)


def sleeve(p, s, key, start, target, m):
  # Start with the wheel centred for the unanimated asset. In game the
  # same two lengths are solved from the wrist after each steering update.
  joint = Vector(local(start))
  a, b = 0.303, 0.299
  diff = target - joint
  reach = diff.length
  n = diff.normalized()
  l = (reach * reach + a * a - b * b) / (2 * reach)
  out = Vector(local((s * 0.241, -1, 0.114)))
  elbow = joint + n * l + (out - n * out.dot(n)).normalized() * (a * a - l * l) ** 0.5
  upper = mount('Upper' + key, start, p)
  lower = mount('Lower' + key, (elbow.x, elbow.z, -elbow.y), p)
  for node, direction, span, r0, r1, k in (
    (upper, elbow - joint, a, 0.071, 0.053, 'Bicep'),
    (lower, target - elbow, b, 0.059, 0.044, 'Forearm'),
  ):
    node.rotation_mode = 'QUATERNION'
    node.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(direction.normalized())
    node['span'] = span
    closed(
      k + key,
      [
        [
          ((r0 + (r1 - r0) * v) * w * u, (r0 + (r1 - r0) * v) * w * t, span * v)
          for u, t in oval(18, 0.89)
        ]
        for v, w in (
          (-0.128, 0.52),
          (-0.083, 0.869),
          (0, 1),
          (0.18, 0.972),
          (0.409, 0.959),
          (0.608, 0.937),
          (0.679, 1.032),
          (0.719, 0.951),
          (0.823, 0.947),
          (0.95, 0.969),
          (1, 0.89),
          (1.061, 0.61),
        )
      ],
      m['suit'],
      node,
    )
    for j in [-1, 1]:
      rail(
        'Crease' + k + str(j) + key,
        [
          (s * 0.875 * rad, j * 0.467 * rad, span * v)
          for v in samples(0.031, 0.958, 19)
          for rad in [r0 + (r1 - r0) * v]
        ],
        0.00166,
        m['blue'],
        node,
        steps=6,
      )
  closed(
    'CuffBand' + key,
    [[(u * 0.046, v * 0.045, z) for u, v in oval(20)] for z in (0.267, 0.291)],
    m['tape'],
    lower,
  )


def crew(cabin, origin, m, spec):
  m['suit'] = material('Slate', 0x283344, 0.808, 0.021, 0x101622)
  x, y, z = origin
  p = mount('Pilot', (-x, -y, -z), cabin)
  torso(p, x, m)
  for s, key in ((-1, 'L'), (1, 'R')):
    wrist = hand(p, s, key, x, y - spec['drop'], m)
    sleeve(p, s, key, (x + s * 0.178, 1.016, 0.144), wrist, m)
