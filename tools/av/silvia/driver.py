"""Seat-relative pilot. Both sleeves have a straight +Z rest axis."""

from math import cos, sin, sqrt

from kit import block, lathe, material, mount, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples

from .steering import lift, reach, tilt, tube


def helmet(hip, x, m):
  head = mount('Helmet', (x, 1.098, 0.298), hip)
  closed(
    'LowCrown',
    [
      [(u * w, y, z + v * d) for u, v in oval(40, 0.836)]
      for y, w, d, z in [
        (-0.117, 0.088, 0.111, -0.019),
        (-0.104, 0.104, 0.142, -0.014),
        (-0.052, 0.116, 0.144, -0.009),
        (0.046, 0.118, 0.14, -0.002),
        (0.089, 0.109, 0.119, 0),
        (0.12, 0.082, 0.094, 0.003),
        (0.139, 0.043, 0.054, 0.007),
        (0.142, 0.011, 0.014, 0.006),
      ]
    ],
    m['composite'],
    head,
  )
  for key, u, v, bias, mat in [
    ('VisorRim', -0.035, 0.087, 0.003, 'gasket'),
    ('FaceShield', -0.026, 0.078, 0.008, 'polished'),
  ]:
    sheet(
      key,
      [
        [
          (
            0.119 * sin(a),
            h - 0.019 * (a / 1.47) ** 2,
            -0.012 - (0.143 + bias) * cos(a) + 0.003 * (h / 0.087) ** 2,
          )
          for a in samples(-1.44, 1.44, 49)
        ]
        for h in samples(u, v, 11)
      ],
      m[mat],
      head,
      flip=True,
    )
  rail(
    'BrowFlash',
    [
      (0.118 * sin(a), 0.089 - 0.011 * a * a, -0.016 - 0.139 * cos(a))
      for a in samples(-1.43, 1.43, 29)
    ],
    0.0047,
    m['lace'],
    head,
  )
  for i in [-1, 1]:
    lathe(
      'HelmetKnob' + str(i),
      [(i * u, r) for u, r in [(0.114, 0.001), (0.114, 0.023), (0.121, 0.021), (0.122, 0.001)]],
      m['dark'],
      head,
      center=(0, 0.012, -0.032),
      steps=28,
    )
  for i in range(5):
    block(
      'ChinVent' + str(i),
      ((i - 2) * 0.013, -0.067, -0.155),
      (0.006, 0.021, 0.005),
      m['shield'],
      head,
      0.002,
    )


def torso(driver, x, m):
  hip = mount('Hip', parent=driver)
  closed(
    'Suit',
    [
      [(x + u * w, y, z + v * d) for u, v in oval(36, 0.786)]
      for y, z, w, d in [
        (0.407, 0.236, 0.157, 0.119),
        (0.501, 0.243, 0.167, 0.121),
        (0.633, 0.247, 0.153, 0.124),
        (0.764, 0.27, 0.172, 0.139),
        (0.859, 0.286, 0.203, 0.127),
        (0.926, 0.315, 0.218, 0.106),
        (0.963, 0.31, 0.159, 0.073),
        (0.978, 0.302, 0.115, 0.068),
      ]
    ],
    m['suit'],
    hip,
  )
  lathe(
    'CollarSuit',
    [(0.936, 0.027), (0.959, 0.098), (0.994, 0.084), (1.021, 0.072), (1.021, 0.048)],
    m['mat'],
    hip,
    axis=1,
    center=(x, 0, 0.298),
    steps=40,
  )
  helmet(hip, x, m)
  rail(
    'Zip',
    [
      (x, y, z)
      for y, z in [
        (0.478, 0.119),
        (0.664, 0.126),
        (0.793, 0.133),
        (0.864, 0.159),
        (0.926, 0.209),
        (0.968, 0.246),
      ]
    ],
    0.003,
    m['thread'],
    hip,
  )
  sheet(
    'ShoulderBelt',
    [
      [(x + u + 0.024 * k, y - 0.014 * k, z) for k in [-1, 1]]
      for u, y, z in [
        (-0.305, 1.056, 0.594),
        (-0.232, 0.981, 0.324),
        (-0.158, 0.945, 0.199),
        (-0.079, 0.868, 0.129),
        (0.023, 0.747, 0.109),
        (0.147, 0.551, 0.127),
        (0.191, 0.435, 0.241),
      ]
    ],
    m['shield'],
    hip,
  )
  for a, s in [('L', -1), ('R', 1)]:
    closed(
      'Knee' + a,
      [
        [(x + s * w + u * r, y + v * h, z) for u, v in oval(28, 0.819)]
        for z, y, w, r, h in [
          (0.338, 0.453, 0.078, 0.072, 0.054),
          (0.181, 0.466, 0.08, 0.088, 0.079),
          (-0.107, 0.514, 0.112, 0.074, 0.072),
          (-0.193, 0.546, 0.128, 0.068, 0.061),
          (-0.247, 0.534, 0.126, 0.062, 0.054),
          (-0.416, 0.386, 0.133, 0.047, 0.058),
          (-0.473, 0.347, 0.127, 0.038, 0.038),
        ]
      ],
      m['suit'],
      hip,
    )
    closed(
      'Shoe' + a,
      [
        [(x + s * 0.124 + u * w, y + v * d, z) for u, v in oval(24, 0.638)]
        for z, y, w, d in [
          (-0.422, 0.326, 0.039, 0.029),
          (-0.454, 0.336, 0.054, 0.041),
          (-0.5, 0.371, 0.05, 0.038),
          (-0.539, 0.398, 0.041, 0.026),
        ]
      ],
      m['grain'],
      hip,
    )


def glove(driver, position, a, s, m):
  hand = mount('Grip' + a, position, driver)
  # Keep the hand centre at the rim. The wrist is an offset child so it
  # can anchor the forearm when the palm rotates around the shift knob.
  mount('Cuff' + a, (s * 0.025, -0.043, 0.077), hand)
  closed(
    'Palm' + a,
    [
      [(s * (x + w * u), y + h * v, z) for u, v in oval(28, 0.683)]
      for x, y, z, w, h in [
        (0.007, 0.004, 0.011, 0.016, 0.041),
        (0.011, -0.003, 0.02, 0.027, 0.05),
        (0.019, -0.009, 0.036, 0.031, 0.048),
        (0.021, -0.022, 0.051, 0.029, 0.038),
        (0.025, -0.041, 0.08, 0.027, 0.03),
      ]
    ],
    m['glove'],
    hand,
  )
  closed(
    'Gauntlet' + a,
    [
      [(s * (x + w * u), y + h * v, z) for u, v in oval(24, 0.615)]
      for x, y, z, w, h in [
        (0.021, -0.026, 0.054, 0.032, 0.039),
        (0.023, -0.033, 0.063, 0.032, 0.036),
        (0.026, -0.046, 0.088, 0.037, 0.034),
        (0.027, -0.052, 0.096, 0.035, 0.034),
      ]
    ],
    m['hide'],
    hand,
  )
  rail(
    'Strap' + a,
    [(s * (0.025 + 0.035 * u), -0.04 + 0.036 * v, 0.077) for u, v in oval(32, 0.63) + [(1, 0)]],
    0.004,
    m['lace'],
    hand,
  )
  rail(
    'GloveEdge' + a,
    [
      (s * x, y, z)
      for x, y, z in [
        (-0.008, 0.019, 0.023),
        (-0.005, 0.018, 0.042),
        (0.01, 0.008, 0.057),
        (0.02, -0.02, 0.071),
      ]
    ],
    0.0023,
    m['thread'],
    hand,
  )
  for j in range(3):
    rail(
      f'PalmRib{a}{j}',
      [
        (s * (0.006 + j * 0.011), y, z)
        for y, z in [(0.014, 0.044), (0.004, 0.05), (-0.014, 0.057), (-0.024, 0.066)]
      ],
      0.00149,
      m['thread'],
      hand,
      steps=6,
    )
  fingers = mount('Knuckles' + a, parent=hand)
  for j in range(4):
    y = 0.033 - 0.021 * j
    closed(
      f'Finger{a}{j}',
      [
        [(s * (x + w * u), y + h * v + dy, z) for u, v in oval(16, 0.733)]
        for x, dy, z, w, h in [
          (0.017, -0.008, 0.031, 0.018, 0.011),
          (0.023, -0.003, 0.013, 0.019, 0.011),
          (0.024, 0.001, -0.004, 0.014, 0.011),
          (0.017, 0.002, -0.019, 0.016, 0.0098),
          (0.003, 0.002, -0.027, 0.014, 0.009),
          (-0.011, 0.001, -0.023, 0.01, 0.008),
          (-0.017, 0, -0.012, 0.007, 0.0066),
        ]
      ],
      m['glove'],
      fingers,
    )
    rail(
      f'KnuckleWelt{a}{j}',
      [
        (s * x, y + dy, z)
        for x, dy, z in [
          (0.011, -0.007, 0.037),
          (0.03, -0.002, 0.025),
          (0.038, 0.001, 0.006),
          (0.035, 0.002, -0.012),
        ]
      ],
      0.0015,
      m['thread'],
      fingers,
      steps=6,
    )
  closed(
    'Thumb' + a,
    [
      [(s * x, y + u * w, z + v * d) for u, v in oval(20, 0.799)]
      for x, y, z, w, d in [
        (0.012, -0.021, 0.041, 0.023, 0.017),
        (-0.006, -0.008, 0.034, 0.019, 0.014),
        (-0.019, 0.017, 0.029, 0.014, 0.015),
        (-0.0198, 0.039, 0.015, 0.0119, 0.011),
        (-0.015, 0.052, 0.008, 0.008, 0.008),
      ]
    ],
    m['glove'],
    hand,
  )


def sleeve(part, a, h, m, top):
  part['span'] = h
  rows = []
  for u, r in (
    [
      (0, 0.05),
      (0.074, 0.067),
      (0.196, 0.069),
      (0.418, 0.065),
      (0.667, 0.058),
      (0.754, 0.06),
      (0.793, 0.055),
      (0.811, 0.059),
      (0.936, 0.049),
      (1.079, 0.04),
    ]
    if top
    else [
      (-0.089, 0.038),
      (0.013, 0.055),
      (0.094, 0.048),
      (0.181, 0.05),
      (0.214, 0.048),
      (0.265, 0.051),
      (0.524, 0.047),
      (0.858, 0.037),
      (0.953, 0.036),
      (1, 0.032),
    ]
  ):
    rows.append([(v * r, w * r * 0.96, u * h) for v, w in oval(24)])
  closed(('Bicep' if top else 'Sleeve') + a, rows, m['suit'], part)
  rail(
    ('PanelCord' if top else 'WristCord') + a,
    [v[7] for v in rows],
    0.002,
    m['thread'],
    part,
    steps=6,
  )
  if top:
    lathe(
      'SuitBand' + a,
      [(0.104, 0.063), (0.104, 0.067), (0.116, 0.067), (0.116, 0.062)],
      m['lace'],
      part,
      axis=2,
      steps=28,
    )


def links(driver, shoulder, grip, a, s, m):
  upper = mount('Upper' + a, shoulder, driver)
  wrist = Vector(grip) + Vector((0.025 * s, -0.043, 0.077))
  p = Vector(shoulder)
  d = wrist - p
  direction = d.normalized()
  normal = Vector((s * 0.16, -1, 0.161))
  normal = (normal - direction * normal.dot(direction)).normalized()
  h = 0.313
  b = 0.279
  along = (h * h + d.length**2 - b * b) / (2 * d.length)
  elbow = p + along * direction + sqrt(h * h - along**2) * normal
  lower = mount('Lower' + a, elbow, driver)
  for joint, v, length in [(upper, elbow - p, h), (lower, wrist - elbow, b)]:
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    joint.rotation_mode = 'QUATERNION'
    joint.rotation_quaternion = (q.w, q.x, -q.z, q.y)
    sleeve(joint, a, length, m, joint == upper)


def build(cabin, ref, spec, m):
  m['glove'] = material('PerforatedPalm', 0x3F444C, 0.648, 0.062, 0x15151A)
  m['suit'] = material('NavyTwill', 0x272B36, 0.877)
  m['composite'] = material('Carbon', 0x22252F, 0.243, 0.472)
  m['polished'] = material('VisorTint', 0x14242C, 0.098, 0.741)
  pilot = mount('Pilot', tuple(-p for p in ref), cabin)
  torso(pilot, ref[0], m)
  for a, s in [('L', -1), ('R', 1)]:
    x = (spec['rim'] - tube) * cos(lift)
    y = (spec['rim'] - tube) * sin(lift)
    grip = (ref[0] + s * x, ref[1] - spec['drop'] + y * cos(tilt), ref[2] - reach + y * sin(tilt))
    glove(pilot, grip, a, s, m)
    links(pilot, (ref[0] + s * 0.188, 0.914, 0.313), grip, a, s, m)
