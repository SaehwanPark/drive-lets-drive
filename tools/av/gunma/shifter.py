"""US Sport Performance short throw lever, pull ring, mechanical brake and DCCD."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples
from stencil import Ink


def manual(trim, m):
  p = mount('CentreTunnel', parent=trim)
  closed(
    'TunnelBox',
    [
      [(u * w, y + v * h, z) for u, v in oval(28, 0.467)]
      for w, y, h, z in [
        (0.131, 0.469, 0.192, -0.479),
        (0.145, 0.451, 0.173, -0.34),
        (0.129, 0.416, 0.103, -0.261),
        (0.124, 0.391, 0.092, -0.181),
        (0.121, 0.395, 0.082, -0.065),
        (0.119, 0.402, 0.085, 0.139),
        (0.119, 0.425, 0.103, 0.313),
        (0.121, 0.424, 0.111, 0.447),
        (0.113, 0.418, 0.101, 0.479),
      ]
    ],
    m['seal'],
    p,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    side = [
      (-0.45, 0.64, 0.133),
      (-0.35, 0.66, 0.125),
      (-0.298, 0.561, 0.126),
      (-0.249, 0.512, 0.117),
      (-0.206, 0.494, 0.115),
      (-0.126, 0.491, 0.112),
      (0.009, 0.487, 0.109),
      (0.249, 0.492, 0.109),
    ]
    closed(
      'KneeEdge' + key,
      [
        [(s * (x + 0.015 * u), y - 0.039 + 0.052 * v, z) for u, v in oval(18, 0.606)]
        for z, y, x in side
      ],
      m['grain'],
      p,
    )
    rail(
      'ConsoleStitch' + key,
      [(s * (x + 0.013), y - 0.019, z) for z, y, x in side],
      0.0014,
      m['stitch'],
      p,
      steps=6,
    )
  # Open recess beneath the climate knobs.
  block('TrayBack', (0, 0.584, -0.321), (0.22, 0.131, 0.027), m['gasket'], p, 0.008)
  block('Cubby', (0, 0.533, -0.274), (0.205, 0.013, 0.135), m['rubber'], p, 0.005, (-0.253, 0, 0))
  lathe(
    'Outlet12V',
    [(0, 0.002), (0, 0.016), (0.024, 0.017), (0.026, 0.002)],
    m['rubber'],
    p,
    2,
    (0.059, 0.605, -0.311),
    steps=27,
  )
  block(
    'ShiftSurround', (0, 0.485, -0.131), (0.212, 0.028, 0.231), m['gloss'], p, 0.012, (0.074, 0, 0)
  )
  lathe(
    'Retainer',
    [(0.491, 0.071), (0.491, 0.089), (0.501, 0.091), (0.505, 0.085), (0.505, 0.076), (0.499, 0.07)],
    m['edge'],
    p,
    1,
    (0, 0, -0.135),
    steps=52,
  )
  selector(p, m)
  block('DriveModes', (0.029, 0.488, 0.013), (0.14, 0.023, 0.076), m['machine'], p, 0.008)
  lathe(
    'SIDrive',
    [(0.492, 0.005), (0.492, 0.019), (0.5, 0.021), (0.52, 0.02), (0.524, 0.018), (0.524, 0.005)],
    m['dark'],
    p,
    1,
    (0.025, 0, 0.01),
    steps=28,
  )
  lathe(
    'SIDriveRing',
    [(0.505, 0.019), (0.506, 0.021), (0.51, 0.021), (0.511, 0.019)],
    m['race'],
    p,
    1,
    (0.025, 0, 0.01),
    steps=27,
  )
  block('DCCDRocker', (0.077, 0.506, 0.01), (0.017, 0.016, 0.043), m['grain'], p, 0.006)
  block('DriveAuto', (-0.026, 0.504, 0.01), (0.021, 0.011, 0.039), m['black'], p, 0.004)
  brake(p, m)
  block('CupMoulding', (0.033, 0.496, 0.155), (0.129, 0.038, 0.219), m['black'], p, 0.018)
  for j, z in enumerate((0.108, 0.202)):
    lathe(
      'Cup' + str(j),
      [
        (0.513, 0.041),
        (0.511, 0.048),
        (0.518, 0.049),
        (0.535, 0.047),
        (0.536, 0.042),
        (0.516, 0.042),
      ],
      m['rubber'],
      p,
      1,
      (0.033, 0, z),
      steps=28,
    )
    lathe(
      'WellCup' + str(j),
      [(0.514, 0.001), (0.515, 0.043), (0.517, 0.043), (0.518, 0.001)],
      m['treadcut'],
      p,
      1,
      (0.033, 0, z),
      steps=28,
    )
  block('Partition', (0.034, 0.525, 0.156), (0.096, 0.031, 0.01), m['trim'], p, 0.004)
  for i in range(2):
    block(
      'Heater' + str(i),
      (-0.096 + 0.031 * i, 0.504, 0.22),
      (0.026, 0.014, 0.045),
      m['black'],
      p,
      0.005,
    )
  block('Bin', (0, 0.511, 0.373), (0.187, 0.107, 0.214), m['rubber'], p, 0.035)
  block('Pad', (0, 0.588, 0.334), (0.208, 0.087, 0.252), m['grain'], p, 0.034)
  block('LatchPad', (0, 0.576, 0.205), (0.082, 0.026, 0.018), m['trim'], p, 0.007)


def selector(p, m):
  lever = mount('Selector', (0, 0.498, -0.135), p)
  lathe(
    'ShortShaft',
    [(0, 0.002), (0.001, 0.012), (0.153, 0.012), (0.153, 0.001)],
    m['iron'],
    lever,
    1,
    steps=24,
  )
  bellows = [
    (-0.019, 0.066),
    (0.001, 0.075),
    (0.013, 0.071),
    (0.022, 0.059),
    (0.027, 0.058),
    (0.036, 0.047),
    (0.044, 0.044),
    (0.059, 0.034),
    (0.077, 0.024),
    (0.086, 0.021),
    (0.091, 0.02),
  ]

  def seam(y, r, a):
    v = r * (1 + 0.105 * sin(a * 6 + 1.96 * y) - 0.061 * cos(a * 3 + y * 7))
    return v * cos(a), y + 0.0023 * sin(a * 4.0 + y * 81), v * sin(a)

  closed(
    'Gaiter',
    [[seam(y, r, a) for a in samples(0, 2 * pi, 46)[:-1]] for y, r in bellows],
    m['grain'],
    lever,
  )
  for i, a in enumerate([0.99, 1.034, 3.822, 3.87]):
    rail(
      'BootSeam' + str(i),
      [seam(y, r + 0.001, a) for y, r in bellows],
      0.001,
      m['stitch'],
      lever,
      steps=6,
    )
  lathe(
    'Collar',
    [(0.082, 0.011), (0.083, 0.021), (0.089, 0.022), (0.096, 0.018), (0.096, 0.011)],
    m['gasket'],
    lever,
    1,
    steps=29,
  )
  ring = mount('ReverseRing', (0, 0.096, 0), lever)
  lathe(
    'PullRing',
    [
      (0, 0.013),
      (0.001, 0.017),
      (0.014, 0.018),
      (0.018, 0.024),
      (0.022, 0.024),
      (0.024, 0.021),
      (0.025, 0.012),
    ],
    m['edge'],
    ring,
    1,
    steps=34,
  )
  knob = mount('Knob', (0, 0.159, 0), lever)
  lathe(
    'PalmBase',
    [
      (-0.035, 0.009),
      (-0.025, 0.023),
      (-0.011, 0.029),
      (-0.002, 0.031),
      (0.018, 0.026),
      (0.022, 0.018),
      (0.021, 0.001),
    ],
    m['edge'],
    knob,
    1,
    steps=36,
  )
  lathe(
    'Knurl',
    [
      (-0.013, 0.028),
      (-0.006, 0.032),
      (0.009, 0.032),
      (0.019, 0.027),
      (0.023, 0.022),
      (0.023, 0.017),
      (0.018, 0.018),
    ],
    m['grain'],
    knob,
    1,
    steps=38,
  )
  lathe(
    'Coin',
    [(0.018, 0.001), (0.019, 0.019), (0.024, 0.018), (0.025, 0.001)],
    m['foil'],
    knob,
    1,
    steps=24,
  )
  coin = mount('Schedule', (0, 0.0254, 0), knob)
  coin.rotation_euler.x = -pi / 2
  ink = Ink(0)
  ink.line((-0.011, 0), (0.011, 0), 0.00072)
  for j in range(4):
    x = -0.011 + 0.0072 * j
    ink.line((x, -0.0045), (x, 0 if j == 3 else 0.0045), 0.00067)
    if j < 3:
      ink.text(str(2 * j + 1), x, 0.008, 0.004)
    ink.text('R' if j == 3 else str(2 * j + 2), x, -0.008, 0.004)
  ink.apply('ShiftMap', m['lacquer'], coin)


def brake(p, m):
  q = mount('BrakeGrip', (-0.078, 0.5, 0.134), p)
  closed(
    'BrakeBoot',
    [
      [(0.032 * u, 0.004 + 0.036 * v, z) for u, v in oval(18, 0.728)]
      for z in [-0.102, -0.034, 0.05]
    ],
    m['grain'],
    q,
  )
  lathe(
    'GripLeather',
    [
      (-0.209, 0.001),
      (-0.207, 0.015),
      (-0.193, 0.018),
      (-0.107, 0.018),
      (-0.052, 0.015),
      (0.009, 0.018),
      (0.009, 0.001),
    ],
    m['grain'],
    q,
    2,
    (0, 0.021, 0),
    steps=28,
  )
  lathe(
    'GripButton',
    [(-0.219, 0.001), (-0.217, 0.009), (-0.205, 0.011), (-0.205, 0.001)],
    m['foil'],
    q,
    2,
    (0, 0.021, 0),
    steps=21,
  )
