"""Leather wheel with red lacing, titanium spoke sleeves and a soft triangular pad."""

from math import cos, pi, sin, tau

from kit import lathe, material, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink

tilt = -0.197
reach = 0.489
tube = 0.015
lift = 0.254


def wrap(wheel, r, m):
  sections = []
  for a in samples(0, tau, 120)[:-1]:
    pinch = abs(sin(a))
    pad = 0.0051 * max(0, 1 - ((pinch - 0.291) / 0.192) ** 2)
    sections.append(
      [
        (
          (r + u * (tube + pad)) * cos(a),
          (r + u * (tube + pad)) * sin(a),
          v * (0.0174 + 0.51 * pad),
        )
        for u, v in oval(24, 0.969)
      ]
    )
  sheet('LeatherRim', sections + sections[:1], m['hide'], wheel, wrap=True, flip=True)
  for i, theta in enumerate([0.0, pi]):
    path = []
    for k in range(77):
      a = theta + 0.091 + k * (pi - 0.182) / 76
      pad = 0.0051 * max(0, 1 - ((abs(sin(a)) - 0.291) / 0.192) ** 2)
      rad = r - 0.01293 - pad + 0.0012 * (k % 2)
      path.append((rad * cos(a), rad * sin(a), 0.0081 + 0.0026 * (k % 2)))
    rail('Lacing' + str(i), path, 0.00117, m['lace'], wheel, steps=6)
  for i, angle in enumerate([0.594, pi - 0.594, pi + 0.323, tau - 0.323]):
    rail(
      'Join' + str(i),
      [
        ((r + 0.0151 * cos(q)) * cos(angle), (r + 0.0151 * cos(q)) * sin(angle), 0.01755 * sin(q))
        for q in samples(0, tau, 25)
      ],
      0.001,
      m['grain'],
      wheel,
      steps=6,
    )


def pad(wheel, m):
  outline = [
    (-0.073, 0.017),
    (-0.069, 0.032),
    (-0.047, 0.046),
    (-0.026, 0.054),
    (0, 0.058),
    (0.026, 0.054),
    (0.047, 0.046),
    (0.069, 0.032),
    (0.073, 0.017),
    (0.069, -0.009),
    (0.056, -0.033),
    (0.031, -0.059),
    (0.021, -0.087),
    (-0.021, -0.087),
    (-0.031, -0.059),
    (-0.056, -0.033),
    (-0.069, -0.009),
  ]
  closed(
    'Horn',
    [
      [(x * f, y * f - 0.009, z) for x, y in outline]
      for f, z in [
        (0.91, -0.068),
        (0.995, -0.054),
        (1, -0.019),
        (0.953, -0.004),
        (0.742, 0.002),
        (0.551, 0.006),
      ]
    ],
    m['grain'],
    wheel,
  )
  for a, s in [('L', -1), ('R', 1)]:
    for key, profile, mat in [
      (
        'GripWeb',
        [
          (0.054, 0.026, -0.026),
          (0.069, 0.022, -0.024),
          (0.101, 0.021, -0.016),
          (0.123, 0.023, -0.013),
          (0.145, 0.027, -0.008),
          (0.156, 0.021, 0),
        ],
        'hide',
      ),
      (
        'CuffPlate',
        [
          (0.077, 0.023, -0.023),
          (0.08, 0.024, -0.022),
          (0.104, 0.023, -0.016),
          (0.107, 0.022, -0.015),
        ],
        'alloy',
      ),
    ]:
      closed(
        key + a,
        [
          [
            (s * x, u * h - 0.002, z + v * (0.023 if key == 'CuffPlate' else 0.02))
            for u, v in oval(24, 0.618)
          ]
          for x, h, z in profile
        ],
        m[mat],
        wheel,
      )
    rail(
      'SpokeReveal' + a,
      [(s * 0.109, 0.022 * u - 0.002, -0.015 + 0.02 * v) for u, v in oval(27, 0.618)],
      0.0014,
      m['gasket'],
      wheel,
    )
  closed(
    'SixOClock',
    [
      [(w * u, y, z + 0.022 * v) for u, v in oval(24, 0.676)]
      for w, y, z in [
        (0.032, -0.045, -0.026),
        (0.021, -0.096, -0.012),
        (0.021, -0.127, -0.008),
        (0.028, -0.154, -0.003),
      ]
    ],
    m['hide'],
    wheel,
  )
  lathe(
    'Boss',
    [(0.004, 0.001), (0.004, 0.029), (0.009, 0.026), (0.009, 0.001)],
    m['gasket'],
    wheel,
    axis=2,
    steps=48,
  )
  lathe(
    'BossEdge',
    [(0.004, 0.02), (0.006, 0.024), (0.011, 0.023), (0.012, 0.02), (0.009, 0.019)],
    m['ash'],
    wheel,
    axis=2,
    steps=48,
  )
  rail(
    'Inset',
    [
      (x, y, 0.011) for x, y in [(0.004, 0.014), (-0.009, -0.003), (0.006, 0.002), (-0.004, -0.014)]
    ],
    0.002,
    m['lace'],
    wheel,
  )
  ink = Ink(0.004)
  ink.text('SRS', 0, -0.039, 0.0052, weight=0.131)
  ink.apply('HornStamp', m['seal'], wheel)


def build(cabin, spec, m):
  m['lace'] = material('ScarletThread', 0x9F242E, 0.568, 0.026)
  bearing = mount('Column', (0, -spec['drop'], -reach), cabin)
  bearing.rotation_euler.x = tilt
  wheel = mount('Handwheel', parent=bearing)
  closed(
    'ColumnCover',
    [
      [(u * w, v * h - 0.055, z) for u, v in oval(28, 0.579)]
      for z, w, h in [
        (-0.257, 0.057, 0.051),
        (-0.166, 0.072, 0.056),
        (-0.138, 0.071, 0.052),
        (-0.121, 0.066, 0.05),
        (-0.105, 0.051, 0.036),
      ]
    ],
    m['grain'],
    bearing,
  )
  lathe(
    'RotorJoint',
    [
      (-0.132, 0.001),
      (-0.132, 0.041),
      (-0.102, 0.042),
      (-0.098, 0.037),
      (-0.093, 0.041),
      (-0.057, 0.041),
      (-0.051, 0.001),
    ],
    m['seal'],
    bearing,
    axis=2,
    center=(0, -0.014, 0),
    steps=40,
  )
  for s, key in [(-1, 'Light'), (1, 'Water')]:
    rail(
      key + 'Lever',
      [(s * 0.041, -0.017, -0.139), (s * 0.107, 0.002, -0.107), (s * 0.146, 0.013, -0.1)],
      0.0084,
      m['seal'],
      bearing,
    )
    lathe(
      key + 'Rotary',
      [
        (s * x, r)
        for x, r in [
          (0.109, 0.005),
          (0.113, 0.012),
          (0.137, 0.014),
          (0.151, 0.014),
          (0.16, 0.009),
          (0.16, 0.001),
        ]
      ],
      m['grain'],
      bearing,
      center=(0, 0.013, -0.101),
      steps=26,
    )
    for i in [0, 1]:
      lathe(
        key + 'Band' + str(i),
        [(s * x, r) for x, r in [(0.129, 0.013), (0.131, 0.0145), (0.133, 0.0145), (0.133, 0.013)]],
        m['thread'],
        bearing,
        center=(s * i * 0.015, 0.013, -0.101),
        steps=20,
      )
  wrap(wheel, spec['rim'] - tube, m)
  pad(wheel, m)
