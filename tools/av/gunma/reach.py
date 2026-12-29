"""Author sleeves along their pin axis. Store the resting solution in the file."""

from kit import block, local, mount, rail
from mathutils import Vector
from profiles import closed, oval

from .occupant import SEAT

A = 0.316
B = 0.292


def sleeve(p, m, name, key, origin, end, span, rows, flashes):
  a = mount(name + key, origin, p)
  a['span'] = span
  a.rotation_mode = 'QUATERNION'
  a.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(Vector(local(end - origin)))
  closed(
    name + 'Sleeve' + key,
    [[(w * u, h * v, z) for u, v in oval(20, 0.889)] for z, w, h in rows],
    m['suit'],
    a,
  )
  for j, (z, w, h, mat) in enumerate(flashes):
    closed(
      name + 'Bind' + key + str(j),
      [
        [(w * u * k, h * v * k, z + d) for u, v in oval(22, 0.889)]
        for d, k in [(-0.007, 0.97), (-0.006, 1), (0.006, 1), (0.008, 0.97)]
      ],
      m[mat],
      a,
    )
  for side in [-1, 1]:
    rail(
      name + 'Stitch' + key + str(side),
      [(w * side, 0, z) for z, w, h in rows],
      0.00144,
      m['fabric'],
      a,
      steps=6,
    )


def links(p, m, side, key, target):
  shoulder = Vector((SEAT + side * 0.181, 1.063, 0.16))
  d = target - shoulder
  dist = d.length
  front = d.normalized()
  pole = Vector((side * 0.296, -1, 0.076))
  pole = (pole - front * pole.dot(front)).normalized()
  along = (A * A - B * B + dist * dist) / 2 / dist
  joint = shoulder + front * along + pole * (A * A - along * along) ** 0.5
  sleeve(
    p,
    m,
    'Upper',
    key,
    shoulder,
    joint,
    A,
    [
      (-0.066, 0.025, 0.029),
      (-0.029, 0.073, 0.069),
      (0.019, 0.085, 0.079),
      (0.09, 0.08, 0.074),
      (0.142, 0.068, 0.067),
      (0.178, 0.062, 0.061),
      (0.222, 0.068, 0.064),
      (0.257, 0.055, 0.054),
      (0.282, 0.062, 0.06),
      (0.315, 0.058, 0.056),
      (0.348, 0.042, 0.039),
      (0.362, 0.024, 0.02),
    ],
    [(0.09, 0.083, 0.077, 'weave'), (0.111, 0.08, 0.074, 'pearl')],
  )
  sleeve(
    p,
    m,
    'Lower',
    key,
    joint,
    target,
    B,
    [
      (-0.044, 0.025, 0.021),
      (-0.018, 0.055, 0.049),
      (0.023, 0.062, 0.063),
      (0.087, 0.061, 0.062),
      (0.116, 0.055, 0.053),
      (0.138, 0.057, 0.055),
      (0.158, 0.049, 0.05),
      (0.18, 0.053, 0.049),
      (0.204, 0.046, 0.044),
      (0.233, 0.046, 0.041),
      (0.249, 0.04, 0.039),
      (0.257, 0.044, 0.042),
      (0.263, 0.044, 0.041),
      (0.278, 0.042, 0.038),
      (0.296, 0.039, 0.036),
      (0.317, 0.028, 0.026),
    ],
    [(0.217, 0.048, 0.046, 'pearl'), (0.237, 0.047, 0.044, 'tape'), (0.278, 0.045, 0.042, 'weave')],
  )


def grasp(p, m, s, key):
  # Palm wraps outboard of the horizontal spoke. Hook each finger over
  # the front of the rim, with the thumb resting on the inside lip.
  h = Vector((SEAT + s * 0.1745, 1.0355, -0.351))
  palm = mount('Grip' + key, h, p)
  wrist = Vector((s * 0.021, -0.041, 0.067))
  cuff = mount('Cuff' + key, wrist, palm)
  closed(
    'Gauntlet' + key,
    [
      [(u * w, y + v * d, z) for u, v in oval(20, 0.672)]
      for y, z, w, d in [
        (0, 0.012, 0.035, 0.025),
        (0, 0, 0.038, 0.032),
        (0.013, -0.018, 0.041, 0.034),
        (0.028, -0.043, 0.037, 0.026),
        (0.034, -0.059, 0.021, 0.019),
      ]
    ],
    m['weave'],
    cuff,
  )
  closed(
    'Palm' + key,
    [
      [(s * (x + u * w), y + h * v, z) for u, v in oval(22, 0.695)]
      for z, x, y, w, h in [
        (-0.015, 0.025, 0.002, 0.011, 0.036),
        (0.001, 0.026, 0.003, 0.015, 0.045),
        (0.023, 0.024, 0.001, 0.022, 0.049),
        (0.039, 0.019, -0.011, 0.024, 0.043),
        (0.058, 0.02, -0.039, 0.029, 0.031),
        (0.074, 0.021, -0.045, 0.023, 0.018),
      ]
    ],
    m['glove'],
    palm,
  )
  rail(
    'Thumb' + key,
    [
      (s * x, y, z)
      for x, y, z in [
        (0.014, -0.026, 0.039),
        (-0.008, -0.013, 0.032),
        (-0.022, 0.006, 0.024),
        (-0.029, 0.023, 0.016),
        (-0.031, 0.031, 0.002),
      ]
    ],
    0.0135,
    m['weave'],
    palm,
  )
  block(
    'PadThumb' + key, (-0.031 * s, 0.03, 0.003), (0.023, 0.024, 0.027), m['weave'], palm, 0.0109
  )
  flex = mount('Fingers' + key, (s * 0.027, 0.003, -0.002), palm)
  for i, y in enumerate([0.031, 0.011, -0.01, -0.029]):
    name = 'Digit' + key + str(i)
    # Round the fingertips along their local path, narrowing the small finger.
    r = [0.0105, 0.0116, 0.0104, 0.009][i]
    t = (1, 0.98, 0.951, 0.834)[i]
    path = [
      (0.006, 0.022),
      (0.007, 0.002),
      (0.001, -0.013),
      (-0.015, -0.023),
      (-0.031, -0.022),
      (-0.043, -0.017),
      (-0.049, -0.009),
    ]
    path = [(s * x * t, y - 0.214 * z, z * t) for x, z in path]
    rail(name, path, r, m['glove'], flex, steps=10)
    block(
      'FingerPad' + key + str(i), path[-1], (r * 1.88, 2 * r, 2 * r), m['weave'], flex, 0.88 * r
    )
    rail(
      'Knuckle' + key + str(i),
      [(s * 0.014, y - 0.007, 0.021), (s * 0.016, y, 0.007), (s * 0.012, y + 0.003, -0.011)],
      0.0023,
      m['pearl'],
      flex,
      steps=6,
    )
  rail(
    'Inside' + key,
    [
      (s * x, y, z)
      for x, y, z in [
        (0.034, 0.041, 0.016),
        (0.043, 0.025, 0.024),
        (0.043, -0.023, 0.03),
        (0.031, -0.047, 0.055),
      ]
    ],
    0.0023,
    m['tape'],
    palm,
    steps=7,
  )
  for i in range(3):
    rail(
      'GloveDart' + key + str(i),
      [
        (s * (x + 0.003 * i), y + 0.008 * i, z - 0.004 * i)
        for x, y, z in [
          (0.003, 0.011, 0.034),
          (0.012, 0.006, 0.04),
          (0.021, 0.002, 0.044),
          (0.031, 0.006, 0.038),
          (0.039, 0.011, 0.028),
        ]
      ],
      0.00162,
      m['pearl' if i != 1 else 'tape'],
      palm,
      steps=6,
    )
  links(p, m, s, key, h + wrist)
