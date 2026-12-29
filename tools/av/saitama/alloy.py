"""CL9 five-arm 16 x 6.5 JJ. Rim to sidewall follows a 205/55 section."""

from math import cos, sin, tau

from kit import lathe, mesh, mount
from profiles import closed, oval, samples, stations


def tyre(w, spin, m):
  tag = w['label']
  shoulder = [
    (0.078, 0.34),
    (0.089, 0.3375),
    (0.098, 0.331),
    (0.102, 0.317),
    (0.105, 0.288),
    (0.104, 0.261),
    (0.1, 0.245),
    (0.094, 0.237),
    (0.093, 0.229),
    (0.087, 0.223),
    (0.078, 0.22),
  ]
  carcass = [(-x, r) for x, r in reversed(shoulder)]
  for x in (-0.059, -0.019, 0.019, 0.059):
    carcass.extend(
      (x + u, 0.34 - v)
      for u, v in [
        (-0.005, 0),
        (-0.004, 0.001),
        (-0.0033, 0.0078),
        (0.0033, 0.0078),
        (0.004, 0.001),
        (0.005, 0),
      ]
    )
  lathe('Tyre_' + tag, carcass + shoulder, m['tread'], spin, steps=128)
  s = -1 if tag[-1] == 'L' else 1
  for i, (x, r, b) in enumerate(
    [(0.102, 0.307, 0.001), (0.104, 0.261, 0.0013), (0.099, 0.245, 0.002), (0.093, 0.233, 0.0025)]
  ):
    lathe(
      f'RubberMould{tag}{i}',
      [(s * (x + a * b), r + b * t) for a, t in oval(10)],
      m['seal'],
      spin,
      steps=96,
    )
  # The shoulder cuts fade out before the circumferential ribs.
  points = []
  faces = []
  for j in range(66):
    a = tau * (j + (j % 3) * 0.08) / 66
    for direction in (-1, 1):
      start = len(points)
      for x, r, skew in [
        (0.064, 0.3402, 0.013),
        (0.078, 0.3402, 0.026),
        (0.0885, 0.33799, 0.027),
        (0.0977, 0.3312, 0.034),
      ]:
        for phi in (a + skew - 0.004, a + skew + 0.004):
          points.append((direction * x, r * cos(phi), r * sin(phi)))
      for k in range(3):
        i = start + k * 2
        face = (i, i + 1, i + 3, i + 2)
        faces.append(face if direction > 0 else face[::-1])
  mesh('ShoulderCuts' + tag, points, faces, m['liner'], spin)


# radius, metal face, back, chord half-width, i.e. a twisting, tapering blade
arm = stations(
  [
    (0.03, 0.069, 0.038, 0.016),
    (0.046, 0.069, 0.034, 0.014),
    (0.065, 0.074, 0.033, 0.024),
    (0.079, 0.081, 0.033, 0.034),
    (0.093, 0.085, 0.037, 0.035),
    (0.122, 0.091, 0.047, 0.032),
    (0.169, 0.094, 0.055, 0.027),
    (0.198, 0.089, 0.049, 0.029),
    (0.215, 0.079, 0.045, 0.034),
  ]
)


def casting(tag, j, side, spin, m):
  a = tau * j / 5 + 0.089

  def p(depth, r, k):
    return side * depth, r * cos(a) - k * sin(a), r * sin(a) + k * cos(a)

  rows = []
  for r in samples(0.03, 0.217, 29):
    face, back, w = arm(r)
    k = max(r - 0.069, 0) * 0.063
    tilt = (r - 0.041) * 0.043
    rows.append(
      [
        p((face + back) / 2 + u * (face - back) / 2 + tilt * v - 0.0017 * v * v, r, k + w * v)
        for u, v in oval(28, 0.36)
      ]
    )
  closed('Casting' + tag + str(j), rows, m['cast'], spin)
  # Each well sits between two roots, cut into the raised crown of the boss.
  b = a + tau / 10
  center = (0, 0.0609 * cos(b), 0.0609 * sin(b))

  def nut(name, section, mat, n=32):
    lathe(
      name + tag + str(j), [(x * side, r) for x, r in section], m[mat], spin, center=center, steps=n
    )

  nut(
    'Countersink',
    [
      (0.06, 0.012),
      (0.061, 0.022),
      (0.071, 0.021),
      (0.074, 0.0195),
      (0.0747, 0.017),
      (0.073, 0.016),
      (0.067, 0.014),
    ],
    'cast',
  )
  nut('Socket', [(0.061, 0.001), (0.062, 0.016), (0.068, 0.015), (0.068, 0.001)], 'rotor')
  nut(
    'Hex',
    [(0.067, 0.001), (0.067, 0.0108), (0.073, 0.0108), (0.075, 0.009), (0.075, 0.001)],
    'lip',
    6,
  )
  nut(
    'BoltCentre', [(0.074, 0.001), (0.074, 0.007), (0.0756, 0.006), (0.0756, 0.001)], 'graphite', 8
  )


def build(spec, root, m):
  for w in spec['wheels']:
    key = w['label']
    side = -1 if key[-1] == 'L' else 1
    front = key[0] == 'F'
    carrier = mount('Steer_' + key, w['center'], root)
    spin = mount('Spin_' + key, parent=carrier)
    tyre(w, spin, m)

    def turn(name, section, mat, n=96, *, key=key, side=side, spin=spin):
      lathe(name + key, [(x * side, r) for x, r in section], m[mat], spin, steps=n)

    turn(
      'DishedRim',
      [
        (-0.095, 0.222),
        (-0.093, 0.232),
        (-0.087, 0.233),
        (-0.084, 0.22),
        (-0.042, 0.217),
        (-0.021, 0.203),
        (0.012, 0.203),
        (0.023, 0.218),
        (0.086, 0.223),
        (0.091, 0.232),
        (0.095, 0.231),
        (0.096, 0.223),
        (0.092, 0.216),
        (0.081, 0.207),
        (0.032, 0.201),
        (0.012, 0.196),
        (-0.025, 0.196),
        (-0.056, 0.207),
        (-0.093, 0.209),
      ],
      'cast',
    )
    turn(
      'RolledEdge',
      [
        (0.094, 0.222),
        (0.094, 0.232),
        (0.096, 0.231),
        (0.0968, 0.228),
        (0.0967, 0.225),
        (0.096, 0.222),
      ],
      'lip',
    )
    turn(
      'Boss',
      [
        (0.017, 0.004),
        (0.017, 0.069),
        (0.038, 0.084),
        (0.052, 0.084),
        (0.063, 0.082),
        (0.067, 0.077),
        (0.067, 0.042),
        (0.072, 0.034),
        (0.072, 0.004),
      ],
      'cast',
    )
    turn('CentreLip', [(0.068, 0.028), (0.073, 0.035), (0.075, 0.0355), (0.075, 0.03)], 'rotor')
    turn(
      'CentreButton',
      [
        (0.073, 0.001),
        (0.073, 0.03),
        (0.076, 0.031),
        (0.077, 0.029),
        (0.078, 0.028),
        (0.078, 0.0014),
      ],
      'lip',
    )
    for j in range(5):
      casting(key, j, side, spin, m)
    a = -0.442
    lathe(
      'Valve' + key,
      [
        (side * x, r)
        for x, r in [
          (0.073, 0.002),
          (0.073, 0.006),
          (0.096, 0.005),
          (0.108, 0.004),
          (0.108, 0.0008),
        ]
      ],
      m['seal'],
      spin,
      center=(0, 0.207 * cos(a), 0.207 * sin(a)),
      steps=15,
    )
    # Rotors follow the rim ratio. The bridge follows steering only.
    r = 0.1615 if front else 0.14
    turn(
      'CarrierHat',
      [
        (-0.029, 0.001),
        (-0.029, 0.092),
        (0.002, 0.092),
        (0.002, 0.083),
        (0.021, 0.079),
        (0.023, 0.061),
        (0.023, 0.001),
      ],
      'rotor',
    )
    if front:
      turn(
        'InnerRing',
        [
          (-0.025, 0.087),
          (-0.025, 0.091),
          (-0.025, r - 0.003),
          (-0.025, r),
          (-0.017, r),
          (-0.017, 0.087),
        ],
        'graphite',
      )
      turn(
        'CoolingWeb',
        [(-0.017, 0.09), (-0.017, r - 0.009), (-0.005, r - 0.009), (-0.005, 0.09)],
        'rotor',
      )
    turn(
      'BrakeFace',
      [
        (-0.005 if front else -0.009, 0.086),
        (-0.005 if front else -0.009, r),
        (0.002, r),
        (0.003, r - 0.003),
        (0.003, r - 0.006),
        (0.003, 0.096),
        (0.003, 0.091),
        (0.003, 0.089),
      ],
      'disc',
    )
    angle = 0.39 if front else 2.83
    rows = []
    for a in samples(angle, angle + 0.795, 24):
      rows.append(
        [
          (
            side * (0.03 * x - 0.009),
            (r - 0.017 + 0.033 * u) * cos(a),
            (r - 0.017 + 0.033 * u) * sin(a),
          )
          for x, u in oval(20, 0.38)
        ]
      )
    closed('Caliper' + key, rows, m['graphite'], carrier)
    closed(
      'Bridge' + key,
      [
        [
          (
            side * (0.028 + 0.005 * x),
            (r - 0.018 + 0.022 * u) * cos(a),
            (r - 0.018 + 0.022 * u) * sin(a),
          )
          for x, u in oval(16, 0.35)
        ]
        for a in samples(angle + 0.125, angle + 0.67, 16)
      ],
      m['cast'],
      carrier,
    )
