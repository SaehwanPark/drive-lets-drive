"""Visible sump, shield and twin paths below the rear platform (B269, B279, B285, B288)."""

from kit import block, lathe, rail, sheet
from profiles import closed, oval, samples


def pan(p, m):
  # The front pan narrows for full lock, the rear for the exhaust banks.
  outlines = [
    (
      'Boot',
      [
        (-2.052, 0.373, 0.186),
        (-1.839, 0.523, 0.157),
        (-1.717, 0.47, 0.136),
        (-1.31, 0.469, 0.131),
        (-0.884, 0.47, 0.129),
      ],
    ),
    (
      'Belly',
      [
        (-0.886, 0.46, 0.129),
        (-0.829, 0.723, 0.129),
        (-0.631, 0.762, 0.132),
        (0.514, 0.744, 0.134),
        (0.815, 0.712, 0.139),
        (0.9, 0.5, 0.14),
      ],
    ),
    ('Gearbox', [(0.89, 0.5, 0.14), (1.173, 0.484, 0.141), (1.314, 0.396, 0.155)]),
  ]
  for tag, rows in outlines:
    closed(
      tag + 'Shield',
      [[(w * u, h + 0.047 + 0.047 * v, z) for u, v in oval(28, 0.327)] for z, w, h in rows],
      m['seat'],
      p,
    )
    z, w, h = rows[-1]
    block('Join' + tag, (0, h + 0.001, z - 0.014), (w * 1.8, 0.009, 0.022), m['jacket'], p, 0.004)
  for s, k in [(-1, 'L'), (1, 'R')]:
    block('SillRail' + k, (s * 0.681, 0.153, -0.017), (0.128, 0.085, 1.569), m['gasket'], p, 0.035)
    for n, z in enumerate([-0.637, 0.117, 0.694]):
      block(f'Skid{n}' + k, (s * 0.348, 0.13, z), (0.327, 0.031, 0.078), m['trim'], p, 0.015)
      for i, x in enumerate((0.218, 0.475)):
        lathe(
          f'Button{n}{i}' + k,
          [(0, 0.012), (0.007, 0.012), (0.007, 0.003), (0, 0.003)],
          m['rim'],
          p,
          axis=1,
          center=(x * s, 0.109, z),
          steps=10,
        )
    for rear, axis in [(False, -1.31), (True, 1.26)]:
      tag = ('Trailing' if rear else 'Lower') + k
      # Inboard forks end at a round ball joint behind the moving hub.
      end = 0.642 if rear else 0.589
      for j, d in enumerate([-0.172, 0.181]):
        rail(
          tag + str(j),
          [
            (s * 0.239, 0.179, axis + d),
            (s * 0.408, 0.181, axis + d * 0.687),
            (s * end, 0.211, axis),
          ],
          0.019,
          m['rim'],
          p,
        )
      rail(
        'Toe' + tag,
        [(s * 0.289, 0.249, axis - 0.164), (s * end, 0.269, axis - 0.063)],
        0.011,
        m['jacket'],
        p,
      )
      lathe(
        'Ball' + tag,
        [(-0.029, 0.026), (0.024, 0.029), (0.032, 0.019), (0.032, 0.004), (-0.029, 0.004)],
        m['seal'],
        p,
        axis=1,
        center=(s * end, 0.223, axis),
        steps=18,
      )
      if rear:
        lathe(
          'Output' + k,
          [
            (s * x, r)
            for x, r in [
              (0.076, 0.043),
              (0.191, 0.038),
              (0.206, 0.021),
              (0.58, 0.016),
              (0.629, 0.04),
              (0.694, 0.037),
              (0.694, 0.004),
              (0.076, 0.004),
            ]
          ],
          m['hat'],
          p,
          center=(0, 0.33, axis),
          steps=32,
        )

  block('Sump', (0, 0.269, 1.49), (0.405, 0.269, 0.487), m['rot'], p, 0.051)
  for i in range(12):
    block(
      'FinSump' + str(i),
      ((i - 5.5) * 0.029, 0.14, 1.505),
      (0.011, 0.033, 0.372),
      m['jacket'],
      p,
      0.005,
    )
  lathe(
    'TunnelEnd',
    [(0.946, 0.076), (1.21, 0.139), (1.282, 0.124), (1.282, 0.003), (0.946, 0.003)],
    m['rim'],
    p,
    axis=2,
    center=(0, 0.306, 0),
    steps=40,
  )
  block('Cradle', (0, 0.293, 1.621), (0.863, 0.213, 0.376), m['jacket'], p, 0.078)
  for i, (y, r) in enumerate([(0.274, 0.091), (0.431, 0.049)]):
    lathe(
      'Pulley' + str(i),
      [(-0.037, r), (0.031, r), (0.035, r - 0.009), (0.035, 0.018), (-0.037, 0.018)],
      m['seal'],
      p,
      axis=2,
      center=(0, y, 1.819),
      steps=40,
    )
  rail(
    'CrossBrace',
    [
      (-0.53, 0.276, 1.829),
      (-0.274, 0.202, 1.87),
      (0, 0.196, 1.894),
      (0.274, 0.202, 1.87),
      (0.53, 0.276, 1.829),
    ],
    0.0185,
    m['rim'],
    p,
  )


def exhaust(p, m):
  # Independent collectors and a common exterior heat shield. Tips on
  # the outer bend end earlier to follow the rounded edge of the car.
  casing = []
  for t, a in [
    (-0.396, 0.68),
    (-0.359, 0.947),
    (-0.306, 1),
    (0.307, 1),
    (0.359, 0.947),
    (0.396, 0.68),
  ]:
    casing.append([(t, 0.267 + 0.121 * a * u, 1.961 + 0.093 * a * v) for u, v in oval(24, 0.585)])
  closed('Baffle', casing, m['hat'], p)
  for s, k in [(-1, 'L'), (1, 'R')]:
    for i in range(3):
      z = 1.351 + i * 0.112 + 0.028 * s
      block(f'Head{i}' + k, (s * 0.284, 0.267, z), (0.219, 0.166, 0.106), m['jacket'], p, 0.028)
      rail(
        f'Primary{i}' + k,
        [
          (s * 0.328, 0.224, z),
          (s * 0.348, 0.151, z + 0.017),
          (s * 0.406, 0.145, z + 0.045),
          (s * 0.461, 0.17, 1.596 + 0.031 * i),
          (s * 0.461, 0.208, 1.69),
        ],
        0.0192,
        m['hat'],
        p,
      )
    for x in [0.094, 0.286]:
      rail(
        f'Clamp{x}' + k,
        [(s * x, 0.268 + 0.1225 * a, 1.961 + 0.095 * b) for a, b in oval(32, 0.585) + [(1, 0)]],
        0.004,
        m['rot'],
        p,
        steps=7,
      )
    closed(
      'RearBox' + k,
      [
        [(s * (0.477 + u * width), h + v * r, z) for u, v in oval(26, 0.733)]
        for z, width, h, r in [
          (1.645, 0.043, 0.251, 0.057),
          (1.69, 0.115, 0.269, 0.113),
          (1.897, 0.122, 0.282, 0.125),
          (1.948, 0.105, 0.267, 0.099),
        ]
      ],
      m['hat'],
      p,
    )
    rail(
      'Elbow' + k,
      [(s * 0.478, 0.259, 1.878), (s * 0.446, 0.217, 1.943), (s * 0.353, 0.224, 1.966)],
      0.032,
      m['rot'],
      p,
    )
    for i, (x, y, z) in enumerate([(0.429, 0.176, 2.092), (0.521, 0.174, 2.063)]):
      key = k + str(i)
      origin = (s * x, y, z)
      # Rolled lip, dark inner tube and re-entrant diaphragm.
      lathe(
        'RimEnd' + key,
        [
          (-0.116, 0.038),
          (-0.018, 0.04),
          (-0.004, 0.04),
          (-0.001, 0.0395),
          (0, 0.0379),
          (-0.001, 0.036),
          (-0.004, 0.0355),
          (-0.029, 0.035),
          (-0.116, 0.034),
        ],
        m['sleeve'],
        p,
        axis=2,
        center=origin,
        steps=52,
      )
      lathe(
        'Gas' + key,
        [
          (-0.118, 0.036),
          (-0.006, 0.0357),
          (-0.006, 0.034),
          (-0.023, 0.032),
          (-0.044, 0.031),
          (-0.053, 0.023),
          (-0.126, 0.021),
        ],
        m['jacket'],
        p,
        axis=2,
        center=origin,
        steps=44,
      )
      lathe(
        'Pipe' + key,
        [
          (-0.214, 0.029),
          (-0.048, 0.028),
          (-0.048, 0.022),
          (-0.096, 0.021),
          (-0.099, 0.001),
          (-0.201, 0.001),
        ],
        m['liner'],
        p,
        axis=2,
        center=origin,
        steps=32,
      )
    sheet(
      'WheelCover' + k,
      [
        [(s * x, y, z) for x, y in [(0.324, 0.22), (0.37, 0.371), (0.63, 0.41), (0.713, 0.221)]]
        for z in samples(1.677, 1.907, 6)
      ],
      m['liner'],
      p,
      flip=s < 0,
    )
