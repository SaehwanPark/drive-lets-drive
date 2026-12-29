"""Deep gloss relief under the milled faces. Rotor spins under the carrier."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount
from profiles import closed, oval


def tyre(rotor, label, s, m):
  rubber = [
    (-0.086, 0.224),
    (-0.098, 0.239),
    (-0.104, 0.263),
    (-0.105, 0.277),
    (-0.101, 0.301),
    (-0.096, 0.315),
    (-0.091, 0.322),
    (-0.082, 0.328),
    (-0.074, 0.329),
  ]
  for x in (-0.056, -0.019, 0.019, 0.056):
    rubber.extend(
      [
        (x - 0.006, 0.33),
        (x - 0.0045, 0.3299),
        (x - 0.0038, 0.324),
        (x + 0.0038, 0.324),
        (x + 0.0045, 0.3299),
        (x + 0.006, 0.33),
      ]
    )
  rubber.extend(
    [
      (0.074, 0.329),
      (0.082, 0.328),
      (0.091, 0.322),
      (0.096, 0.315),
      (0.101, 0.301),
      (0.105, 0.277),
      (0.104, 0.263),
      (0.098, 0.239),
      (0.086, 0.224),
    ]
  )
  lathe('Tyre_' + label, rubber, m['tread'], rotor, steps=100)
  for j, (x, r, d) in enumerate(
    [
      (0.099, 0.244, 0.0021),
      (0.101, 0.249, 0.001),
      (0.1037, 0.287, 0.001),
      (0.102, 0.293, 0.0014),
      (0.1006, 0.302, 0.0008),
    ]
  ):
    lathe(
      f'Relief{j}{label}',
      [(s * (x + d * a), r + b * d) for a, b in oval(7)],
      m['seal'],
      rotor,
      steps=96,
    )
  points = []
  faces = []

  def edge(row):
    n = len(points)
    points.extend([(x, r * cos(a), r * sin(a)) for x, r, a in row])
    for k in range(n, n + len(row) - 2, 2):
      faces.append((k, k + 1, k + 3, k + 2))

  for i in range(59):
    t = tau * i / 59
    for side in (-1, 1):
      edge(
        [
          (x * side, r, t + side * o + w)
          for x, r, o in (
            (0.062, 0.3302, 0),
            (0.074, 0.32935, 0.018),
            (0.082, 0.32834, 0.025),
            (0.091, 0.32226, 0.033),
            (0.096, 0.31531, 0.035),
            (0.099, 0.307, 0.036),
          )
          for w in (0, 0.007 * side)
        ]
      )
      if i % 3 != 0:
        edge(
          [
            (x * side, r, t + side * o + w)
            for x, r, o in (
              (0.025, 0.33013, -0.013),
              (0.035, 0.33014, 0.005),
              (0.05, 0.33013, 0.012),
            )
            for w in (0, 0.004 * side)
          ]
        )
    if i % 4 < 3:
      edge(
        [
          (s * x, r, t + o + w)
          for x, r, o in ((0.1044, 0.265, 0), (0.10524, 0.274, -0.001), (0.1044, 0.282, 0.009))
          for w in (0.001 * s, 0.006 * s)
        ]
      )
  # The two shoulders run opposite ways. Keep the dark kerfs visible from above.
  mesh('ShoulderKerfs' + label, points, faces, m['gasket'], rotor)


def wheel(steer, rotor, label, s, front, m):
  def ring(name, section, mat, n=72, p=rotor):
    return lathe(name + label, [(s * x, r) for x, r in section], m[mat], p, steps=n)

  ring(
    'Barrel',
    [
      (-0.088, 0.204),
      (-0.093, 0.224),
      (-0.093, 0.231),
      (-0.085, 0.234),
      (-0.074, 0.222),
      (0.07, 0.222),
      (0.091, 0.238),
      (0.1, 0.236),
      (0.1, 0.224),
      (0.081, 0.211),
      (0.03, 0.205),
    ],
    'ebony',
    100,
  )
  ring(
    'DiamondLip',
    [(0.094, 0.226), (0.1, 0.223), (0.102, 0.224), (0.102, 0.231), (0.1, 0.235), (0.095, 0.236)],
    'cut',
    100,
  )
  ring(
    'Bell',
    [
      (0.01, 0.009),
      (0.01, 0.065),
      (0.037, 0.077),
      (0.048, 0.078),
      (0.059, 0.067),
      (0.076, 0.061),
      (0.079, 0.024),
    ],
    'dark',
  )
  rad = 0.17 if front else 0.155
  depth = 0.0305 if front else 0.0229
  for j, x in enumerate([0.036 - depth, 0.028]):
    ring(
      f'Disc{j}',
      [
        (x, 0.067),
        (x, rad - 0.001),
        (x + 0.001, rad),
        (x + 0.007, rad),
        (x + 0.008, rad - 0.002),
        (x + 0.008, 0.072),
      ],
      'disc',
      96,
    )
  ring(
    'VaneRoot',
    [(0.042 - depth, 0.074), (0.042 - depth, rad - 0.011), (0.032, rad - 0.011), (0.032, 0.074)],
    'copper',
  )
  ring(
    'Wear',
    [
      (0.0359, rad - 0.0021),
      (0.0366, rad - 0.0021),
      (0.0366, rad - 0.0012),
      (0.0357, rad - 0.0008),
    ],
    'rim',
  )
  for index in range(32):
    a = tau * index / 32
    block(
      f'Web{index}{label}',
      (s * (0.036 - depth / 2), (rad - 0.006) * cos(a), (rad - 0.006) * sin(a)),
      (depth - 0.012, 0.01, 0.004),
      m['pipe'],
      rotor,
      angles=(a, 0, 0),
    )
  # Inboard link and a rounded bridge. Both turn, neither follows the spokes.
  a0 = 1.47 if front else 1.87
  arc = 0.508 if front else 0.41
  closed(
    'Saddle' + label,
    [
      [
        (
          s * (0.016 + w * 0.045 * scale),
          (rad - 0.011 + y * 0.034 * scale) * cos(a0 + u * arc),
          (rad - 0.011 + y * 0.034 * scale) * sin(a0 + u * arc),
        )
        for w, y in oval(20, 0.414)
      ]
      for u, scale in (
        (-1, 0.6),
        (-0.89, 0.86),
        (-0.61, 1),
        (-0.4, 1),
        (0, 0.97),
        (0.4, 1),
        (0.61, 1),
        (0.89, 0.86),
        (1, 0.6),
      )
    ],
    m['gloss'],
    steer,
  )
  for j, d in enumerate([-0.31, 0.31]):
    a = a0 + d
    block(
      'Shoe' + str(j) + label,
      (s * 0.047, (rad - 0.021) * cos(a), (rad - 0.021) * sin(a)),
      (0.034, 0.057, 0.031),
      m['ebony'],
      steer,
      0.008,
      (a, 0, 0),
    )
  if front:
    for j, h in enumerate([0.028, 0.017]):
      block(
        f'Casting{j}{label}',
        (s * 0.061, (rad - 0.012) * cos(a0) + 0.007 - j * 0.014, (rad - 0.012) * sin(a0)),
        (0.002, 0.005, h),
        m['cut'],
        steer,
        0.0008,
        (0.2, 0, 0),
      )
  ring(
    'Rose',
    [
      (0.067, 0.011),
      (0.065, 0.049),
      (0.077, 0.061),
      (0.087, 0.056),
      (0.091, 0.039),
      (0.086, 0.03),
      (0.086, 0.01),
    ],
    'ebony',
  )
  ring(
    'Collar',
    [(0.087, 0.0295), (0.093, 0.03), (0.094, 0.027), (0.094, 0.024), (0.09, 0.024)],
    'cut',
    48,
  )
  ring(
    'Roundel',
    [(0.086, 0.0008), (0.086, 0.026), (0.094, 0.026), (0.096, 0.022), (0.097, 0.001)],
    'ebony',
    48,
  )
  # B33–35. The bolt sits in the stripe. It is not a sixth opening.
  for j in range(5):
    tag = str(j) + label
    a = tau * j / 5 + 0.354

    def point(x, r, b, a=a):
      return s * x, r * cos(a) - b * sin(a), r * sin(a) + b * cos(a)

    def spoke(name, stations, mat, tag=tag, point=point):
      closed(
        name + tag,
        [
          [point(x + dx * u, r, b + width * v) for u, v in oval(20, 0.30)]
          for r, x, dx, b, width in stations
        ],
        m[mat],
        rotor,
      )

    spoke(
      'Socket',
      [
        (0.024, 0.08, 0.009, 0, 0.021),
        (0.042, 0.08, 0.014, 0, 0.03),
        (0.066, 0.079, 0.018, 0, 0.034),
        (0.099, 0.079, 0.02, -0.001, 0.033),
        (0.166, 0.082, 0.019, -0.002, 0.035),
        (0.192, 0.083, 0.017, -0.002, 0.04),
        (0.21, 0.082, 0.017, 0, 0.052),
        (0.216, 0.082, 0.017, 0, 0.057),
      ],
      'ebony',
    )
    bright = [
      (0.027, 0.09, 0.002, 0, 0.01),
      (0.043, 0.094, 0.002, 0, 0.022),
      (0.057, 0.097, 0.002, 0, 0.027),
      (0.087, 0.1, 0.002, -0.001, 0.026),
      (0.169, 0.101, 0.002, -0.002, 0.028),
      (0.198, 0.1004, 0.002, -0.002, 0.031),
      (0.216, 0.1, 0.002, 0, 0.037),
      (0.222, 0.099, 0.002, 0, 0.041),
    ]
    spoke('Milled', bright, 'cut')
    spoke(
      'Keyway',
      [
        (0.049, 0.098, 0.002, 0, 0.008),
        (0.066, 0.1009, 0.001, 0, 0.007),
        (0.095, 0.1028, 0.001, -0.001, 0.005),
        (0.167, 0.1034, 0.001, -0.002, 0.006),
        (0.197, 0.1029, 0.001, -0.002, 0.006),
        (0.201, 0.1027, 0.001, -0.002, 0.004),
      ],
      'ebony',
    )
    for k, (x, r, finish, n) in enumerate(
      [(0.099, 0.016, 'gasket', 24), (0.101, 0.0124, 'rim', 24), (0.103, 0.0102, 'black', 6)]
    ):
      lathe(
        'Fastener' + str(k) + tag,
        [
          (s * dx, rr)
          for dx, rr in (
            (-0.006, 0.001),
            (-0.006, r),
            (0.001, r),
            (0.002, r - 0.001),
            (0.002, 0.001),
          )
        ],
        m[finish],
        rotor,
        center=point(x, 0.055, 0),
        steps=n,
      )
    block(
      'Eyelet' + tag,
      point(0.097, 0.017, 0),
      (0.002, 0.009, 0.0027),
      m['cut'],
      rotor,
      angles=(a, 0, 0),
    )
  block('Stem' + label, (s * 0.075, 0.207, 0.011), (0.015, 0.029, 0.012), m['seal'], rotor, 0.004)


def corners(spec, root, m):
  for wheel_spec in spec['wheels']:
    label = wheel_spec['label']
    steer = mount('Steer_' + label, wheel_spec['center'], root)
    rotor = mount('Spin_' + label, parent=steer)
    s = 1 if label[1] == 'R' else -1
    tyre(rotor, label, s, m)
    wheel(steer, rotor, label, s, label.startswith('F'), m)
