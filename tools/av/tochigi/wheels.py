"""Two distinct forged diameters, recessed centre plates and staggered contact patches."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, samples


def point(s, x, r, a):
  return s * x, r * cos(a), r * sin(a)


def rubber(label, spin, w, r, s, m):
  def shoulder(sign):
    return [
      (sign * w * t, r + v)
      for t, v in [
        (0.803, -0.003),
        (0.863, -0.007),
        (0.913, -0.016),
        (0.94, -0.023),
        (0.952, -0.032),
        (0.973, -0.042),
        (1, -0.061),
        (0.997, -0.069),
        (0.978, -0.078),
        (0.943, -0.086),
        (0.896, -0.094),
        (0.838, -0.101),
        (0.79, -0.106),
        (0.69, -0.12),
      ]
    ]

  tread = []
  for a in (-0.557, -0.156, 0.192, 0.585):
    tread.extend(
      (a * w + x, r - y)
      for x, y in [
        (-0.0048, 0.0004),
        (-0.004, 0.0013),
        (-0.0036, 0.006),
        (0.0036, 0.006),
        (0.004, 0.0013),
        (0.0048, 0.0004),
      ]
    )
  skin = (
    shoulder(-1)[::-1]
    + [(-0.74 * w, r - 0.001), (-0.66 * w, r)]
    + tread
    + [(0.664 * w, r), (0.731 * w, r - 0.0009)]
    + shoulder(1)
  )
  lathe('Tyre_' + label, skin, m['tread'], spin, steps=112)
  for i, (a, y, h) in enumerate(
    [(0.969, 0.041, 0.0014), (0.922, 0.089, 0.0012), (0.899, 0.094, 0.0022)]
  ):
    lathe(
      f'Bead{label}{i}',
      [
        (s * (w * a + u), r - y + v)
        for u, v in [(-0.003, -h), (0.002, -h), (0.0026, 0), (0.002, h), (-0.003, h)]
      ],
      m['seal'],
      spin,
      steps=96,
    )
  # The grooves meet the outer shoulder. Their cuts lean away from the
  # centreline on opposite sides and are staggered on the two shoulders.
  for j in range(68):
    for side in (-1, 1):
      angle = (j + 0.38 * side) * tau / 68
      section = [
        (0.62, 0.0008, 0),
        (0.75, 0.00075, 0.014),
        (0.81, 0.0027, 0.017),
        (0.871, 0.007, 0.019),
        (0.92, 0.016, 0.02),
        (0.942, 0.023, 0.026),
      ]
      rows = [
        [point(side, w * x, r - y + 0.00065, angle + v + d) for d in (-0.007, 0.007)]
        for x, y, v in section
      ]
      sheet(f'BlockCut{label}_{j}_{side}', rows, m['soot'], spin, flip=side < 0)
      lead = [(0.221, 0.041), (0.294, 0.024), (0.407, 0.008), (0.515, 0)]
      sheet(
        f'Sipe{label}_{j}_{side}',
        [
          [point(side, w * x, r + 0.00007, angle + v + d) for d in (-0.0045, 0.0045)]
          for x, v in lead
        ],
        m['seal'],
        spin,
        flip=side < 0,
      )
  for j in range(16):
    a = tau * (j + 0.21) / 16
    rail(
      f'Mould{label}{j}',
      [
        point(s, w * x, r - y, a)
        for x, y in [(0.992, 0.054), (1, 0.062), (0.995, 0.07), (0.978, 0.078)]
      ],
      0.00047,
      m['seal'],
      spin,
      steps=5,
    )
  for j, (c, mat) in enumerate([(0.78, 'marker'), (2.9, 'run')]):
    x, y, z = point(s, w * 0.975, r - 0.076, c)
    lathe(
      f'CheckDot{j}_{label}',
      [
        (s * a, b) for a, b in [(-0.003, 0.0006), (-0.002, 0.004), (0.002, 0.0037), (0.002, 0.0006)]
      ],
      m[mat],
      spin,
      center=(x, y, z),
      steps=12,
    )


def nave(label, s, spin, face, m):
  # A cap pierced at each stud. Four arcs connect a true round bore to
  # one sector of the disc, leaving a polished chamfer at each opening.
  lathe(
    'HubShadow' + label,
    [
      (s * (face + x), r)
      for x, r in [
        (-0.038, 0.005),
        (-0.038, 0.09),
        (-0.008, 0.09),
        (-0.008, 0.081),
        (-0.027, 0.081),
        (-0.027, 0.005),
      ]
    ],
    m['iron'],
    spin,
  )
  lathe(
    'HubCap' + label,
    [
      (s * (face + x), r)
      for x, r in [
        (-0.018, 0.0003),
        (-0.018, 0.031),
        (0.00064, 0.03005),
        (0.00064, 0.029),
        (0.00064, 0.002),
        (0.00064, 0.0003),
      ]
    ],
    m['lustre'],
    spin,
    steps=60,
  )
  arc = pi / 5
  for j in range(5):
    a = j * tau / 5
    outer = (
      [(r, -arc) for r in samples(0.03, 0.08, 6)[:-1]]
      + [(0.08, t) for t in samples(-arc, arc, 12)[:-1]]
      + [(r, arc) for r in samples(0.08, 0.03, 6)[:-1]]
      + [(0.03, t) for t in samples(arc, -arc, 12)[:-1]]
    )
    x, y, z = point(s, face, 0.05715, a)

    def hole(r, d, x=x, y=y, z=z, a=a):
      return [
        (
          x + s * d,
          y + r * cos(a + tau * k / 36 - 5 * pi / 6),
          z + r * sin(a + tau * k / 36 - 5 * pi / 6),
        )
        for k in range(36)
      ]

    sheet(
      f'StudSocket{label}{j}',
      [
        hole(0.0146, -0.025),
        hole(0.0146, -0.008),
        hole(0.0152, -0.0056),
        hole(0.0194, -0.0009),
        hole(0.0205, 0.0003),
        hole(0.021, 0.00065),
        hole(0.0214, 0.00065),
        [point(s, face + 0.00065, r, t + a) for r, t in outer],
      ],
      m['lustre'],
      spin,
      flip=s > 0,
      wrap=True,
    )
    lathe(
      f'Nut{label}{j}',
      [
        (s * d, r)
        for d, r in [
          (-0.027, 0.0002),
          (-0.027, 0.011),
          (-0.018, 0.011),
          (-0.016, 0.008),
          (-0.016, 0.0002),
        ]
      ],
      m['dark'],
      spin,
      center=(x, y, z),
      steps=6,
    )
  lathe(
    'CoverEdge' + label,
    [
      (s * (face + d), r)
      for d, r in [
        (-0.008, 0.079),
        (0.0006, 0.079),
        (0.0005, 0.080),
        (-0.0006, 0.081),
        (-0.008, 0.081),
      ]
    ],
    m['foil'],
    spin,
    steps=80,
  )
  for j, n in enumerate((-0.009, 0.009)):
    block(
      f'CapStroke{label}{j}',
      (s * (face + 0.0016), 0, n),
      (0.0016, 0.028, 0.0035),
      m['black'],
      spin,
      0.0006,
    )
  block(
    'CapSlash' + label,
    (s * (face + 0.0016), 0, 0),
    (0.0016, 0.026, 0.0034),
    m['black'],
    spin,
    0.0005,
    (0.664 * s, 0, 0),
  )


def forge(label, s, spin, w, r, m):
  face = w - 0.009

  def ring(name, pairs, material):
    lathe(name + label, [(s * (face + x), y) for x, y in pairs], material, spin, steps=100)

  ring(
    'RimBed',
    [
      (-1.76 * w, r + 0.009),
      (-1.86 * w, r + 0.012),
      (-1.86 * w, r + 0.002),
      (-1.81 * w, r - 0.004),
      (-0.074, r - 0.014),
      (-0.065, r - 0.014),
      (-0.056, r - 0.012),
      (-0.051, r - 0.009),
      (-0.05, r + 0.006),
    ],
    m['iron'],
  )
  ring(
    'TurnedRim',
    [
      (-0.059, r - 0.010),
      (-0.053, r - 0.013),
      (-0.028, r - 0.012),
      (-0.019, r - 0.009),
      (-0.013, r - 0.006),
      (-0.008, r - 0.003),
      (-0.006, r + 0.006),
      (-0.007, r + 0.012),
      (-0.018, r + 0.011),
      (-0.025, r + 0.001),
    ],
    m['lustre'],
  )
  ring(
    'LippedEdge',
    [
      (-0.016, r + 0.008),
      (-0.006, r + 0.004),
      (-0.003, r + 0.005),
      (-0.002, r + 0.01),
      (-0.005, r + 0.012),
      (-0.014, r + 0.013),
    ],
    m['foil'],
  )
  ring(
    'WebBase',
    [
      (-0.043, 0.081),
      (-0.002, 0.081),
      (-0.0008, 0.083),
      (0.001, 0.092),
      (-0.023, 0.092),
      (-0.037, 0.09),
    ],
    m['lustre'],
  )
  for j in range(5):
    a = tau * j / 5
    rows = []
    for rad, half, d in [
      (0.086, 0.626, -0.002),
      (0.089, 0.618, 0.0001),
      (0.091, 0.53, 0.0008),
      (0.095, 0.46, 0.0011),
      (0.102, 0.377, 0.0016),
      (0.116, 0.30, 0.0018),
      (0.137, 0.262, 0.0008),
      (r - 0.031, 0.241, -0.002),
      (r - 0.019, 0.24, -0.006),
      (r - 0.014, 0.26, -0.009),
      (r - 0.01, 0.304, -0.013),
      (r - 0.006, 0.413, -0.017),
    ]:
      # The rear spokes have a longer transition into the deeper barrel.
      profile = [
        (-1, -0.029),
        (-1, -0.017),
        (-0.99, -0.009),
        (-0.954, -0.004),
        (-0.9, -0.0018),
        (-0.74, 0),
        (-0.43, 0.0014),
        (0, 0.0017),
        (0.43, 0.0014),
        (0.74, 0),
        (0.9, -0.0018),
        (0.954, -0.004),
        (0.99, -0.009),
        (1, -0.017),
        (1, -0.029),
        (0.86, -0.033),
        (-0.86, -0.033),
      ]
      rows.append([point(s, face + d + v, rad, a + t * half) for t, v in profile])
    closed('Petal' + label + str(j), rows, m['lustre'], spin)
  nave(label, s, spin, face, m)
  valve = point(s, face - 0.027, r - 0.012, -pi / 5)
  rail(
    'Valve' + label, [valve, point(s, face - 0.002, r - 0.021, -pi / 5)], 0.0048, m['seal'], spin
  )


def rotor(label, s, steer, spin, m):
  base = mount('Rotor' + label, parent=spin)
  cal = mount('Carrier' + label, parent=steer)
  front = label[0] == 'F'
  offset = 0.035 if front else 0.044
  h = 0.141 if front else 0.14
  for j, t in enumerate((offset - 0.022, offset - 0.005)):
    lathe(
      f'Friction{label}{j}',
      [
        (s * (t + x), r)
        for x, r in [
          (-0.003, 0.082),
          (-0.003, h),
          (0.003, h),
          (0.003, h - 0.002),
          (0.003, 0.085),
          (0.003, 0.082),
        ]
      ],
      m['disc'],
      base,
    )
  lathe(
    'CentreBell' + label,
    [
      (s * d, r)
      for d, r in [
        (-0.018, 0.009),
        (-0.018, 0.084),
        (offset, 0.084),
        (offset + 0.008, 0.068),
        (offset + 0.01, 0.064),
        (offset + 0.01, 0.029),
        (offset + 0.004, 0.019),
        (offset + 0.004, 0.009),
      ]
    ],
    m['iron'],
    base,
  )
  for j in range(36):
    a = tau * j / 36
    block(
      f'Vent{label}{j}',
      point(s, offset - 0.013, 0.128, a),
      (0.014, 0.023, 0.004),
      m['iron'],
      base,
      angles=(a + 0.24, 0, 0),
    )
  zdir = 1 if front else -1
  for j, (d, hgt, z, size) in enumerate(
    ((0.018, 0.162, 0.127, 0.044), (0.019, 0.097, 0.141, 0.034), (0.04, 0.132, 0.115, 0.036))
  ):
    block('Piston' + label + str(j), (s * d, 0, zdir * z), (0.04, hgt, size), m['iron'], cal, 0.012)
  for j, ang in enumerate((-0.4, 0.4)):
    block(
      'Bridge' + label + str(j),
      (s * 0.016, 0.058 * (-1 + 2 * j), zdir * 0.121),
      (0.082, 0.029, 0.056),
      m['trim'],
      cal,
      0.006,
      (ang * zdir, 0, 0),
    )


def build(spec, root, m):
  for wheel in spec['wheels']:
    lab = wheel['label']
    s = -1 if lab[1] == 'L' else 1
    w = wheel['width'] * 0.5
    steer = mount('Steer_' + lab, wheel['center'], root)
    spin = mount('Spin_' + lab, parent=steer)
    rubber(lab, spin, w, wheel['radius'], s, m)
    rotor(lab, s, steer, spin, m)
    forge(lab, s, spin, w, (15 if lab[0] == 'F' else 16) * 0.0127, m)
