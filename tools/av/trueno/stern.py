"""Early type inset back panel and dark eyebrows over segmented lamps."""

from kit import block, lathe, material, mount, rail, sheet

from .pavilion import glasspoint
from .sections import SIDES, smoke, steps
from .valance import bumper


def liftback(m, hatch):
  rows = []
  for v, (width, y, z, sag) in enumerate(
    [
      (0.724, 0.896, 1.817, 0.025),
      (0.731, 0.89, 1.843, 0.023),
      (0.738, 0.886, 1.869, 0.029),
      (0.74, 0.877, 1.891, 0.034),
      (0.737, 0.801, 1.976, 0.031),
      (0.734, 0.776, 1.989, 0.029),
      (0.727, 0.767, 1.99, 0.029),
    ]
  ):
    rows.append(
      [
        (
          width * u,
          y + (0.014 if v < 3 else 0.002) * (1 - u * u),
          z - sag * u * u,
        )
        for u in steps(36, -1, 1)
      ]
    )
  sheet('LiftbackSkin', rows, m['coat'], hatch, flip=True)
  rail('LiftbackLine', rows[-1], 0.004, m['gasket'], hatch)
  for s, side in SIDES:
    block(
      'Stopper' + side,
      (s * 0.701, 0.765, 1.947),
      (0.061, 0.043, 0.042),
      m['gasket'],
      hatch,
      0.007,
    )
    rail(
      'CutDeck' + side,
      [r[0 if s < 0 else -1] for r in rows],
      0.003,
      m['gasket'],
      hatch,
    )
    for i, q in enumerate([0.913, 0.935]):
      rail(
        'SideBus' + str(i) + side,
        [glasspoint(True, s * q, t) for t in steps(12, 0.126, 0.925)],
        0.0012,
        m['heater'],
        hatch,
        steps=6,
      )
  block(
    'WipeSocket',
    (0.101, 0.919, 1.806),
    (0.067, 0.039, 0.047),
    m['brow'],
    hatch,
    0.014,
  )
  rail(
    'BackArm',
    [
      (0.105, 0.92, 1.824),
      (0.019, 0.934, 1.811),
      (-0.124, 0.951, 1.769),
      (-0.28, 0.961, 1.724),
    ],
    0.008,
    m['cover'],
    hatch,
  )
  rail(
    'BackRubber',
    [
      (-0.523, 0.96, 1.693),
      (-0.302, 0.955, 1.723),
      (-0.146, 0.947, 1.743),
      (-0.081, 0.943, 1.752),
    ],
    0.0085,
    m['seal'],
    hatch,
  )
  block(
    'LockSeat',
    (0, 0.832, 1.947),
    (0.037, 0.034, 0.021),
    m['gasket'],
    hatch,
    0.01,
    (0.726, 0, 0),
  )
  block(
    'HatchKey',
    (0, 0.836, 1.957),
    (0.024, 0.024, 0.01),
    m['raw'],
    hatch,
    0.004,
    (0.726, 0, 0),
  )
  block(
    'HatchSlash',
    (0, 0.839, 1.961),
    (0.004, 0.013, 0.002),
    m['gasket'],
    hatch,
    0.0007,
    (0.726, 0, 0),
  )
  # The game has its own road name and registration, with no photograph
  # or trademark on the panel. Two raised, bevelled bars replace the script.
  for s, side in SIDES:
    block(
      'Bar' + side,
      (s * 0.529, 0.802, 1.969),
      (0.163, 0.012, 0.006),
      m['raw'],
      hatch,
      0.002,
      (0.749, -s * 0.074, 0),
    )


def pods(s, side, m, parent):
  # Glass goes round the corner. A wraparound return remains visible
  # from the front of the car just above the bumper stripe.
  pod = mount('LensTray' + side, (s * 0.489, 0.653, 2.002), parent)
  pod.rotation_euler[2] = -s * 0.058
  block('Rim' + side, (0, 0.009, -0.017), (0.523, 0.218, 0.077), m['gasket'], pod, 0.016)
  block(
    'TopSmoke' + side,
    (0, 0.088, 0.024),
    (0.51, 0.051, 0.016),
    m['dark'],
    pod,
    0.006,
  )
  block('Band' + side, (0, 0.064, 0.028), (0.51, 0.008, 0.006), m['brow'], pod, 0.002)
  block(
    'Tail' + side,
    (0, -0.017, 0.023),
    (0.497, 0.151, 0.02),
    m['oxblood'],
    pod,
    0.008,
  )
  # Centre is a vertical reversing lens. Red lamps flank it, with a
  # narrow amber turn signal wrapping onto the quarter panel.
  block(
    'Brake_' + side,
    (-s * 0.174, -0.0004, 0.036),
    (0.135, 0.105, 0.015),
    m['stop'],
    pod,
    0.007,
  )
  block(
    'OuterBrake' + side,
    (s * 0.078, -0.0004, 0.036),
    (0.119, 0.105, 0.015),
    m['stop'],
    pod,
    0.007,
  )
  block(
    'Signal_R' + side,
    (s * 0.194, 0.021, 0.039),
    (0.098, 0.057, 0.018),
    m['signal'],
    pod,
    0.006,
  )
  block(
    'Reverse_' + side,
    (-s * 0.046, -0.036, 0.036),
    (0.097, 0.093, 0.017),
    m['reverse'],
    pod,
    0.004,
  )
  block(
    'UpperRed' + side,
    (-s * 0.046, 0.031, 0.036),
    (0.096, 0.039, 0.014),
    m['rubyCell'],
    pod,
    0.005,
  )
  for i in range(17):
    x = -0.231 + 0.028 * i
    if -0.105 < x < 0.011:
      continue
    block(
      f'Flank{side}{i}',
      (s * x, 0.025, 0.049),
      (0.0025, 0.049, 0.003),
      m['rib'] if x > 0.14 else m['rubyCell'],
      pod,
      0.001,
    )
  for i, y in enumerate(steps(9, -0.079, 0.006)):
    block(
      f'Prism{side}{i}',
      (-s * 0.046, y, 0.045),
      (0.091, 0.0027, 0.006),
      m['rib'],
      pod,
      0.001,
    )
  for i, (a, b) in enumerate([(-0.245, -0.101), (0.004, 0.139)]):
    block(
      'RedLens' + side + str(i),
      (s * (a + b) / 2, -0.015, 0.052),
      (b - a, 0.146, 0.017),
      m['wineGlass'],
      pod,
      0.007,
    )
  block(
    'ClearLens' + side,
    (-s * 0.047, -0.036, 0.054),
    (0.097, 0.092, 0.013),
    m['optic'],
    pod,
    0.005,
  )
  block(
    'CornerLens' + side,
    (s * 0.193, 0.009, 0.054),
    (0.099, 0.094, 0.016),
    m['amber'],
    pod,
    0.005,
  )
  block(
    'DarkBand' + side,
    (0, -0.079, 0.055),
    (0.484, 0.024, 0.009),
    m['oxblood'],
    pod,
    0.003,
  )
  for i, x in enumerate((-0.102, 0.005, 0.139)):
    block(
      'Partition' + side + str(i),
      (s * x, -0.015, 0.056),
      (0.004, 0.144, 0.011),
      m['gasket'],
      pod,
      0.001,
    )
  block(
    'Divider' + side,
    (0, 0.008, 0.055),
    (0.468, 0.005, 0.011),
    m['oxblood'],
    pod,
    0.0015,
  )
  block(
    'Tint' + side,
    (0, -0.013, 0.065),
    (0.503, 0.158, 0.011),
    m['lensSmoke'],
    pod,
    0.005,
  )
  block(
    'Return' + side,
    (s * 0.757, 0.66, 1.949),
    (0.053, 0.207, 0.144),
    m['gasket'],
    parent,
    0.019,
    (0, s * 0.095, 0),
  )
  block(
    'SideTurn' + side,
    (s * 0.784, 0.678, 1.938),
    (0.009, 0.045, 0.105),
    m['signal'],
    parent,
    0.004,
    (0, s * 0.095, 0),
  )
  block(
    'SideRuby' + side,
    (s * 0.784, 0.613, 1.934),
    (0.011, 0.075, 0.098),
    m['oxblood'],
    parent,
    0.004,
    (0, s * 0.095, 0),
  )
  block(
    'SideFilter' + side,
    (s * 0.789, 0.661, 1.938),
    (0.008, 0.17, 0.119),
    m['lensSmoke'],
    parent,
    0.003,
    (0, s * 0.095, 0),
  )


def exhaust(m, fixed):
  # Restrained single left outlet. The attached can lies under the
  # painted edge at the bottom of AT6, with one steel seam and hanger.
  center = (-0.513, 0.276, 1.653)
  profile = [
    (-0.185, 0.033),
    (-0.16, 0.072),
    (-0.143, 0.08),
    (0.137, 0.08),
    (0.145, 0.082),
    (0.153, 0.081),
    (0.17, 0.065),
    (0.179, 0.029),
  ]
  lathe('Can', profile, m['iron'], fixed, axis=2, center=center, steps=44)
  lathe(
    'Seam',
    [(0.137, 0.079), (0.137, 0.082), (0.145, 0.082), (0.145, 0.079)],
    m['raw'],
    fixed,
    axis=2,
    center=center,
    steps=44,
  )
  lathe(
    'Tailpipe',
    [
      (-0.13, 0.031),
      (0.096, 0.031),
      (0.105, 0.032),
      (0.111, 0.031),
      (0.111, 0.027),
      (0.102, 0.027),
      (-0.128, 0.026),
    ],
    m['iron'],
    fixed,
    axis=2,
    center=(-0.512, 0.271, 1.904),
    steps=50,
  )
  lathe(
    'Outlet',
    [(-0.07, 0.025), (0.009, 0.028), (0.009, 0.026), (-0.065, 0.021)],
    m['cove'],
    fixed,
    axis=2,
    center=(-0.512, 0.271, 2.002),
    steps=50,
  )
  block(
    'ExhaustDark',
    (-0.512, 0.271, 1.908),
    (0.046, 0.046, 0.01),
    m['liner'],
    fixed,
    0.002,
  )
  rail(
    'Hanger',
    [(-0.518, 0.331, 1.714), (-0.58, 0.337, 1.78), (-0.591, 0.369, 1.814)],
    0.008,
    m['iron'],
    fixed,
  )


def tail(m, hatch, waist):
  fixed = mount('RearClip', parent=waist)
  m.update(
    oxblood=material('Tail garnet', 0x550910, 0.191, 0.205),
    rubyCell=material('Reflective cell', 0xBB201E, 0.223, 0.194, 0x570711),
    wineGlass=smoke('Ruby', 0x6D0307, 0.426, 0.182, 0.189),
    lensSmoke=smoke('Grey acrylic', 0x231416, 0.475, 0.217, 0.193),
    plateLight=material('Tag light', 0xEDE6D0, 0.352, 0.09, 0xB4A584),
  )
  liftback(m, hatch)
  bumper(False, fixed, m)
  block('SternPanel', (0, 0.64, 1.946), (1.456, 0.237, 0.088), m['lower'], fixed, 0.017)
  block('TailBlende', (0, 0.741, 2), (0.487, 0.071, 0.057), m['gloss'], fixed, 0.011)
  block('RecessBack', (0, 0.637, 1.996), (0.48, 0.189, 0.037), m['cove'], fixed, 0.012)
  block(
    'Registration',
    (0, 0.634, 2.013),
    (0.328, 0.16, 0.014),
    m['gasket'],
    fixed,
    0.004,
  )
  for s, side in SIDES:
    pods(s, side, m, fixed)
    block(
      'TagGlow' + side,
      (s * 0.117, 0.719, 2.023),
      (0.044, 0.009, 0.024),
      m['plateLight'],
      fixed,
      0.004,
    )
    block(
      'RecessBolt' + side,
      (s * 0.194, 0.636, 2.023),
      (0.042, 0.077, 0.046),
      m['cover'],
      fixed,
      0.009,
    )
    block(
      'Latch' + side,
      (s * 0.197, 0.643, 2.044),
      (0.024, 0.055, 0.013),
      m['brow'],
      fixed,
      0.006,
    )
  exhaust(m, fixed)
