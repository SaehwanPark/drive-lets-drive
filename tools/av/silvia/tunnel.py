"""A short six-speed lever between the sloping radio and twin cup wells."""

from math import pi, sin, tau

from kit import block, lathe, mount, rail
from profiles import closed, oval
from stencil import Ink


def base(room, m):
  # The shifter surround follows the two upsweeps of the centre trim.
  closed(
    'Saddle',
    [
      [
        ((0.104 + 0.014 * v) * u, 0.312 + (h - 0.312) * (0.5 + 0.5 * v), z)
        for u, v in oval(32, 0.25)
      ]
      for z, h in [
        (-0.475, 0.658),
        (-0.313, 0.479),
        (-0.237, 0.457),
        (0.012, 0.443),
        (0.139, 0.423),
        (0.397, 0.418),
        (0.601, 0.391),
      ]
    ],
    m['grain'],
    room,
  )
  closed(
    'TitaniumApron',
    [
      [(u * w, y, v * d + z) for u, v in oval(32, 0.317)]
      for y, w, d, z in [
        (0.427, 0.102, 0.222, -0.083),
        (0.441, 0.109, 0.217, -0.087),
        (0.448, 0.098, 0.216, -0.083),
      ]
    ],
    m['alloy'],
    room,
  )
  block(
    'LeatherArmrest',
    (0, 0.455, 0.515),
    (0.227, 0.126, 0.277),
    m['hide'],
    room,
    0.038,
    (-0.056, 0, 0),
  )
  rail(
    'LidStitch',
    [(u * 0.097, 0.516, 0.513 + v * 0.121) for u, v in oval(44, 0.33)],
    0.0018,
    m['thread'],
    room,
  )
  for i, z in enumerate([0.246, 0.324]):
    lathe(
      'Cup' + str(i),
      [
        (0.399, 0.001),
        (0.395, 0.044),
        (0.427, 0.043),
        (0.431, 0.039),
        (0.427, 0.035),
        (0.424, 0.001),
      ],
      m['gasket'],
      room,
      axis=1,
      center=(0, 0, z),
      steps=36,
    )
  block('Ashtray', (0, 0.436, 0.159), (0.183, 0.013, 0.068), m['trim'], room, 0.006)
  block('TrayCatch', (0, 0.443, 0.182), (0.044, 0.003, 0.014), m['gasket'], room, 0.001)
  closed(
    'Handbrake',
    [
      [(-0.117 + u * w, y + v * h, z) for u, v in oval(24, 0.629)]
      for z, y, w, h in [
        (0.022, 0.546, 0.013, 0.014),
        (0.034, 0.545, 0.017, 0.017),
        (0.162, 0.501, 0.021, 0.019),
        (0.201, 0.468, 0.026, 0.033),
        (0.232, 0.437, 0.028, 0.058),
        (0.29, 0.395, 0.022, 0.031),
      ]
    ],
    m['hide'],
    room,
  )
  lathe(
    'Pawl',
    [(-0.012, 0.001), (-0.012, 0.006), (-0.007, 0.009), (0.007, 0.009), (0.007, 0.001)],
    m['ash'],
    room,
    axis=2,
    center=(-0.117, 0.546, 0.021),
    steps=22,
  )


def selector(room, m):
  # The ball axis and the driver's reaching hand use the same ground frame.
  closed(
    'ShiftRim',
    [
      [(u * w, h, -0.084 + v * d) for u, v in oval(40, 0.452)]
      for h, w, d in [
        (0.446, 0.081, 0.118),
        (0.451, 0.082, 0.121),
        (0.457, 0.077, 0.116),
        (0.457, 0.062, 0.109),
      ]
    ],
    m['ash'],
    room,
  )
  block('BellowsSeat', (0, 0.456, -0.084), (0.141, 0.011, 0.203), m['gasket'], room, 0.004)
  lever = mount('Selector', (0, 0.445, -0.084), room)
  rows = []
  for j, (y, w, d, flare) in enumerate(
    [
      (0.012, 0.075, 0.107, 0.001),
      (0.021, 0.073, 0.098, 0.002),
      (0.036, 0.058, 0.069, 0.013),
      (0.041, 0.06, 0.076, 0.008),
      (0.047, 0.055, 0.063, 0.008),
      (0.061, 0.033, 0.05, 0.01),
      (0.067, 0.042, 0.048, 0.003),
      (0.081, 0.031, 0.033, 0.004),
      (0.086, 0.032, 0.031, 0.004),
      (0.098, 0.017, 0.019, 0.001),
    ]
  ):
    path = []
    for k, (u, v) in enumerate(oval(36, 0.593 + 0.027 * j)):
      angle = k * tau / 36
      curl = sin(angle * 3 + 0.75 * j)
      path.append(
        ((w + flare * curl) * u, y + flare * 0.431 * sin(angle * 2 + j), v * (d + flare * curl))
      )
    rows.append(path)
  closed('Gaiter', rows, m['hide'], lever)
  rail('BellowsThread', [row[9] for row in rows], 0.0012, m['thread'], lever, steps=5)
  lathe(
    'Collar',
    [
      (0.091, 0.011),
      (0.091, 0.023),
      (0.097, 0.022),
      (0.109, 0.014),
      (0.117, 0.015),
      (0.117, 0.009),
    ],
    m['shine'],
    lever,
    axis=1,
    steps=32,
  )
  ball = mount('Knob', (0, 0.139, 0), lever)
  lathe(
    'RoundGrip',
    [
      (-0.031, 0.002),
      (-0.03, 0.016),
      (-0.027, 0.021),
      (-0.009, 0.028),
      (0.009, 0.029),
      (0.022, 0.026),
      (0.029, 0.019),
      (0.03, 0.014),
      (0.03, 0.001),
    ],
    m['hide'],
    ball,
    axis=1,
    steps=36,
  )
  lathe(
    'ShiftInsert',
    [(0.029, 0.001), (0.029, 0.015), (0.031, 0.015), (0.031, 0.001)],
    m['dark'],
    ball,
    axis=1,
    steps=32,
  )
  card = mount('ShiftGuide', (0, 0.449, 0.064), room)
  card.rotation_euler.x = -pi / 2
  ink = Ink(0.001)
  ink.line((-0.022, 0), (0.021, 0), 0.0013)
  for j, x in enumerate([-0.022, -0.008, 0.006, 0.021]):
    ink.line((x, -0.009), (x, 0.008 if j < 3 else 0), 0.0014)
    ink.text(str(j * 2 + 2) if j < 3 else 'R', x, -0.016, 0.007)
    if j < 3:
      ink.text(str(j * 2 + 1), x, 0.016, 0.007)
  ink.apply('SixMT', m['shine'], card)


def build(room, m):
  base(room, m)
  selector(room, m)
