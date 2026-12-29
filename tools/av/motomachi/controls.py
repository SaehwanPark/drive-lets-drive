"""Four-spoke wheel, parking lever and a short six-speed gate."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink


def column(cabin, spec, m):
  # A rim centreline matches the gameplay palm and steering-ratio datum.
  axle = mount('Column', (0, -spec['drop'], -0.54), cabin)
  axle.rotation_euler.x = -0.201
  block('Shroud', (0, -0.031, -0.144), (0.162, 0.098, 0.177), m['dash'], axle, 0.031)
  lathe(
    'ClockSpring',
    [
      (-0.126, 0.051),
      (-0.078, 0.059),
      (-0.063, 0.063),
      (-0.048, 0.063),
      (-0.046, 0.056),
      (-0.018, 0.058),
      (-0.009, 0.014),
      (-0.076, 0.012),
    ],
    m['temper'],
    axle,
    axis=2,
    steps=56,
  )
  for s, key in [(-1, 'Dip'), (1, 'Washer')]:
    rail(
      key + 'Arm',
      [(s * 0.052, 0.002, -0.101), (s * 0.117, 0.025, -0.089), (s * 0.199, 0.031, -0.073)],
      0.011,
      m['temper'],
      axle,
    )
    lathe(
      key + 'Paddle',
      [
        (s * x, r)
        for x, r in [
          (0.117, 0.008),
          (0.131, 0.015),
          (0.182, 0.016),
          (0.185, 0.015),
          (0.208, 0.016),
          (0.214, 0.011),
          (0.215, 0.002),
          (0.117, 0.002),
        ]
      ],
      m['satin'],
      axle,
      center=(0, 0.031, -0.072),
      steps=32,
    )
    for j in range(4):
      lathe(
        f'{key}Line{j}',
        [
          (s * (0.185 + j * 0.004 + d), r)
          for d, r in [(0, 0.015), (0.0001, 0.0165), (0.002, 0.0165), (0.002, 0.015)]
        ],
        m['temper'],
        axle,
        center=(0, 0.031, -0.072),
        steps=22,
      )
    card = mount(key + 'Print', (0.159 * s, 0.037, -0.058), axle)
    card.rotation_euler.x = -0.42
    ink = Ink(0.001)
    ink.text('OFF' if s < 0 else 'LO', 0, 0, 0.0057)
    ink.apply(key + 'Word', m['cord'], card)
  return mount('Handwheel', parent=axle)


def leather(wheel, r, m):
  def roll(t, u, v):
    width = 0.0168 + 0.0024 * cos(2 * t) ** 6
    return (r + u * width) * cos(t), (r + u * width) * sin(t), v * 0.0196

  circle = samples(-pi, pi, 151)
  sheet(
    'WheelHide',
    [[roll(t, u, v) for u, v in oval(24, 0.88)] for t in circle],
    m['leather'],
    wheel,
    wrap=True,
    flip=True,
  )
  for i, a in enumerate([-0.643, 0.642, 2.499, 3.79, 4.277, 5.149]):
    rail(
      'WrapJoint' + str(i),
      [roll(a, u, v) for u, v in oval(26, 0.88) + [(1, 0)]],
      0.00098,
      m['gasket'],
      wheel,
      steps=6,
    )
  for i, (a, b) in enumerate(
    [
      (0.20, pi - 0.2),
      (pi + 0.068, pi * 1.173),
      (pi * 1.314, pi * 1.685),
      (pi * 1.826, tau - 0.068),
    ]
  ):
    rail(
      'CrossThread' + str(i),
      [
        roll(t, -0.825 - 0.051 * (-1) ** j, 0.647 + 0.09 * (-1) ** j)
        for j, t in enumerate(samples(a, b, round((b - a) * 68)))
      ],
      0.00082,
      m['piping'],
      wheel,
      steps=5,
    )
  for key, s in [('L', -1), ('R', 1)]:
    closed(
      'Thumb' + key,
      [
        [(s * x, y + h * u, z + d * v) for u, v in oval(26, 0.668)]
        for x, y, z, h, d in [
          (0.049, 0.006, -0.006, 0.052, 0.022),
          (0.09, 0.023, -0.004, 0.038, 0.025),
          (0.125, 0.025, -0.006, 0.023, 0.022),
          (0.146, 0.025, -0.001, 0.02, 0.019),
          (0.161, 0.021, 0, 0.025, 0.017),
          (0.174, 0.016, 0.002, 0.033, 0.015),
        ]
      ],
      m['satin'],
      wheel,
    )
    closed(
      'SparBottom' + key,
      [
        [(s * (x + h * u * 0.704), y + h * u * 0.708, z + d * v) for u, v in oval(24, 0.675)]
        for x, y, z, h, d in [
          (0.048, -0.05, -0.017, 0.035, 0.02),
          (0.081, -0.081, -0.006, 0.023, 0.022),
          (0.107, -0.109, -0.003, 0.017, 0.019),
          (0.121, -0.126, 0.001, 0.021, 0.016),
        ]
      ],
      m['satin'],
      wheel,
    )
    rail(
      'SpokeGroove' + key,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.112, 0.052, -0.001),
          (0.113, 0.043, 0.013),
          (0.114, 0.024, 0.019),
          (0.112, 0.004, 0.011),
          (0.113, 0.001, -0.002),
        ]
      ],
      0.0014,
      m['gasket'],
      wheel,
      steps=7,
    )
  closed(
    'AirBagCover',
    [
      [(u * w * (1 + 0.103 * v), y + h * v - 0.011, z) for u, v in oval(52, 0.512)]
      for w, h, y, z in [
        (0.073, 0.06, -0.009, -0.041),
        (0.107, 0.076, -0.01, -0.019),
        (0.111, 0.079, -0.012, 0.004),
        (0.106, 0.078, -0.014, 0.024),
        (0.098, 0.074, -0.014, 0.032),
        (0.08, 0.063, -0.011, 0.038),
        (0.04, 0.04, -0.009, 0.04),
      ]
    ],
    m['temper'],
    wheel,
  )
  rail(
    'Flap',
    [
      (x, -0.015, z)
      for x, z in [
        (-0.103, 0.028),
        (-0.081, 0.038),
        (-0.026, 0.04),
        (0.028, 0.04),
        (0.081, 0.038),
        (0.103, 0.028),
      ]
    ],
    0.0016,
    m['piping'],
    wheel,
  )
  lathe(
    'Roundel',
    [
      (0.039, 0.022),
      (0.042, 0.023),
      (0.043, 0.021),
      (0.043, 0.019),
      (0.042, 0.001),
      (0.038, 0.001),
    ],
    m['satin'],
    wheel,
    axis=2,
    center=(0, -0.015, 0),
    steps=38,
  )
  stamp = Ink(0.044)
  stamp.text('P', 0, -0.015, 0.022, slope=0.147)
  stamp.apply('CenterLetter', m['cord'], wheel)
  ink = Ink(0.041)
  ink.text('SRS', 0, -0.049, 0.005)
  ink.text('AIRBAG', 0, -0.057, 0.005)
  ink.apply('SRSPrint', m['piping'], wheel)


def lever(room, m):
  case = mount('Transmission', parent=room)
  closed(
    'ArmConsole',
    [
      [(x * w, y + h * v, z) for x, v in oval(34, 0.39)]
      for z, w, y, h in [
        (-0.372, 0.135, 0.518, 0.105),
        (-0.246, 0.128, 0.499, 0.08),
        (-0.087, 0.126, 0.479, 0.08),
        (0.096, 0.122, 0.477, 0.077),
        (0.253, 0.119, 0.479, 0.076),
        (0.328, 0.118, 0.477, 0.076),
        (0.388, 0.113, 0.437, 0.054),
        (0.569, 0.106, 0.408, 0.059),
      ]
    ],
    m['temper'],
    case,
  )
  block(
    'ConsoleBox',
    (0, 0.537, 0.312),
    (0.216, 0.069, 0.296),
    m['satin'],
    case,
    0.028,
    angles=(0.057, 0, 0),
  )
  block('ConsoleLatch', (-0.031, 0.568, 0.22), (0.075, 0.014, 0.042), m['dash'], case, 0.006)
  block('TrayEdge', (0.039, 0.553, 0.09), (0.118, 0.011, 0.084), m['gasket'], case, 0.005)
  block('TrayLid', (0.039, 0.557, 0.09), (0.11, 0.01, 0.078), m['satin'], case, 0.004)
  pedestal = mount('Gate', (0.021, 0.552, -0.081), case)
  pedestal.rotation_euler.x = 0.076
  lathe(
    'BootCollar',
    [
      (-0.009, 0.083),
      (0.007, 0.09),
      (0.014, 0.089),
      (0.016, 0.084),
      (0.014, 0.079),
      (-0.009, 0.075),
    ],
    m['black'],
    pedestal,
    axis=1,
    steps=56,
  )
  closed(
    'Bellows',
    [
      [((r + 0.004 * u * v) * u, y, (r + 0.008 * u * v) * v) for u, v in oval(36, 0.867)]
      for y, r in [
        (0.008, 0.086),
        (0.021, 0.078),
        (0.033, 0.077),
        (0.041, 0.063),
        (0.038, 0.058),
        (0.05, 0.053),
        (0.052, 0.048),
        (0.051, 0.032),
        (0.061, 0.031),
      ]
    ],
    m['leather'],
    pedestal,
  )
  stick = mount('Selector', (0, 0.017, 0), pedestal)
  lathe(
    'Shaft',
    [(0.014, 0.011), (0.05, 0.013), (0.063, 0.015), (0.106, 0.012), (0.109, 0.001), (0.025, 0.001)],
    m['steel'],
    stick,
    axis=1,
    steps=24,
  )
  lock = mount('LiftRing', (0, 0.062, 0), stick)
  lathe(
    'ReverseCollar',
    [
      (0, 0.015),
      (0.001, 0.021),
      (0.007, 0.022),
      (0.01, 0.018),
      (0.023, 0.017),
      (0.024, 0.013),
      (0, 0.012),
    ],
    m['temper'],
    lock,
    axis=1,
    steps=28,
  )
  head = mount('Knob', (0, 0.124, 0), stick)
  lathe(
    'KnobHide',
    [
      (-0.041, 0.015),
      (-0.033, 0.02),
      (-0.013, 0.023),
      (0.004, 0.03),
      (0.014, 0.031),
      (0.023, 0.029),
      (0.028, 0.023),
      (0.03, 0.017),
      (0.03, 0.001),
      (-0.031, 0.002),
    ],
    m['satin'],
    head,
    axis=1,
    steps=46,
  )
  face = mount('GatePlate', (0, 0.0308, 0), head)
  face.rotation_euler.x = -pi * 0.5
  pat = Ink(0.0002)
  pat.line((-0.012, 0), (0.012, 0), 0.00084)
  for i in range(4):
    x = i * 0.008 - 0.012
    if i < 3:
      pat.text(str(1 + 2 * i), x, 0.007, 0.0043)
    pat.text(str(2 + 2 * i) if i < 3 else 'R', x, -0.007, 0.0043)
    pat.line((x, -0.0034), (x, 0.0034 if i < 3 else 0), 0.00087)
  pat.apply('ShiftPattern', m['cord'], face)
  rail(
    'ParkingBoot',
    [(-0.085, 0.521, 0.262), (-0.085, 0.559, 0.129), (-0.085, 0.568, 0.051)],
    0.026,
    m['dash'],
    case,
  )
  rail(
    'ParkingBrake',
    [(-0.085, 0.561, 0.132), (-0.092, 0.581, 0.026), (-0.099, 0.609, -0.099)],
    0.017,
    m['satin'],
    case,
    steps=21,
  )
  rail('ReleaseButton', [(-0.099, 0.609, -0.099), (-0.1, 0.613, -0.119)], 0.01, m['steel'], case)


def build(cabin, room, spec, m):
  leather(column(cabin, spec, m), spec['rim'], m)
  lever(room, m)
