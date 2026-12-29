"""September sedan catalogue wheel. Five broad webs, ET53, 205/50 R16."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail

from .metal import press, steps


def polar(side, x, r, a):
  return (side * x, r * cos(a), r * sin(a))


def shoe(side, key, spin, m):
  # Two fine centre channels inside a pair of wide water grooves.
  half = [
    (0, 0.3057),
    (0.007, 0.3057),
    (0.008, 0.3016),
    (0.011, 0.3016),
    (0.012, 0.3057),
    (0.043, 0.3056),
    (0.045, 0.3053),
    (0.046, 0.2993),
    (0.051, 0.2993),
    (0.053, 0.3051),
    (0.073, 0.3044),
    (0.083, 0.3021),
    (0.091, 0.295),
    (0.095, 0.285),
    (0.099, 0.273),
    (0.1025, 0.249),
    (0.1021, 0.238),
    (0.1, 0.228),
    (0.097, 0.223),
    (0.094, 0.216),
    (0.092, 0.206),
    (0.089, 0.201),
    (0.08, 0.198),
  ]
  rubber = [(-x, r) for x, r in reversed(half[1:])] + half
  lathe('Tyre_' + key, rubber, m['tread'], spin, steps=104)
  roll = mount('Pattern' + key, parent=spin)
  for i, (h, r) in enumerate(
    [(0.1021, 0.248), (0.102, 0.245), (0.0998, 0.267), (0.0958, 0.282), (0.0954, 0.221)]
  ):
    lathe(
      'Letter edge' + key + str(i),
      [(side * (h + 0.0009 * cos(q)), r + 0.00089 * sin(q)) for q in steps(0, tau, 6)[:-1]],
      m['dot'],
      roll,
      steps=96,
    )
  for i in range(66):
    a = i * tau / 66
    for k, d in enumerate([-1, 1]):
      f = a + 0.032 * k
      stripe = [
        polar(d, w, r, f + b)
        for w, r, b in [(0.016, 0.3056, -0.046), (0.035, 0.3056, -0.031), (0.042, 0.3056, -0.029)]
      ]
      rail('Sipe' + key + str(k) + '_' + str(i), stripe, 0.00062, m['cord'], roll, steps=4)
      shoulder = [
        polar(d, w, r, f + b)
        for w, r, b in [
          (0.054, 0.305, -0.025),
          (0.074, 0.3046, -0.018),
          (0.082, 0.3023, -0.011),
          (0.09, 0.2964, 0.004),
          (0.094, 0.287, 0.009),
        ]
      ]
      rail('Shoulder' + key + str(k) + '_' + str(i), shoulder, 0.00121, m['seal'], roll, steps=5)


def spokes(side, key, spin, m):
  wheel = mount('Alloy' + key, parent=spin)
  barrel = [
    (-0.095, 0.196),
    (-0.096, 0.208),
    (-0.089, 0.211),
    (-0.085, 0.202),
    (-0.04, 0.202),
    (-0.014, 0.191),
    (0.019, 0.19),
    (0.033, 0.202),
    (0.084, 0.202),
    (0.089, 0.211),
    (0.092, 0.212),
    (0.096, 0.209),
    (0.096, 0.202),
    (0.092, 0.199),
    (0.078, 0.198),
    (0.074, 0.192),
    (0.045, 0.185),
    (0.034, 0.182),
    (-0.017, 0.182),
    (-0.046, 0.192),
  ]
  lathe('Barrel' + key, [(side * x, r) for x, r in barrel], m['dish'], wheel, steps=96)
  lathe(
    'Wheel flange' + key,
    [
      (side * x, r)
      for x, r in [
        (0.089, 0.211),
        (0.091, 0.213),
        (0.096, 0.212),
        (0.098, 0.209),
        (0.098, 0.203),
        (0.096, 0.199),
        (0.083, 0.196),
        (0.073, 0.187),
        (0.069, 0.186),
        (0.074, 0.2),
      ]
    ],
    m['gold'],
    wheel,
    steps=104,
  )
  lathe(
    'Boss' + key,
    [
      (side * x, r)
      for x, r in [
        (0.053, 0.026),
        (0.053, 0.072),
        (0.056, 0.079),
        (0.064, 0.084),
        (0.069, 0.081),
        (0.071, 0.065),
        (0.068, 0.035),
        (0.064, 0.025),
      ]
    ],
    m['die'],
    wheel,
  )
  for n in range(5):
    a = 0.022 + tau * n / 5
    name = key + str(n)
    rows = []
    # Split the web into a raised broad face and an inboard rib.
    for r, h, w, angle in [
      (0.065, 0.071, 0.042, 0),
      (0.079, 0.074, 0.04, 0.007),
      (0.102, 0.076, 0.034, 0.018),
      (0.142, 0.085, 0.027, 0.033),
      (0.172, 0.089, 0.031, 0.045),
      (0.188, 0.088, 0.043, 0.052),
      (0.198, 0.087, 0.044, 0.056),
    ]:
      rows.append(
        [
          polar(side, h + x, r, a + angle + u * w / r)
          for u, x in [
            (-1, -0.008),
            (-0.964, -0.004),
            (-0.87, -0.001),
            (-0.646, 0.0005),
            (0, 0.0015),
            (0.69, 0.0003),
            (0.92, -0.002),
            (0.981, -0.006),
            (0.994, -0.012),
            (0.94, -0.025),
            (0.714, -0.029),
            (-0.731, -0.029),
            (-0.938, -0.024),
          ]
        ]
      )
    press('Gold spoke' + name, rows, m['gold'], wheel)
    q = a + pi / 5
    anchor = polar(side, 0.064, 0.05, q)
    lathe(
      'Socket' + name,
      [
        (side * x, r)
        for x, r in [
          (-0.001, 0.006),
          (0.006, 0.006),
          (0.01, 0.01),
          (0.009, 0.014),
          (0.004, 0.015),
          (-0.002, 0.014),
        ]
      ],
      m['dish'],
      wheel,
      0,
      anchor,
      32,
    )
    lathe(
      'Recess' + name,
      [
        (side * x, r) for x, r in [(-0.001, 0.002), (0.004, 0.002), (0.008, 0.014), (-0.002, 0.013)]
      ],
      m['pit'],
      wheel,
      0,
      anchor,
      24,
    )
    lathe(
      'Lug' + name,
      [
        (side * x, r)
        for x, r in [(0.001, 0.001), (0.002, 0.011), (0.015, 0.011), (0.017, 0.009), (0.018, 0.001)]
      ],
      m['steel'],
      wheel,
      0,
      anchor,
      6,
    )
    lathe(
      'Collar' + name,
      [(side * x, r) for x, r in [(0.109, 0.007), (0.114, 0.007), (0.114, 0.01), (0.109, 0.01)]],
      m['crush'],
      wheel,
      0,
      polar(side, -0.04, 0.05, q),
      16,
    )
  lathe(
    'Cap rim' + key,
    [
      (side * x, r)
      for x, r in [(0.053, 0.024), (0.058, 0.03), (0.072, 0.03), (0.075, 0.028), (0.072, 0.025)]
    ],
    m['gold'],
    wheel,
  )
  lathe(
    'Hub cap' + key,
    [
      (side * x, r)
      for x, r in [(0.062, 0.001), (0.062, 0.026), (0.075, 0.026), (0.077, 0.021), (0.078, 0.001)]
    ],
    m['die'],
    wheel,
    steps=44,
  )
  block(
    'Stem' + key, polar(side, 0.086, 0.193, 0.678), (0.028, 0.012, 0.012), m['crush'], wheel, 0.004
  )


def brakes(s, key, steer, spin, m):
  front = key[0] == 'F'
  radius = 0.147 if front else 0.133
  hat = 0.077
  thick = 0.024 if front else 0.018

  def drum(name, points, mat, steps=76):
    return lathe(name + key, [(s * x, r) for x, r in points], m[mat], spin, steps=steps)

  drum(
    'Bell',
    [
      (0.005, 0.026),
      (0.005, 0.071),
      (0.013, 0.073),
      (0.035, 0.071),
      (0.052, 0.067),
      (0.053, 0.026),
    ],
    'iron',
  )
  drum(
    'Rotor',
    [
      (0.029 - thick, 0.073),
      (0.029 - thick, radius),
      (0.027 - thick / 2, radius),
      (0.028 - thick / 2, radius - 0.012),
      (0.032 - thick / 2, radius - 0.012),
      (0.033 - thick / 2, radius),
      (0.029, radius),
      (0.029, 0.074),
    ],
    'steel',
  )
  drum(
    'Pad track',
    [(0.029, hat), (0.029, radius - 0.004), (0.0297, radius - 0.005), (0.0297, hat + 0.002)],
    'disc',
  )
  for n in range(25):
    a = tau * n / 25
    block(
      'Vane' + key + str(n),
      polar(1, s * (0.029 - thick / 2), radius - 0.008, a),
      (0.007, 0.013, 0.003),
      m['iron'],
      spin,
      0.00095,
      (a, 0, 0),
    )
  y = radius - 0.02
  z = 1 if front else -1
  parts = mount('Caliper' + key, (s * 0.016, 0, z * y), steer)
  block(
    'Calliper body' + key,
    (0, 0.001, 0),
    (0.065, 0.119 if front else 0.101, 0.055),
    m['dark'],
    parts,
    0.021,
  )
  for n, t in enumerate([0.033, -0.033] if front else [0.0]):
    block(
      'Casting' + key + str(n), (s * 0.022, t, 0.0), (0.032, 0.053, 0.063), m['crush'], parts, 0.013
    )
  block(
    'Pad brace' + key,
    (s * 0.036, 0.0, 0.002),
    (0.011, 0.108 if front else 0.093, 0.014),
    m['iron'],
    parts,
    0.005,
  )
  block(
    'Polished rib' + key,
    (s * 0.042, 0.0, 0.006),
    (0.003, 0.083 if front else 0.047, 0.006),
    m['pike'],
    parts,
    0.001,
  )
  for j, h in enumerate([-0.046, 0.046]):
    block(
      'Retainer' + key + str(j),
      (s * 0.036, h, 0.017),
      (0.005, 0.009, 0.009),
      m['iron'],
      parts,
      0.002,
    )


def axles(spec, root, m):
  for station in spec['wheels']:
    key = station['label']
    side = 1 if key[1] == 'R' else -1
    steer = mount('Steer_' + key, station['center'], root)
    spin = mount('Spin_' + key, parent=steer)
    shoe(side, key, spin, m)
    spokes(side, key, spin, m)
    brakes(side, key, steer, spin, m)
