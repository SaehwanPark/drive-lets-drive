"""Longitudinal six, sequential turbines, tunnel, differential and a single exit."""

from math import cos, sin, tau

from kit import block, lathe, rail
from profiles import closed, oval


def power(frame, m):
  block('Crankcase', (0, 0.449, -1.261), (0.451, 0.441, 0.825), m['titanium'], frame, 0.051)
  block('Sump', (0, 0.258, -1.294), (0.427, 0.165, 0.656), m['temper'], frame, 0.039)
  block('HeadCasting', (0, 0.65, -1.249), (0.481, 0.122, 0.827), m['titanium'], frame, 0.032)
  block('CamChest', (0, 0.746, -1.249), (0.318, 0.102, 0.808), m['steel'], frame, 0.048)
  block('TimingCover', (0, 0.644, -1.662), (0.413, 0.216, 0.079), m['temper'], frame, 0.031)
  lathe(
    'Cap',
    [(0.788, 0.001), (0.791, 0.039), (0.811, 0.041), (0.815, 0.037), (0.815, 0.001)],
    m['seal'],
    frame,
    axis=1,
    center=(0.082, 0, -1.54),
    steps=24,
  )
  block('IntakeLog', (-0.323, 0.619, -1.222), (0.18, 0.164, 0.541), m['steel'], frame, 0.057)
  # The front and rear trios feed individual scrolls on the exhaust side.
  for i in range(6):
    z = -1.536 + i * 0.116
    tail = -1.407 if i < 3 else -1.061
    rail(
      'Runner' + str(i),
      [
        (-0.142, 0.639, z),
        (-0.215, 0.722, z),
        (-0.331, 0.72, z),
        (-0.357, 0.623, -1.222 + 0.78 * (z + 1.22)),
      ],
      0.028,
      m['pearl'],
      frame,
    )
    rail(
      'Primary' + str(i),
      [
        (0.206, 0.618, z),
        (0.261, 0.575, z),
        (0.309, 0.493, tail + 0.48 * (z - tail)),
        (0.354, 0.479, tail),
      ],
      0.024,
      m['steel'],
      frame,
    )
    block('Plug' + str(i), (0, 0.794, z), (0.071, 0.021, 0.079), m['temper'], frame, 0.009)
  for j, z in enumerate([-1.407, -1.061]):
    lathe(
      'Scroll' + str(j),
      [
        (-0.076, 0.053),
        (-0.056, 0.089),
        (-0.014, 0.111),
        (0.042, 0.109),
        (0.067, 0.061),
        (0.063, 0.023),
        (-0.053, 0.026),
      ],
      m['steel'],
      frame,
      axis=2,
      center=(0.344, 0.445, z),
      steps=38,
    )
    rail(
      'Dump' + str(j),
      [
        (0.349, 0.444, z),
        (0.346, 0.367, z + 0.119),
        (0.306, 0.263, z + 0.2),
        (0.224, 0.202, -0.685),
      ],
      0.036,
      m['titanium'],
      frame,
    )
  rail(
    'ChargePipe',
    [
      (0.394, 0.446, -1.106),
      (0.429, 0.584, -1.241),
      (0.414, 0.588, -1.674),
      (0.343, 0.5, -1.86),
      (0.349, 0.341, -2.08),
    ],
    0.04,
    m['rubber'],
    frame,
  )
  block('Radiator', (0, 0.528, -1.945), (0.799, 0.453, 0.058), m['gasket'], frame, 0.023)
  block('Firewall', (0, 0.569, -0.776), (1.274, 0.549, 0.1), m['temper'], frame, 0.022)


def drive(frame, m):
  for key, s in [('L', -1), ('R', 1)]:
    z = -1.42
    block(
      'ShockTower' + key,
      (s * 0.445, 0.662, -1.42),
      (0.113, 0.188, 0.187),
      m['temper'],
      frame,
      0.044,
    )
    block(
      'TowerBracket' + key, (s * 0.429, 0.624, 1.38), (0.174, 0.203, 0.218), m['seal'], frame, 0.04
    )
    block(
      'Spar' + key, (0.462 * s, 0.326, -1.389), (0.088, 0.159, 1.306), m['temper'], frame, 0.022
    )
    block('Pan' + key, (0.43 * s, 0.243, 0.068), (0.611, 0.064, 1.867), m['temper'], frame, 0.022)
    block(
      'HeelPatch' + key, (0.419 * s, 0.243, 1.162), (0.568, 0.064, 0.39), m['temper'], frame, 0.022
    )
    block(
      'RearLeg' + key, (0.524 * s, 0.313, 1.488), (0.157, 0.141, 1.324), m['temper'], frame, 0.017
    )
    for i in range(4):
      block(
        f'FloorBead{key}{i}',
        ((0.264 + 0.096 * i) * s, 0.205, 0.033),
        (0.032, 0.022, 1.491),
        m['seal'],
        frame,
        0.009,
      )
    for k, axis in [('F', z), ('R', 1.38)]:
      for j, (h, spread) in enumerate([(0.242, 0.202), (0.463, 0.147)]):
        rail(
          f'Wishbone{k}{key}{j}',
          [
            (s * 0.383, h, axis - spread),
            (s * 0.603, h + 0.02, axis - 0.048),
            (s * 0.663, h + 0.018, axis),
            (s * 0.603, h + 0.02, axis + 0.048),
            (s * 0.383, h, axis + spread),
          ],
          0.018,
          m['titanium'],
          frame,
        )
      rail(
        'Damper' + key + k,
        [(s * 0.576, 0.284, axis), (s * 0.447, 0.671, axis)],
        0.022,
        m['pin'],
        frame,
      )
      rail(
        'Coil' + key + k,
        [
          (
            s * (0.534 - 0.087 * i / 68) + 0.053 * cos(tau * i / 11),
            0.39 + 0.271 * i / 68,
            axis + 0.054 * sin(tau * i / 11),
          )
          for i in range(69)
        ],
        0.007,
        m['rubber'],
        frame,
        steps=7,
      )
    rail(
      'HalfShaft' + key,
      [(0.121 * s, 0.325, 1.38), (0.741 * s, 0.34, 1.38)],
      0.027,
      m['titanium'],
      frame,
    )
  lathe(
    'Gearcase',
    [
      (-0.919, 0.206),
      (-0.73, 0.206),
      (-0.504, 0.136),
      (-0.243, 0.099),
      (-0.181, 0.077),
      (-0.181, 0.007),
      (-0.918, 0.007),
    ],
    m['steel'],
    frame,
    axis=2,
    center=(0, 0.404, 0),
  )
  rail('Propeller', [(0, 0.345, -0.242), (0, 0.303, 1.3)], 0.046, m['titanium'], frame)
  block('Differential', (0, 0.321, 1.388), (0.365, 0.297, 0.372), m['titanium'], frame, 0.072)
  for j in range(8):
    block(
      'CoolingFin' + str(j),
      ((j - 3.5) * 0.031, 0.313, 1.57),
      (0.014, 0.188, 0.045),
      m['steel'],
      frame,
      0.005,
    )
  block('FuelTank', (0.156, 0.332, 1.865), (0.876, 0.271, 0.527), m['temper'], frame, 0.091)
  block('Tub', (0, 0.447, 1.833), (1.223, 0.289, 0.698), m['temper'], frame, 0.085)
  block('AftBeam', (0, 0.56, 2.011), (1.509, 0.181, 0.218), m['ash'], frame, 0.041)


def pipe(frame, m):
  rail(
    'Common',
    [
      (0.226, 0.202, -0.69),
      (0.192, 0.18, -0.512),
      (0.145, 0.174, -0.37),
      (0.143, 0.168, 0.282),
      (0.127, 0.177, 0.676),
      (0.059, 0.187, 0.873),
      (-0.251, 0.19, 1.051),
      (-0.347, 0.209, 1.187),
      (-0.365, 0.223, 1.447),
      (-0.477, 0.199, 1.571),
      (-0.544, 0.194, 1.698),
    ],
    0.039,
    m['steel'],
    frame,
    steps=24,
  )
  for i, z in enumerate([-0.379, 0.52]):
    lathe(
      'Cat' + str(i),
      [
        (z + k, r)
        for k, r in [
          (-0.142, 0.037),
          (-0.082, 0.069),
          (0.072, 0.069),
          (0.147, 0.037),
          (0.015, 0.034),
        ]
      ],
      m['titanium'],
      frame,
      axis=2,
      center=(0.144, 0.176, 0),
    )
  closed(
    'FinalBox',
    [
      [(x + 0.116 * w * u, y + 0.049 + 0.079 * w * v, z) for u, v in oval(38, 0.792)]
      for x, y, z, w in [
        (-0.481, 0.197, 1.584, 0.53),
        (-0.51, 0.204, 1.628, 0.94),
        (-0.514, 0.208, 1.657, 1),
        (-0.62, 0.206, 2.03, 1),
        (-0.636, 0.19, 2.057, 0.958),
        (-0.651, 0.183, 2.079, 0.606),
      ]
    ],
    m['aged'],
    frame,
  )
  for j, z in enumerate([1.712, 1.952]):
    rail(
      'Hanger' + str(j),
      [
        (-0.411, 0.39, z),
        (-0.401, 0.246, z),
        (-0.484, 0.176, z),
        (-0.632, 0.183, z),
        (-0.656, 0.267, z),
      ],
      0.008,
      m['aged'],
      frame,
    )
  # Position of the rolled lip is the audio outlet, not the rear apron.
  end = (-0.701, 0.193, 2.202)
  rail(
    'BentTail',
    [(-0.645, 0.228, 2.029), (-0.676, 0.204, 2.078), (-0.701, 0.193, 2.144)],
    0.049,
    m['aged'],
    frame,
    steps=36,
  )
  lathe(
    'SingleExit',
    [
      (-0.072, 0.049),
      (-0.026, 0.053),
      (-0.004, 0.053),
      (0, 0.051),
      (0, 0.047),
      (-0.004, 0.046),
      (-0.057, 0.045),
    ],
    m['steel'],
    frame,
    axis=2,
    center=end,
    steps=64,
  )
  lathe(
    'Lining',
    [
      (-0.086, 0.045),
      (-0.007, 0.047),
      (-0.005, 0.044),
      (-0.05, 0.04),
      (-0.057, 0.0001),
      (-0.08, 0.0001),
    ],
    m['ash'],
    frame,
    axis=2,
    center=end,
    steps=64,
  )


def build(frame, m):
  power(frame, m)
  drive(frame, m)
  pipe(frame, m)
