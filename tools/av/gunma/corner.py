"""VA tyre and the US 19-inch Y pattern, with front and rear brake assemblies."""

from math import cos, sin, tau

from kit import lathe, mesh, mount
from profiles import closed, oval

from .braking import braking


def contact(spin, label, m):
  shoulder = [
    (0.104, 0.246),
    (0.105, 0.262),
    (0.103, 0.287),
    (0.101, 0.304),
    (0.098, 0.321),
    (0.094, 0.331),
    (0.087, 0.3365),
    (0.077, 0.3392),
  ]
  crown = []
  for x in (-0.062, -0.022, 0.022, 0.062):
    crown.extend(
      [
        (x - 0.0048, 0.34),
        (x - 0.0036, 0.338),
        (x - 0.0032, 0.333),
        (x + 0.0032, 0.333),
        (x + 0.0036, 0.338),
        (x + 0.0048, 0.34),
      ]
    )
  lathe(
    'Tyre_' + label,
    [(-x, y) for x, y in shoulder] + crown + list(reversed(shoulder)),
    m['tread'],
    spin,
    steps=112,
  )
  # A broken rib outside the shoulder and a sweeping groove on each block.
  vertices = []
  faces = []
  for side in (-1, 1):
    for j in range(55):
      theta = tau * j / 55
      for n, shape in enumerate(
        (
          [
            (0.026, 0.3402, 0),
            (0.039, 0.3402, 0.007),
            (0.052, 0.3402, 0.026),
            (0.057, 0.3402, 0.027),
          ],
          [
            (0.067, 0.3401, 0.034),
            (0.079, 0.33937, 0.046),
            (0.088, 0.33666, 0.053),
            (0.095, 0.3304, 0.047),
            (0.099, 0.322, 0.041),
          ],
          [(0.001, 0.34014, 0.048), (0.017, 0.34014, 0.044)],
        )
      ):
        if n == 2 and side < 0:
          continue
        start = len(vertices)
        for i, (x, r, a) in enumerate(shape):
          for w in (-1, 1):
            t = theta + a + (0.026 if side < 0 else 0) + w * (0.0037 if n == 1 else 0.00188)
            vertices.append((side * x, r * cos(t), r * sin(t)))
          if i:
            k = start + 2 * i
            f = (k - 2, k - 1, k + 1, k)
            faces.append(f if side > 0 else f[::-1])
  mesh('Sipes' + label, vertices, faces, m['treadcut'], spin, smooth=True)


def alloy(spin, s, label, m):
  def ring(key, profile, mat, steps=96, center=(0, 0, 0)):
    lathe(key + label, [(s * x, r) for x, r in profile], m[mat], spin, steps=steps, center=center)

  ring('Bead', [(0.101, 0.304), (0.102, 0.304), (0.102, 0.307), (0.099, 0.307)], 'rubber')
  ring('RubStrip', [(0.103, 0.273), (0.1054, 0.273), (0.1054, 0.275), (0.103, 0.275)], 'treadcut')
  ring(
    'Lip',
    [(0.104, 0.247), (0.101, 0.25), (0.09, 0.25), (0.088, 0.241), (0.096, 0.237), (0.103, 0.239)],
    'machine',
  )
  ring(
    'Seat',
    [
      (-0.09, 0.247),
      (-0.093, 0.249),
      (-0.103, 0.249),
      (-0.103, 0.242),
      (-0.085, 0.232),
      (-0.045, 0.231),
      (-0.02, 0.225),
      (0.077, 0.228),
      (0.101, 0.237),
      (0.101, 0.242),
      (0.044, 0.235),
      (-0.035, 0.239),
    ],
    'barrel',
  )
  ring('Burnish', [(0.101, 0.243), (0.104, 0.245), (0.103, 0.246), (0.101, 0.246)], 'edge')
  ring(
    'Hub',
    [
      (0.035, 0.072),
      (0.049, 0.077),
      (0.06, 0.075),
      (0.071, 0.068),
      (0.074, 0.037),
      (0.078, 0.03),
      (0.073, 0.001),
      (0.041, 0.001),
    ],
    'machine',
  )
  ring('Seal', [(0.075, 0.032), (0.079, 0.031), (0.079, 0.028), (0.074, 0.029)], 'treadcut', 52)
  ring(
    'Centre',
    [(0.075, 0.030), (0.079, 0.028), (0.080, 0.024), (0.08, 0.001), (0.075, 0.001)],
    'machine',
    52,
  )
  ring(
    'Pin',
    [(0.078, 0.007), (0.098, 0.0062), (0.098, 0.0056), (0.087, 0.004)],
    'seal',
    12,
    center=(0, -0.228, 0.019),
  )
  for i in range(5):
    a = tau * i / 5 + 0.89
    loc = (0, 0.057 * cos(a), 0.057 * sin(a))
    ring(
      'Well' + str(i),
      [
        (0.061, 0.017),
        (0.074, 0.017),
        (0.076, 0.015),
        (0.071, 0.009),
        (0.072, 0.001),
        (0.061, 0.002),
      ],
      'treadcut',
      24,
      loc,
    )
    ring(
      'Lock' + str(i),
      [
        (0.071, 0.009),
        (0.076, 0.011),
        (0.083, 0.011),
        (0.086, 0.008),
        (0.085, 0.004),
        (0.075, 0.003),
      ],
      'salt',
      6,
      loc,
    )
  for i in range(10):
    a = tau * i / 10 + 0.89 + tau / 20
    tag = str(i) + label

    def prong(name, sections, a=a, tag=tag):
      closed(
        name + tag,
        [
          [
            (
              s * (x + depth * u),
              r * cos(a) - (swing + w * v) * sin(a),
              r * sin(a) + (swing + w * v) * cos(a),
            )
            for u, v in oval(16, 0.275)
          ]
          for r, x, depth, swing, w in sections
        ],
        m['machine'],
        spin,
      )

    # The fork starts well beyond the bolt circle. Its thin limb sits
    # slightly below the bent main limb at the fork root.
    d = -1 if i % 2 == 0 else 1
    prong(
      'Drive',
      [
        (0.036, 0.072, 0.007, -d * 0.003, 0.005),
        (0.055, 0.067, 0.014, -d * 0.004, 0.006),
        (0.071, 0.068, 0.014, -d * 0.004, 0.007),
        (0.088, 0.069, 0.015, -d * 0.002, 0.009),
        (0.108, 0.079, 0.015, d * 0.004, 0.012),
        (0.124, 0.082, 0.015, d * 0.006, 0.012),
        (0.151, 0.084, 0.016, d * 0.012, 0.012),
        (0.186, 0.084, 0.017, d * 0.021, 0.012),
        (0.224, 0.084, 0.018, d * 0.032, 0.012),
        (0.241, 0.085, 0.018, d * 0.037, 0.013),
      ],
    )
    prong(
      'Split',
      [
        (0.124, 0.083, 0.013, d * 0.008, 0.007),
        (0.142, 0.082, 0.016, -d * 0.002, 0.006),
        (0.187, 0.082, 0.016, -d * 0.013, 0.0048),
        (0.227, 0.082, 0.016, -d * 0.028, 0.0045),
        (0.243, 0.082, 0.017, -d * 0.035, 0.005),
      ],
    )


def wheels(spec, root, m):
  for item in spec['wheels']:
    label = item['label']
    steer = mount('Steer_' + label, item['center'], root)
    spin = mount('Spin_' + label, parent=steer)
    s = -1 if label[1] == 'L' else 1
    contact(spin, label, m)
    braking(steer, spin, s, label, m)
    alloy(spin, s, label, m)
