"""Six-speed gaiter, parking brake, and roller blind between the two seats."""

from math import cos, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink


def gearbox(p, m):
  base = mount('Selector', (0, 0.503, -0.102), p)

  # Loose base of the leather boot lies in the recess. Only the gathered
  # throat and lever move about the ball at the floor of the pocket.
  def loop(node, r, height):
    return [(0.083 * x * r, height, 0.091 * z * r + node) for x, z in oval(44, 0.445)]

  sheet(
    'Bezel',
    [
      loop(-0.102, r, y)
      for r, y in [(1.14, 0.499), (1.097, 0.512), (1.06, 0.515), (1.021, 0.515), (1, 0.502)]
    ],
    m['cast'],
    p,
    wrap=True,
    flip=True,
  )
  sheet(
    'BootWell',
    [
      loop(-0.102, r, y)
      for r, y in [
        (1.03, 0.503),
        (0.965, 0.516),
        (0.914, 0.512),
        (0.879, 0.505),
        (0.808, 0.51),
        (0.573, 0.512),
        (0.079, 0.503),
      ]
    ],
    m['grain'],
    p,
    wrap=True,
    flip=True,
  )
  folds = [
    (0.003, 0.953),
    (0.021, 0.869),
    (0.031, 0.683),
    (0.043, 0.731),
    (0.048, 0.595),
    (0.059, 0.489),
    (0.067, 0.427),
    (0.074, 0.27),
    (0.086, 0.22),
  ]

  def boot(a, t, r):
    u = sin(5 * a + t * 61) * 0.0039 + cos(8 * a + 1.1) * 0.0022
    return (0.08 * r + u) * cos(a), t + 0.004 * sin(a * 3 + t * 32), (0.085 * r + u) * sin(a)

  sheet(
    'Bellows',
    [[boot(t, h, r) for t in samples(0, tau, 54)[:-1]] for h, r in folds],
    m['seat'],
    base,
    wrap=True,
    flip=True,
  )
  for i, a in enumerate([1.321, 1.375, 4.601]):
    rail(
      'GaiterSeam' + str(i), [boot(a, h, r) for h, r in folds], 0.00116, m['cord'], base, steps=6
    )
  lathe(
    'Shaft',
    [(0.022, 0.0002), (0.024, 0.009), (0.124, 0.008), (0.12, 0.001)],
    m['graphite'],
    base,
    axis=1,
    steps=30,
  )
  lathe(
    'BootFerrule',
    [(0.076, 0.011), (0.081, 0.019), (0.086, 0.018), (0.087, 0.011)],
    m['lip'],
    base,
    axis=1,
    steps=38,
  )
  knob = mount('Knob', (0, 0.137, 0), base)
  lathe(
    'BlackKnob',
    [
      (-0.046, 0.006),
      (-0.042, 0.018),
      (-0.035, 0.019),
      (-0.018, 0.023),
      (-0.008, 0.027),
      (0.006, 0.03),
      (0.019, 0.028),
      (0.023, 0.022),
      (0.022, 0.001),
    ],
    m['seat'],
    knob,
    axis=1,
    steps=48,
  )
  lathe(
    'ShiftCap',
    [(0.019, 0.001), (0.02, 0.024), (0.023, 0.023), (0.025, 0.02), (0.025, 0.017), (0.025, 0.0004)],
    m['cast'],
    knob,
    axis=1,
    steps=48,
  )
  strokes = Ink(0.02538)
  strokes.text('1 3 5 R', 0, 0.0095, 0.00525, aspect=0.605, tracking=0.285)
  strokes.text('2 4 6', -0.0046, -0.009, 0.00525, aspect=0.605, tracking=0.285)
  for i in range(4):
    u = (i - 1.5) * 0.0093
    strokes.line((u, -0.005 if i < 3 else 0), (u, 0.005), 0.00056)
  strokes.line((-0.014, 0), (0.014, 0), 0.00056)
  strokes.apply('ShiftDiagram', m['black'], knob).rotation_euler.x = -1.57079633


def build(room, m):
  p = mount('Console', parent=room)
  rows = []
  for z, width, top in [
    (-0.603, 0.157, 0.711),
    (-0.478, 0.143, 0.689),
    (-0.413, 0.142, 0.626),
    (-0.339, 0.129, 0.519),
    (-0.255, 0.13, 0.498),
    (-0.091, 0.124, 0.488),
    (0.127, 0.123, 0.469),
    (0.36, 0.133, 0.485),
    (0.571, 0.115, 0.462),
  ]:
    rows.append(
      [(width * a, 0.274 + (top - 0.274) * (0.5 + 0.5 * b), z) for a, b in oval(36, 0.257)]
    )
  closed('CentralTunnel', rows, m['grain'], p)
  block('ShiftWood', (0, 0.487, -0.094), (0.249, 0.029, 0.363), m['timber'], p, 0.011)
  block('LatchCover', (0, 0.497, 0.098), (0.208, 0.018, 0.077), m['grain'], p, 0.007)
  block('Stowage', (0, 0.469, 0.346), (0.237, 0.246, 0.394), m['grain'], p, 0.053)
  block('Armrest', (0, 0.617, 0.32), (0.235, 0.084, 0.414), m['seat'], p, 0.036)
  rail(
    'Piping',
    [(0.114 * x, 0.618, 0.316 + 0.206 * v) for x, v in oval(68, 0.24) + [(1, 0)]],
    0.0015,
    m['cord'],
    p,
  )
  block('Blind', (0, 0.511, 0.094), (0.206, 0.021, 0.064), m['timber'], p, 0.009)
  for j in range(5):
    block(
      'Roller' + str(j),
      (0, 0.521, 0.072 + 0.009 * j),
      (0.193, 0.003, 0.0017),
      m['black'],
      p,
      0.00055,
    )
  rail(
    'Pawl',
    [
      (-0.124, 0.474, 0.147),
      (-0.125, 0.525, 0.082),
      (-0.124, 0.559, 0.003),
      (-0.12, 0.573, -0.114),
    ],
    0.0164,
    m['seal'],
    p,
    steps=24,
  )
  closed(
    'Handbrake',
    [
      [(-0.12 + 0.023 * x, y + 0.02 * u, z) for x, u in oval(28, 0.698)]
      for z, y in [(-0.132, 0.575), (-0.123, 0.574), (-0.101, 0.573), (-0.009, 0.56), (0.01, 0.557)]
    ],
    m['seat'],
    p,
  )
  lathe(
    'ParkRelease',
    [(-0.147, 0.0004), (-0.146, 0.007), (-0.138, 0.008), (-0.127, 0.008), (-0.126, 0.001)],
    m['cast'],
    p,
    axis=2,
    center=(-0.12, 0.575, 0),
    steps=24,
  )
  for s in [-1, 1]:
    block(
      'Heater' + str(s), (s * 0.108, 0.506, -0.206), (0.023, 0.012, 0.064), m['black'], p, 0.004
    )
    for j in [-1, 1]:
      block(
        'Band' + str(s) + str(j),
        (s * 0.108, 0.5125, -0.206 + j * 0.019),
        (0.013, 0.002, 0.004),
        m['pin'],
        p,
        0.00082,
      )
  gearbox(p, m)
