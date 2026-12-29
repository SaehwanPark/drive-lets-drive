"""Continuous padded eyebrow down to the radio stack, paired passenger bins."""

from math import cos, pi, sin

from kit import block, lathe, local, mount, rail, sheet
from profiles import closed, mix, oval, samples, stations
from stencil import Ink

from .crown import COWL, surface

# Eyebrow, roll and passenger return are one section. The second station
# is the forward-facing ridge above the right knee of the driver.
edge = stations(
  [
    (-0.805, 0.855, -0.574),
    (-0.742, 0.883, -0.494),
    (-0.691, 0.902, -0.438),
    (-0.622, 0.919, -0.402),
    (-0.543, 0.937, -0.395),
    (-0.364, 0.942, -0.396),
    (-0.226, 0.938, -0.403),
    (-0.104, 0.926, -0.401),
    (0.016, 0.907, -0.392),
    (0.088, 0.899, -0.399),
    (0.167, 0.892, -0.419),
    (0.466, 0.897, -0.425),
    (0.628, 0.89, -0.43),
    (0.745, 0.88, -0.468),
    (0.806, 0.855, -0.557),
  ]
)


def pad(dash, m):
  rows = []
  for x in samples(-0.799, 0.799, 94):
    h, z = edge(x)
    _, y, d = surface(x / 0.842, COWL, 0.014)
    y -= 0.01
    # Clearance behind the three instrument tubs, a deep lip in front.
    rows.append(
      [
        (x, 0.57, d + 0.048),
        (x, y - 0.047, d - 0.021),
        (x, y - 0.004, d - 0.016),
        (x, y, d + 0.039),
        (x, mix(y, h, 0.61) + 0.005, mix(d, z, 0.465)),
        (x, h + 0.009, z - 0.12),
        (x, h + 0.006, z - 0.059),
        (x, h, z - 0.021),
        (x, h - 0.006, z - 0.004),
        (x, h - 0.012, z),
        (x, h - 0.021, z - 0.003),
        (x, h - 0.026, z - 0.016),
        (x, h - 0.029, z - 0.037),
        (x, h - 0.032, z - 0.131),
        (x, h - 0.052, z - 0.168),
        (x, 0.593, z - 0.159),
      ]
    )
  closed('Brow', rows, m['dash'], dash)
  # The lower black ceramic band meets the two cowl pressings.
  sheet(
    'CowlClose',
    [
      [surface(u, COWL, 0.002) for u in samples(-1, 1, 83)],
      [(x, y - 0.056, z + 0.054) for x, y, z in [surface(u, COWL) for u in samples(-1, 1, 83)]],
    ],
    m['dash'],
    dash,
    flip=True,
  )
  rail(
    'ShadowLine',
    [(x, h - 0.022, z - 0.008) for x in samples(-0.687, 0.743, 96) for h, z in [edge(x)]],
    0.0026,
    m['gasket'],
    dash,
  )
  # Stretch the defrost outlets along the curved screen reveal.
  for side, s in [('L', -1), ('R', 1)]:
    zz = [surface(u * s, COWL, 0.019) for u in samples(0.065, 0.735, 26)]
    sheet(
      'Demister' + side,
      [[(x, y - 0.002 * t, z + 0.058 + 0.048 * t) for x, y, z in zz] for t in [0, 1]],
      m['gasket'],
      dash,
      flip=s > 0,
    )
    for j in range(3):
      rail(
        'AirSlot' + side + str(j),
        [(x, y + 0.002, z + 0.067 + j * 0.015) for x, y, z in zz],
        0.0019,
        m['temper'],
        dash,
        steps=6,
      )
    block(
      'ScuttleEnd' + side, (s * 0.746, 0.734, -0.585), (0.129, 0.3, 0.219), m['dash'], dash, 0.047
    )
  # Cross-car cushion behind the wheel, stopping short of the
  # column and the selector's turned bank of controls.
  block('KneeRoll', (-0.4, 0.627, -0.497), (0.566, 0.208, 0.218), m['satin'], dash, 0.053)
  for s, k, x, w in [(-1, 'Outer', -0.618, 0.13), (1, 'Inner', -0.138, 0.092)]:
    block('MeterJoin' + k, (x, 0.785, -0.49), (w, 0.242, 0.094), m['dash'], dash, 0.022)
  for i, (name, x, y, size) in enumerate(
    [
      ('Fog', -0.614, 0.693, 0.024),
      ('KeyRing', -0.188, 0.69, 0.029),
      ('Dimmer', -0.536, 0.671, 0.015),
    ]
  ):
    lathe(
      name,
      [(-0.47, size), (-0.392, size), (-0.385, size * 0.79), (-0.384, 0.005), (-0.436, 0.004)],
      m['black'],
      dash,
      axis=2,
      center=(x, y, 0),
      steps=32,
    )
    block(name + 'Slot', (x, y, -0.383), (0.004, 0.021, 0.004), m['trim'], dash, 0.001)
  # Stamp the three clutch/brake/throttle pads under the kneeboard.
  for j, (x, y, z, w, h) in enumerate(
    [
      (-0.547, 0.424, -0.583, 0.076, 0.056),
      (-0.424, 0.418, -0.608, 0.081, 0.057),
      (-0.283, 0.395, -0.602, 0.051, 0.141),
    ]
  ):
    rail(
      'PedalFork' + str(j),
      [(x, 0.617, -0.691), (x, 0.481, -0.628), (x, y, z)],
      0.012,
      m['steel'],
      dash,
    )
    block(
      'Pedal' + str(j), (x, y, z), (w, h, 0.022), m['rubber'], dash, 0.009, angles=(-0.347, 0, 0)
    )
    for i in range(4):
      v = (i - 1.5) * 0.011
      block(
        f'PadRib{j}{i}',
        (
          x + v if j == 2 else x,
          y if j == 2 else y + v,
          z + 0.011 if j == 2 else z + 0.011 - 0.361 * v,
        ),
        (0.004, 0.11, 0.004) if j == 2 else (0.06, 0.003, 0.004),
        m['piping'],
        dash,
        0.001,
        angles=(-0.347, 0, 0),
      )


def vent(name, where, xyz, m):
  disk = mount('Vent' + name, xyz, where)
  lathe(
    'Knurl' + name,
    [
      (-0.017, 0.05),
      (0.011, 0.047),
      (0.017, 0.043),
      (0.014, 0.039),
      (0.006, 0.038),
      (-0.01, 0.036),
      (-0.016, 0.004),
    ],
    m['satin'],
    disk,
    axis=2,
    steps=52,
  )
  lathe(
    'Mouth' + name,
    [(-0.013, 0.001), (-0.012, 0.041), (0.006, 0.039), (0.007, 0.0005)],
    m['gasket'],
    disk,
    axis=2,
    steps=32,
  )
  for j in range(3):
    a = pi * (0.5 + j * 2 / 3)
    rail(
      name + 'Blade' + str(j),
      [(cos(a) * d, sin(a) * d, 0.012 - 0.076 * d) for d in [0.002, 0.038]],
      0.0026,
      m['trim'],
      disk,
      steps=7,
    )
  lathe(
    'Ball' + name,
    [(0.007, 0.001), (0.009, 0.01), (0.015, 0.01), (0.019, 0.007), (0.018, 0.002)],
    m['dark'],
    disk,
    axis=2,
    steps=22,
  )


def boxes(dash, m):
  bins = mount('Bins', (0.425, 0.777, -0.458), dash)
  bins.rotation_euler.x = -0.318
  block('RightPad', (0, -0.048, -0.064), (0.586, 0.311, 0.166), m['satin'], bins, 0.037)
  block('Access', (0, 0.003, 0.019), (0.537, 0.158, 0.016), m['seal'], bins, 0.007)
  block('TopLid', (0, 0.002, 0.027), (0.374, 0.153, 0.028), m['dash'], bins, 0.012)
  block('TopGrip', (0, -0.014, 0.041), (0.099, 0.04, 0.012), m['gasket'], bins, 0.005)
  block('TopCatch', (0, -0.013, 0.047), (0.066, 0.023, 0.015), m['temper'], bins, 0.006)
  block(
    'BottomLid',
    (0, -0.142, -0.006),
    (0.495, 0.121, 0.037),
    m['leather'],
    bins,
    0.017,
    angles=(0.32, 0, 0),
  )
  block('DropLock', (0, -0.105, 0.018), (0.139, 0.023, 0.028), m['temper'], bins, 0.009)
  for side, s in [('L', -1), ('R', 1)]:
    x = 0.227 * s
    block('SquareOutlet' + side, (x, 0.005, 0.028), (0.068, 0.148, 0.027), m['temper'], bins, 0.013)
    block('SquareMouth' + side, (x, 0.012, 0.041), (0.057, 0.101, 0.012), m['gasket'], bins, 0.005)
    for k in range(6):
      block(
        f'Deflector{side}{k}',
        (x, 0.046 - 0.014 * k, 0.048),
        (0.055, 0.005, 0.011),
        m['trim'],
        bins,
        0.002,
        angles=(-0.375, 0, 0),
      )
    block('Slide' + side, (x, 0.013, 0.055), (0.026, 0.009, 0.011), m['dark'], bins, 0.003)
    block('Dial' + side, (x, -0.051, 0.039), (0.023, 0.023, 0.016), m['seal'], bins, 0.006)


def bank(dash, m):
  stack = mount('Stack', (-0.016, 0.726, -0.394), dash)
  stack.rotation_euler = local((-0.378, -0.173, 0))
  closed(
    'CenterBank',
    [
      [(w * u, y, z + d * v) for u, v in oval(38, 0.24)]
      for y, w, d, z in [
        (-0.208, 0.115, 0.072, -0.048),
        (-0.164, 0.128, 0.093, -0.076),
        (-0.12, 0.134, 0.099, -0.09),
        (0.045, 0.138, 0.106, -0.101),
        (0.11, 0.145, 0.119, -0.113),
        (0.163, 0.149, 0.111, -0.112),
        (0.178, 0.13, 0.097, -0.111),
      ]
    ],
    m['dash'],
    stack,
  )
  rail(
    'Coaming',
    [
      (0.116, -0.2, 0.009),
      (0.125, -0.157, 0.01),
      (0.134, -0.064, 0.001),
      (0.141, 0.103, 0.002),
      (0.149, 0.152, -0.016),
      (0.172, 0.169, -0.088),
    ],
    0.01,
    m['satin'],
    stack,
  )
  block('SwitchFace', (0, -0.008, 0.012), (0.246, 0.311, 0.018), m['temper'], stack, 0.008)
  vent('Inboard', stack, (-0.065, 0.083, 0.025), m)
  vent('Outside', dash, (-0.617, 0.801, -0.431), m)
  for i in range(2):
    y = 0.047 + 0.045 * i
    lathe(
      'Fan' + str(i),
      [
        (0.017, 0.019),
        (0.029, 0.021),
        (0.036, 0.019),
        (0.037, 0.016),
        (0.037, 0.001),
        (0.016, 0.001),
      ],
      m['leather'],
      stack,
      axis=2,
      center=(0.087, y, 0),
      steps=34,
    )
    block(
      'DialPointer' + str(i),
      (0.093, y + 0.011, 0.038),
      (0.002, 0.007, 0.002),
      m['cord'],
      stack,
      0.0006,
      angles=(0, 0, -0.463),
    )
  block('ControlStrip', (0.02, 0.135, 0.023), (0.166, 0.022, 0.01), m['gasket'], stack, 0.004)
  block('Hazards', (-0.023, 0.135, 0.028), (0.033, 0.014, 0.008), m['cherry'], stack, 0.003)
  block('FanLED', (0.018, 0.099, 0.024), (0.074, 0.019, 0.014), m['gloss'], stack, 0.005)
  block('Stereo', (-0.001, -0.058, 0.024), (0.201, 0.109, 0.021), m['gasket'], stack, 0.007)
  block('RadioWindow', (-0.004, -0.067, 0.035), (0.171, 0.032, 0.006), m['gloss'], stack, 0.002)
  block('TapeSlot', (-0.018, -0.022, 0.035), (0.126, 0.014, 0.004), m['black'], stack, 0.001)
  ink = Ink(0.044)
  ink.text('FM  90.1', -0.015, -0.066, 0.0095, aspect=0.54)
  ink.text('23', 0.016, 0.098, 0.011)
  for k, (y, n, w, offset) in enumerate(
    [
      (0.061, 4, 0.018, 0.021),
      (0.032, 8, 0.022, -0.024),
      (-0.096, 7, 0.025, -0.006),
      (-0.137, 3, 0.038, -0.009),
    ]
  ):
    for j in range(n):
      x = offset + (j - (n - 1) / 2) * w
      block(f'Tuner{k}Key{j}', (x, y, 0.034), (w - 0.003, 0.016, 0.015), m['satin'], stack, 0.003)
      if k == 2:
        ink.text(str(j + 1), x, y, 0.0053)
  ink.apply('Receiver', m['cord'], stack)
  for i, x in enumerate([-0.086, 0.074]):
    lathe(
      'RadioKnob' + str(i),
      [(0.028, 0.012), (0.042, 0.013), (0.045, 0.009), (0.044, 0.001), (0.028, 0.001)],
      m['temper'],
      stack,
      axis=2,
      center=(x, -0.023, 0),
      steps=26,
    )


def build(room, m):
  dash = mount('Dashboard', parent=room)
  pad(dash, m)
  boxes(dash, m)
  bank(dash, m)
