"""Lower strut towers, transaxle, rear coupling and the two double-ended branches."""

from math import cos, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples


def tunnel(p, m):
  block('Subfloor', (0, 0.189, -0.03), (1.359, 0.09, 1.782), m['liner'], p, 0.034)
  block('ToeBoard', (0, 0.568, -0.811), (1.32, 0.657, 0.104), m['liner'], p, 0.038, (-0.184, 0, 0))
  block('FrontUndertray', (0, 0.179, -1.432), (0.928, 0.057, 1.251), m['gasket'], p, 0.016)
  # The ends sweep back inside the two short outer intakes.
  closed(
    'UnderLip',
    [
      [(w * u, 0.195 + 0.022 * v, z) for u, v in oval(32, 0.293)]
      for z, w in (
        (-2.071, 0.292),
        (-2.018, 0.513),
        (-1.967, 0.652),
        (-1.856, 0.764),
        (-1.75, 0.751),
      )
    ],
    m['ebony'],
    p,
  )
  block('SpareWell', (0, 0.335, 1.485), (1.257, 0.172, 1.229), m['seal'], p, 0.043)
  block('PanelReturn', (0, 0.375, 1.963), (1.5, 0.142, 0.177), m['liner'], p, 0.037)
  for sign, k in [(-1, 'L'), (1, 'R')]:
    block('Longeron' + k, (sign * 0.49, 0.173, -0.005), (0.122, 0.067, 1.758), m['seal'], p, 0.025)
    rail(
      'HardLine' + k,
      [
        (sign * x, y, z)
        for x, y, z in (
          (0.358, 0.278, -1.033),
          (0.354, 0.143, -0.723),
          (0.359, 0.137, 0.667),
          (0.316, 0.195, 0.87),
          (0.336, 0.195, 1.13),
        )
      ],
      0.006,
      m['pipe'],
      p,
    )
    for j in range(3):
      block(
        f'Stiffener{j}' + k,
        (sign * (0.587 - 0.099 * j), 0.193, -0.022),
        (0.021, 0.038, 1.678),
        m['black'],
        p,
        0.006,
      )
    block('Tank' + k, (sign * 0.369, 0.219, 0.717), (0.422, 0.154, 0.424), m['gasket'], p, 0.039)
    # Carriers end inboard of the swept rubber and travel with the coach.
    for i, z in enumerate([-1.34, 1.28]):
      tag = ('Front' if i == 0 else 'Rear') + k
      rail(
        'Shaft' + tag,
        [(sign * 0.015, 0.272, z), (sign * 0.496, 0.298, z), (sign * 0.779, 0.329, z)],
        0.026,
        m['pipe'],
        p,
      )
      for j in range(4):
        lathe(
          'Boot' + str(j) + tag,
          [(sign * x, r) for x, r in ((-0.014, 0.017), (0, 0.047 + 0.003 * j), (0.012, 0.021))],
          m['gasket'],
          p,
          0,
          (sign * (0.62 + 0.024 * j), 0.31, z),
          24,
        )
      rail(
        'RadiusRod' + tag,
        [
          (sign * 0.364, 0.199, z - 0.235),
          (sign * 0.576, 0.21, z - 0.079),
          (sign * 0.716, 0.225, z),
          (sign * 0.402, 0.21, z + (0.211 if i else 0.102)),
        ],
        0.024,
        m['dark'],
        p,
      )
      u = 0.458 if i == 0 else 0.575
      rail(
        'Spring' + tag,
        [
          (sign * (u + 0.048 * cos(t)), 0.275 + 0.011 * t, z + 0.053 * sin(t))
          for t in samples(0, tau * 5.75, 97)
        ],
        0.008,
        m['seal'],
        p,
        steps=8,
      )
      rail('Damper' + tag, [(sign * u, 0.19, z), (sign * u, 0.641, z - 0.021)], 0.023, m['rim'], p)
      block('Boss' + tag, (sign * u, 0.465, z), (0.041, 0.45, 0.045), m['dark'], p, 0.012)
    block('Rail' + k, (sign * 0.72, 0.252, -0.117), (0.131, 0.042, 1.597), m['black'], p, 0.011)
  rail(
    'Prop',
    [(0, 0.212, -1.39), (0, 0.18, -0.895), (0, 0.18, 0.851), (0, 0.212, 1.276)],
    0.041,
    m['pipe'],
    p,
  )
  closed(
    'Coupling',
    [
      [(r * u, 0.234 + h * v, z) for u, v in oval(26, 0.7)]
      for z, r, h in (
        (0.914, 0.068, 0.062),
        (1.027, 0.071, 0.064),
        (1.088, 0.114, 0.095),
        (1.223, 0.156, 0.111),
        (1.378, 0.163, 0.118),
        (1.412, 0.136, 0.082),
      )
    ],
    m['pipe'],
    p,
  )
  for j in range(7):
    block(
      'RearRib' + str(j), ((j - 3) * 0.031, 0.14, 1.24), (0.014, 0.031, 0.245), m['rim'], p, 0.006
    )


def transverse(p, m):
  block('Block', (0, 0.438, -1.336), (0.805, 0.487, 0.497), m['dark'], p, 0.077)
  block('Head', (0, 0.658, -1.314), (0.558, 0.189, 0.292), m['can'], p, 0.041)
  block('Plenum', (0, 0.736, -1.279), (0.466, 0.103, 0.361), m['gasket'], p, 0.043)
  for j in range(4):
    x = (j - 1.5) * 0.096
    rail(
      'Runner' + str(j),
      [(x, 0.696, -1.386), (x, 0.639, -1.493), (x, 0.545, -1.55), (x, 0.481, -1.512)],
      0.036,
      m['seal'],
      p,
    )
    block('Coil' + str(j), (x, 0.779, -1.283), (0.062, 0.031, 0.121), m['seal'], p, 0.013)
  block('AirBox', (-0.328, 0.647, -1.574), (0.253, 0.224, 0.348), m['seat'], p, 0.028)
  rail(
    'Inlet',
    [
      (-0.363, 0.697, -1.445),
      (-0.31, 0.719, -1.253),
      (-0.221, 0.662, -1.083),
      (0.101, 0.592, -1.055),
    ],
    0.048,
    m['gasket'],
    p,
  )
  lathe(
    'Turbine',
    [(-0.058, 0.018), (-0.059, 0.086), (-0.018, 0.108), (0.049, 0.089), (0.058, 0.04)],
    m['can'],
    p,
    0,
    (0.049, 0.55, -1.074),
    42,
  )
  block('ChargeCooler', (0, 0.472, -1.915), (1.21, 0.396, 0.082), m['dark'], p, 0.021)
  for j in range(18):
    block('Fin' + str(j), (0, 0.284 + 0.021 * j, -1.96), (1.157, 0.007, 0.027), m['rim'], p, 0.002)
  block('Battery', (-0.401, 0.573, -1.153), (0.217, 0.198, 0.244), m['liner'], p, 0.024)
  block('ExpansionBottle', (0.382, 0.657, -1.139), (0.153, 0.156, 0.179), m['reflector'], p, 0.055)

  block('AirFilterLid', (-0.328, 0.762, -1.574), (0.26, 0.023, 0.335), m['seal'], p, 0.009)
  for j in range(4):
    block(
      'FilterRib' + str(j),
      (-0.381, 0.777, -1.695 + 0.066 * j),
      (0.123, 0.011, 0.013),
      m['trim'],
      p,
      0.004,
    )
  for j in range(7):
    block(
      'AirClip' + str(j),
      (-0.301, 0.666, -1.705 + 0.042 * j),
      (0.321, 0.008, 0.012),
      m['gasket'],
      p,
      0.003,
    )
  closed(
    'EA888',
    [
      [(0.039 + x * w, y, z0 + z * d) for x, z in oval(26, 0.28)]
      for y, w, d, z0 in (
        (0.752, 0.232, 0.175, -1.285),
        (0.785, 0.248, 0.176, -1.282),
        (0.809, 0.222, 0.146, -1.263),
        (0.81, 0.216, 0.146, -1.259),
      )
    ],
    m['seat'],
    p,
  )
  block('Stamp', (0, 0.811, -1.28), (0.171, 0.005, 0.084), m['gasket'], p, 0.002)
  for j in range(7):
    block(
      'CoverRib' + str(j),
      (-0.138, 0.811, -1.206 - 0.021 * j),
      (0.064, 0.009, 0.006),
      m['seal'],
      p,
      0.002,
    )
  lathe(
    'FillCap',
    [(0.001, 0.002), (0.001, 0.047), (0.024, 0.044), (0.025, 0.004)],
    m['gasket'],
    p,
    1,
    (0.382, 0.732, -1.125),
    32,
  )
  lathe(
    'Handle',
    [(-0.004, 0.016), (-0.003, 0.022), (0.006, 0.022), (0.006, 0.016)],
    m['pin'],
    p,
    2,
    (0.307, 0.743, -1.423),
    24,
  )
  block('Bottle', (0.388, 0.631, -1.576), (0.098, 0.212, 0.22), m['reflector'], p, 0.033)
  block('Cap', (0.386, 0.741, -1.574), (0.081, 0.014, 0.086), m['blue'], p, 0.006)
  rail(
    'Coolant',
    [
      (0.378, 0.686, -1.139),
      (0.423, 0.755, -1.202),
      (0.418, 0.744, -1.37),
      (0.287, 0.635, -1.54),
      (0.064, 0.659, -1.575),
      (0.031, 0.604, -1.733),
      (0.031, 0.57, -1.888),
    ],
    0.018,
    m['seal'],
    p,
  )
  rail(
    'Hose',
    [
      (0.387, 0.657, -1.175),
      (0.317, 0.665, -1.055),
      (0.226, 0.711, -1.021),
      (-0.081, 0.687, -1.036),
    ],
    0.014,
    m['can'],
    p,
  )
  block('Cradle', (0, 0.686, -1.807), (1.13, 0.04, 0.129), m['seal'], p, 0.012)
  for j in (-1, 1):
    block('Data' + str(j), (0.186 * j, 0.71, -1.799), (0.228, 0.009, 0.079), m['can'], p, 0.004)
    for z in range(4):
      block(
        'Punch' + str(j) + str(z),
        (0.176 * j, 0.716, -1.819 + 0.013 * z),
        (0.178, 0.004, 0.005),
        m['trim'],
        p,
      )


def exhaust(p, m):
  rail(
    'Primary',
    [
      (0.009, 0.542, -1.039),
      (-0.096, 0.425, -1.034),
      (-0.118, 0.23, -1.021),
      (-0.128, 0.178, -0.875),
      (-0.137, 0.158, 0.545),
      (-0.182, 0.164, 0.768),
      (-0.213, 0.173, 1.156),
      (-0.211, 0.19, 1.357),
      (-0.129, 0.198, 1.548),
    ],
    0.037,
    m['pipe'],
    p,
    steps=16,
  )
  closed(
    'Resonator',
    [
      [(-0.137 + u * w, 0.162 + v * h, z) for u, v in oval(24, 0.748)]
      for z, w, h in (
        (-0.727, 0.041, 0.04),
        (-0.67, 0.068, 0.054),
        (-0.62, 0.07, 0.056),
        (-0.27, 0.07, 0.056),
        (-0.201, 0.042, 0.039),
      )
    ],
    m['can'],
    p,
  )
  closed(
    'RearCan',
    [
      [(x, 0.217 + 0.081 * sc * u, 1.686 + 0.144 * sc * v) for u, v in oval(24, 0.693)]
      for x, sc in [
        (-0.515, 0.401),
        (-0.472, 0.891),
        (-0.339, 1),
        (0.341, 1),
        (0.47, 0.89),
        (0.519, 0.435),
      ]
    ],
    m['pipe'],
    p,
  )
  for s, k in ((-1, 'L'), (1, 'R')):
    block('Strap' + k, (s * 0.317, 0.136, 1.69), (0.028, 0.018, 0.176), m['rim'], p, 0.005)
    rail(
      'Branch' + k,
      [(s * 0.431, 0.224, 1.711), (s * 0.524, 0.181, 1.786), (s * 0.56, 0.177, 1.892)],
      0.039,
      m['pipe'],
      p,
      steps=16,
    )
    for j, x in enumerate((0.51, 0.65)):
      tag = str(j) + k
      rail(
        'Feed' + tag,
        [(s * 0.56, 0.177, 1.86), (s * x, 0.182, 1.928), (s * x, 0.179, 2.048)],
        0.035,
        m['pipe'],
        p,
        steps=18,
      )
      tip = 2.139 - 0.034 * j

      def ring(y, w, z, s=s, x=x, tip=tip):
        return [
          (s * (x + u * w), 0.189 + y * v, tip + z + 0.009 * v - 0.006 * u) for u, v in oval(44)
        ]

      rows = [
        ring(y, w, z)
        for y, w, z in (
          (0.036, 0.04, -0.15),
          (0.038, 0.054, -0.098),
          (0.039, 0.06, -0.071),
          (0.04, 0.061, -0.014),
          (0.04, 0.061, -0.004),
          (0.039, 0.06, 0),
          (0.037, 0.055, -0.001),
          (0.036, 0.054, -0.009),
        )
      ]
      sheet('Rolled' + tag, rows, m['foil'], p, wrap=True, flip=s < 0)
      sheet(
        'Soot' + tag,
        [
          rows[-1],
          ring(0.034, 0.053, -0.064),
          ring(0.029, 0.033, -0.082),
          ring(0.001, 0.001, -0.094),
        ],
        m['gasket'],
        p,
        wrap=True,
        flip=s < 0,
      )


def chassis(coach, m):
  p = mount('Carrier', parent=coach)
  tunnel(p, m)
  engine = mount('PowerPack', parent=p)
  transverse(engine, m)
  exhaust(p, m)
