"""Wrap both soft bumpers around the ends of the side mouldings."""

from math import cos, pi, sin

from kit import block, mount, rail, sheet

from .sections import SIDES, curve, smoke, steps


def bumper(front, body, m):
  k = -1 if front else 1
  name = 'Fore' if front else 'Aft'

  def across(y, recess):
    # Short sweeps at both corners roll into a flat end strip, with
    # a much smaller crown between the two registration lamps.
    def run(s):
      a = [(s * x, y, k * (2.1025 - 0.021 * (x / 0.68) ** 2 - recess)) for x in steps(21, 0, 0.68)]
      a += [
        (
          s * (0.68 + (0.113 - 0.51 * recess) * sin(t)),
          y,
          k * (2.0815 - 0.137 * (1 - cos(t)) - recess),
        )
        for t in steps(18, 0, 0.5 * pi)[1:]
      ]
      for v in steps(10)[1:]:
        x = 0.793 - 0.51 * recess + 0.012 * sin(1.991 * v)
        a.append(
          (
            s * x,
            y + (0.013 if front else 0.036) * v * v,
            k
            * (
              1.9445
              - 0.363 * v
              - recess * (1 - v)
              + (0.012 + 0.022 * curve((y - 0.403) / 0.14)) * v
            ),
          )
        )
      return a

    return run(-1)[::-1] + run(1)[1:]

  dy = 0 if front else 0.064
  for j, (mat, profile) in enumerate(
    [
      (
        'seal',
        [
          (0.489, 0.074),
          (0.492, 0.038),
          (0.489, 0.018),
          (0.481, 0.009),
          (0.469, 0.003),
          (0.445, 0.002),
        ],
      ),
      ('coat', [(0.445, 0.002), (0.441, 0), (0.403, 0), (0.398, 0.002)]),
      (
        'cover',
        [
          (0.398, 0.002),
          (0.391, 0.003),
          (0.382, 0.01),
          (0.331, 0.018),
          (0.295, 0.031),
          (0.278, 0.052),
          (0.266, 0.103),
          (0.265, 0.177),
        ],
      ),
    ]
  ):
    sheet(
      name + 'Band' + str(j),
      [across(y + dy, recess) for y, recess in profile],
      m[mat],
      body,
      flip=not front,
    )
    if j == 1:
      rail(name + 'Scoring', across(0.399 + dy, 0.0025), 0.0023, m['cover'], body)
  if front:
    sheet(
      'Apron',
      [
        across(y, d)
        for y, d in [
          (0.295, 0.032),
          (0.234, 0.072),
          (0.213, 0.101),
          (0.195, 0.111),
          (0.187, 0.171),
        ]
      ],
      m['lower'],
      body,
    )
    sheet(
      'ValanceRoll',
      [
        across(y, d)
        for y, d in [
          (0.209, 0.097),
          (0.199, 0.089),
          (0.183, 0.086),
          (0.17, 0.094),
          (0.173, 0.135),
        ]
      ],
      m['cover'],
      body,
    )
  else:
    sheet(
      'RearRoll',
      [
        across(y, d)
        for y, d in [
          (0.36, 0.06),
          (0.337, 0.078),
          (0.31, 0.104),
          (0.312, 0.231),
        ]
      ],
      m['lower'],
      body,
      flip=True,
    )


def front(m, fixed):
  val = mount('Valance', parent=fixed)
  m['amber'] = smoke('Indicator cover', 0xC86A0B, 0.415, 0.173, 0.067)
  amber = m['amber']
  bumper(True, val, m)
  # Top slit below the hood, separate recessed radiator inlet with
  # individual dividers and side corner lenses.
  block('Mask', (0, 0.564, -1.965), (1.394, 0.156, 0.042), m['cove'], val, 0.012)
  block(
    'InsideGrille',
    (0, 0.609, -1.988),
    (0.757, 0.09, 0.034),
    m['gasket'],
    val,
    0.008,
  )
  for i in range(4):
    block(
      'Horizontal' + str(i),
      (0, 0.588 + 0.022 * i, -2.002),
      (0.764, 0.006, 0.022),
      m['cover'],
      val,
      0.002,
    )
  block('RubberLine', (0, 0.566, -2.001), (1.401, 0.024, 0.042), m['cover'], val, 0.009)
  block('Grid', (0, 0.52, -2.021), (1.399, 0.086, 0.023), m['cove'], val, 0.009)
  for i, x in enumerate(steps(16, -0.445, 0.445)):
    block(
      'Post' + str(i),
      (x, 0.522, -2.034),
      (0.008, 0.077, 0.028),
      m['trim'],
      val,
      0.002,
    )
  for i, y in enumerate((0.477, 0.521, 0.565)):
    block(
      'Line' + str(i),
      (0, y, -2.038),
      (0.943, 0.006, 0.022),
      m['cover'],
      val,
      0.0017,
    )
  for s, side in SIDES:
    body = mount('FrontCorner' + side, parent=val)
    block(
      'Cover' + side,
      (s * 0.534, 0.612, -1.985),
      (0.301, 0.074, 0.032),
      m['cover'],
      body,
      0.008,
    )
    block(
      'FrontStop' + side,
      (s * 0.567, 0.523, -2.013),
      (0.236, 0.083, 0.047),
      m['belt'],
      body,
      0.008,
    )
    block(
      'Signal_F' + side,
      (s * 0.562, 0.524, -2.039),
      (0.184, 0.058, 0.025),
      m['signal'],
      body,
      0.006,
    )
    for k, x in enumerate(steps(9, 0.487, 0.637)):
      block(
        f'SignalRibF{k}' + side,
        (s * x, 0.524, -2.053),
        (0.004, 0.049, 0.006),
        m['pin'],
        body,
        0.0018,
      )
    block(
      'Amber' + side,
      (s * 0.562, 0.524, -2.057),
      (0.189, 0.061, 0.012),
      amber,
      body,
      0.005,
    )
    block(
      'Corner' + side,
      (s * 0.696, 0.606, -1.888),
      (0.054, 0.083, 0.211),
      m['belt'],
      body,
      0.011,
      (0, s * 0.221, 0),
    )
    block(
      'SideAmber' + side,
      (s * 0.724, 0.606, -1.891),
      (0.024, 0.057, 0.183),
      m['signal'],
      body,
      0.009,
      (0, s * 0.221, 0),
    )
    block(
      'SideReflect' + side,
      (s * 0.734, 0.608, -1.89),
      (0.014, 0.053, 0.179),
      amber,
      body,
      0.006,
      (0, s * 0.221, 0),
    )
    block(
      'Fit' + side,
      (s * 0.682, 0.519, -1.968),
      (0.089, 0.099, 0.103),
      m['cover'],
      body,
      0.024,
      (0, -s * 0.288, 0),
    )
    rail(
      'Rubbing' + side,
      [
        (s * 0.638, 0.568, -2.004),
        (s * 0.68, 0.568, -1.994),
        (s * 0.72, 0.565, -1.941),
        (s * 0.738, 0.559, -1.861),
        (s * 0.739, 0.556, -1.795),
        (s * 0.719, 0.543, -1.765),
      ],
      0.011,
      m['belt'],
      val,
    )
    block(
      'BottomAir' + side,
      (s * 0.304, 0.296, -2.049),
      (0.24, 0.095, 0.021),
      m['gasket'],
      body,
      0.008,
      (0.32, 0, 0),
    )
    for k in range(3):
      block(
        'Slot' + str(k) + side,
        (s * 0.307, 0.264 + 0.025 * k, -2.055 - 0.008 * k),
        (0.237, 0.006, 0.014),
        m['cover'],
        body,
        0.002,
      )
  block('FrontPad', (0, 0.319, -2.079), (0.344, 0.176, 0.027), m['belt'], val, 0.008)
  block(
    'FrontCard',
    (0, 0.32, -2.094),
    (0.324, 0.157, 0.012),
    m['reflector'],
    val,
    0.004,
  )
  for i, x in enumerate([-0.108, 0.108]):
    block(
      'Pin' + str(i),
      (x, 0.373, -2.0989),
      (0.009, 0.009, 0.003),
      m['raw'],
      val,
      0.0013,
    )
  # Fill either end behind the black corners.
  block('Inlet', (0, 0.379, -1.807), (1.455, 0.32, 0.308), m['liner'], val, 0.037)
  block(
    'LowerIntake',
    (0, 0.232, -1.933),
    (0.941, 0.077, 0.172),
    m['gasket'],
    val,
    0.019,
  )
  block('SlamPlate', (0, 0.525, -2.053), (0.181, 0.047, 0.012), m['belt'], val, 0.003)
  for i, x in enumerate((-0.026, 0, 0.026)):
    block(
      'Fin' + str(i),
      (x, 0.525, -2.061),
      (0.012, 0.029, 0.006),
      m['raw'],
      val,
      0.0016,
      (0, 0, -0.374),
    )
