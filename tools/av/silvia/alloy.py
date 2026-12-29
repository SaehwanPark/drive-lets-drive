"""Sixteen-inch wheels. Each broad arm has a scooped centre and a rolled lip."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount
from profiles import closed


def casing(label, spin, s, width, r, m):
  section = [
    (-0.5, 0.746),
    (-0.494, 0.705),
    (-0.459, 0.679),
    (-0.395, 0.674),
    (-0.245, 0.678),
    (0.245, 0.678),
    (0.395, 0.674),
    (0.451, 0.676),
    (0.483, 0.697),
    (0.494, 0.742),
    (0.5, 0.787),
    (0.5, 0.826),
    (0.49, 0.876),
    (0.469, 0.913),
    (0.433, 0.957),
    (0.404, 0.98),
    (0.371, 0.995),
  ]
  for center in [0.268, 0.103, -0.079, -0.26]:
    section.extend(
      [
        (center + w, h)
        for w, h in [
          (0.024, 1),
          (0.017, 0.982),
          (0.012, 0.979),
          (-0.013, 0.979),
          (-0.02, 0.996),
          (-0.027, 1),
        ]
      ]
    )
  section.extend(
    [
      (-0.369, 0.995),
      (-0.402, 0.982),
      (-0.44, 0.951),
      (-0.478, 0.909),
      (-0.496, 0.848),
      (-0.5, 0.792),
    ]
  )
  lathe('Tyre_' + label, [(s * x * width, k * r) for x, k in section], m['tread'], spin, steps=112)
  for i, (x, y, h) in enumerate(
    [(0.1007, 0.237, 0.004), (0.1048, 0.256, 0.002), (0.1039, 0.282, 0.002), (0.1013, 0.292, 0.001)]
  ):
    lathe(
      f'Mould{label}{i}',
      [
        (s * (x + u), y + v * h)
        for u, v in [(-0.003, -1), (0.0002, -1), (0.001, 0), (0.0002, 1), (-0.003, 1)]
      ],
      m['dust'],
      spin,
    )
  # Raised lugs across the two shoulders and staggered central bands.
  pts = []
  faces = []
  for j in range(57):
    for band, g in enumerate([-1, 1]):
      for path in [
        [(0.026, 0.3299, 0), (0.048, 0.3299, 0.011), (0.056, 0.3299, 0.01)],
        [
          (0.06, 0.3299, 0.01),
          (0.076, 0.3287, 0.024),
          (0.086, 0.323, 0.026),
          (0.092, 0.316, 0.026),
          (0.099, 0.300, 0.017),
        ],
      ]:
        k = len(pts)
        for x, h, ang in path:
          for dt in [-0.0035, 0.0035]:
            a = (j + band * 0.46) * tau / 57 + ang + dt
            pts.append((g * x, h * cos(a), h * sin(a)))
        for i in range(len(path) - 1):
          q = k + 2 * i
          face = (q, q + 1, q + 3, q + 2)
          faces.append(face if g > 0 else face[::-1])
  mesh('Sipes' + label, pts, faces, m['shield'], spin)


def brake(label, pivot, spin, s, m):
  front = label[0] == 'F'
  radius = 0.148 if front else 0.137
  lathe(
    'Bell' + label,
    [
      (s * x, r)
      for x, r in [(-0.022, 0.007), (-0.024, 0.097), (0.034, 0.079), (0.043, 0.064), (0.043, 0.007)]
    ],
    m['oxide'],
    spin,
  )
  for index, center in enumerate([-0.008, 0.011] if front else [0.007]):
    lathe(
      f'Iron{label}{index}',
      [
        (s * (center + x), radius + d)
        for x, d in [(-0.004, -0.066), (-0.004, 0), (0.003, 0), (0.004, -0.003), (0.004, -0.061)]
      ],
      m['disc'],
      spin,
    )
  if front:
    lathe(
      'Vents' + label,
      [
        (s * x, radius + d)
        for x, d in [(-0.006, -0.054), (-0.006, -0.006), (0.008, -0.006), (0.008, -0.054)]
      ],
      m['oxide'],
      spin,
      steps=56,
    )
  for i, delta in enumerate([0.009, 0.022, 0.039]):
    r = radius - delta
    p = 0.0152 if front else 0.0113
    lathe(
      f'Burnish{label}{i}',
      [
        (s * x, h)
        for x, h in [(p - 0.0007, r - 0.001), (p, r), (p, r + 0.0009), (p - 0.0007, r + 0.001)]
      ],
      m['ash'],
      spin,
      steps=48,
    )
  z = radius - 0.014
  scale = 1 if front else 0.78
  block(
    'Clamp' + label,
    (0, 0.046, z),
    (0.084, 0.145 * scale, 0.056),
    m['oxide'],
    pivot,
    0.011,
    (-0.31, 0, 0),
  )
  for i in [-1, 1]:
    block(
      f'Bridge{label}{i}',
      (s * 0.038, 0.046 + i * 0.03 * scale, z - i * 0.01 * scale),
      (0.015, 0.046 * scale, 0.041),
      m['dark'],
      pivot,
      0.006,
      (-0.31, 0, 0),
    )


def build(spec, root, m):
  for w in spec['wheels']:
    label = w['label']
    s = 1 if label[1] == 'R' else -1
    steer = mount('Steer_' + label, w['center'], root)
    spin = mount('Spin_' + label, parent=steer)
    casing(label, spin, s, w['width'], w['radius'], m)
    brake(label, steer, spin, s, m)
    hoop = [
      (-0.098, 0.205),
      (-0.098, 0.221),
      (-0.089, 0.229),
      (0.083, 0.228),
      (0.091, 0.231),
      (0.098, 0.23),
      (0.099, 0.225),
      (0.098, 0.214),
      (0.094, 0.205),
      (0.082, 0.197),
      (0.061, 0.192),
      (0.03, 0.192),
      (0.008, 0.199),
    ]
    lathe('Hoop' + label, [(s * x, r) for x, r in hoop], m['shine'], spin)
    lathe(
      'Well' + label,
      [(s * x, r) for x, r in [(-0.095, 0.206), (0.002, 0.197), (0.004, 0.194), (-0.088, 0.199)]],
      m['rim'],
      spin,
    )
    lathe(
      'Bowl' + label,
      [
        (s * x, r)
        for x, r in [
          (0.026, 0.019),
          (0.031, 0.083),
          (0.047, 0.09),
          (0.057, 0.085),
          (0.061, 0.076),
          (0.061, 0.038),
          (0.059, 0.03),
          (0.056, 0.02),
        ]
      ],
      m['channel'],
      spin,
      steps=60,
    )
    for j in range(5):
      a = (j + 0.5) * tau / 5

      def axis(depth, radius, tangent=0, angle=a, s=s):
        return (
          s * depth,
          radius * cos(angle) - tangent * sin(angle),
          radius * sin(angle) + tangent * cos(angle),
        )

      ribs = []
      for r, breadth, x, hollow in [
        (0.059, 0.037, 0.059, 0.001),
        (0.078, 0.049, 0.063, 0.001),
        (0.094, 0.042, 0.069, 0.001),
        (0.117, 0.038, 0.08, 0.004),
        (0.156, 0.04, 0.094, 0.009),
        (0.188, 0.047, 0.098, 0.011),
        (0.208, 0.061, 0.098, 0.007),
        (0.219, 0.069, 0.097, 0.001),
      ]:
        cross = [
          (-0.77, -0.035),
          (-0.99, -0.028),
          (-1, -0.009),
          (-0.94, -0.003),
          (-0.82, 0),
          (-0.57, 0),
          (-0.36, -0.55 * hollow),
          (0, -hollow),
          (0.36, -0.55 * hollow),
          (0.57, 0),
          (0.82, 0),
          (0.94, -0.003),
          (1, -0.009),
          (0.99, -0.028),
          (0.77, -0.035),
        ]
        ribs.append([axis(x + d, r, u * breadth) for u, d in cross])
      closed(f'Petal{label}{j}', ribs, m['shine'], spin)
      pos = axis(0, 0.059, angle=j * tau / 5)
      for part, shape, mat, n in [
        (
          'Socket',
          [(0.057, 0.001), (0.057, 0.023), (0.062, 0.022), (0.064, 0.0195), (0.064, 0.001)],
          'shield',
          24,
        ),
        (
          'Ferrule',
          [(0.06, 0.013), (0.06, 0.02), (0.064, 0.019), (0.0647, 0.016), (0.064, 0.013)],
          'rim',
          24,
        ),
        (
          'Stud',
          [(0.062, 0.001), (0.062, 0.011), (0.069, 0.011), (0.072, 0.009), (0.072, 0.001)],
          'ash',
          6,
        ),
      ]:
        lathe(
          f'{part}{label}{j}', [(s * x, r) for x, r in shape], m[mat], spin, center=pos, steps=n
        )
    for part, shape, mat in [
      (
        'Centre',
        [(0.052, 0.001), (0.052, 0.03), (0.062, 0.031), (0.067, 0.027), (0.067, 0.001)],
        'ash',
      ),
      ('Medallion', [(0.065, 0.013), (0.065, 0.023), (0.069, 0.023), (0.069, 0.016)], 'shine'),
    ]:
      lathe(part + label, [(s * x, r) for x, r in shape], m[mat], spin, steps=32)
    block('Valve' + label, (s * 0.082, 0.174, 0.083), (0.032, 0.012, 0.012), m['seal'], spin, 0.004)
