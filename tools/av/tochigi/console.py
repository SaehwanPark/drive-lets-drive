"""Gunmetal fascia, recessed tuner, five-speed hand control and console box."""

from math import cos, sin

from kit import block, lathe, material, mount, rail
from profiles import closed, oval, samples, stations
from stencil import Ink


def tunnel(room, m):
  node = mount('Spine', parent=room)
  top = stations(
    [
      (-0.668, 0.619, 0.134),
      (-0.548, 0.445, 0.115),
      (-0.472, 0.431, 0.111),
      (-0.391, 0.422, 0.111),
      (-0.18, 0.412, 0.103),
      (0.115, 0.422, 0.101),
      (0.287, 0.426, 0.094),
      (0.527, 0.473, 0.102),
    ]
  )
  rows = []
  for z in samples(-0.667, 0.527, 46):
    y, w = top(z)
    rows.append(
      [
        (w * u, 0.206 + (y - 0.206) * t, z)
        for u, t in [
          (-1, 0.001),
          (-0.977, 0.76),
          (-0.946, 0.911),
          (-0.90, 0.967),
          (-0.82, 0.994),
          (-0.57, 0.999),
          (0.56, 0.999),
          (0.83, 0.994),
          (0.907, 0.966),
          (0.951, 0.907),
          (0.98, 0.773),
          (1, 0.001),
          (0.97, 0),
          (-0.97, 0),
        ]
      ]
    )
  closed('CentralTunnel', rows, m['soot'], node)
  for side, s in [('L', -1), ('R', 1)]:
    rail(
      'SideRoll' + side,
      [(s * (top(z)[1] - 0.008), top(z)[0] - 0.013, z) for z in samples(-0.626, 0.526, 42)],
      0.0116,
      m['seat'],
      node,
      steps=14,
    )
    rail(
      'SideBead' + side,
      [(s * (top(z)[1] - 0.009), top(z)[0] - 0.003, z) for z in samples(-0.626, 0.526, 42)],
      0.0017,
      m['line'],
      node,
      steps=6,
    )
  block('ConsoleBox', (0, 0.446, 0.273), (0.194, 0.060, 0.344), m['seat'], node, 0.017)
  block('ArmrestSeal', (0, 0.476, 0.27), (0.199, 0.009, 0.348), m['seal'], node, 0.004)
  block('Rest', (0, 0.501, 0.267), (0.197, 0.049, 0.351), m['hide'], node, 0.022)
  block('Hasp', (0, 0.513, 0.112), (0.067, 0.021, 0.029), m['trim'], node, 0.006)
  block(
    'ConsoleTop', (0, 0.415, -0.15), (0.186, 0.03, 0.563), m['satin'], node, 0.014, (0.026, 0, 0)
  )
  block(
    'PennyTray', (0, 0.442, -0.375), (0.173, 0.023, 0.083), m['black'], node, 0.009, (0.097, 0, 0)
  )
  block(
    'PennyLid', (0, 0.452, -0.374), (0.161, 0.011, 0.067), m['satin'], node, 0.005, (0.097, 0, 0)
  )
  block('TrayPull', (0, 0.453, -0.343), (0.053, 0.006, 0.009), m['rim'], node, 0.002)
  block('ButtonWell', (0.031, 0.431, 0.033), (0.098, 0.017, 0.117), m['black'], node, 0.007)
  for i in range(4):
    block(
      'RockerSwitch' + str(i),
      (0.004 + 0.053 * (i % 2), 0.441, 0.004 + 0.052 * (i // 2)),
      (0.041, 0.011, 0.046),
      m['trim'],
      node,
      0.004,
      (-0.06, 0, 0),
    )
  block('ParkBoot', (-0.064, 0.433, -0.028), (0.052, 0.04, 0.279), m['black'], node, 0.016)
  rail(
    'Handbrake',
    [
      (-0.063, 0.44, 0.061),
      (-0.064, 0.448, 0.045),
      (-0.068, 0.467, -0.01),
      (-0.069, 0.493, -0.124),
      (-0.069, 0.51, -0.26),
    ],
    0.014,
    m['seat'],
    node,
    steps=16,
  )
  rail(
    'ParkGrip',
    [
      (-0.069, 0.491, -0.106),
      (-0.069, 0.494, -0.132),
      (-0.069, 0.509, -0.238),
      (-0.069, 0.509, -0.252),
    ],
    0.019,
    m['hide'],
    node,
    steps=18,
  )
  rail('ReleaseButton', [(-0.069, 0.509, -0.25), (-0.069, 0.512, -0.273)], 0.009, m['dark'], node)


def shift(room, m):
  node = mount('ConsoleGate', (0.026, 0.398, -0.229), room)
  block('GateSeal', (0, 0.032, 0), (0.134, 0.014, 0.184), m['gasket'], node, 0.0056)
  boot = []
  for y, w, d in [
    (0.039, 0.064, 0.087),
    (0.047, 0.061, 0.081),
    (0.054, 0.05, 0.064),
    (0.061, 0.055, 0.071),
    (0.073, 0.04, 0.051),
    (0.081, 0.035, 0.045),
    (0.089, 0.041, 0.05),
    (0.098, 0.026, 0.035),
    (0.108, 0.024, 0.029),
    (0.113, 0.018, 0.021),
  ]:
    row = []
    for x, z in oval(32, 0.56):
      fold = 1 + 0.081 * cos(7 * z + 4 * x + y * 53)
      row.append((x * w * fold, y + 0.004 * sin(x * 7 + z * 3), z * d * fold))
    boot.append(row)
  closed('Gaiter', boot, m['hide'], node)
  rail('GaiterEdge', [row[22] for row in boot], 0.00154, m['line'], node)
  # Centre of rotation is at the neck of the shift boot.
  lever = mount('Selector', (0, 0.104, 0), node)
  lathe(
    'SteelStick',
    [(-0.018, 0.003), (-0.018, 0.01), (0.065, 0.01), (0.064, 0.006)],
    m['iron'],
    lever,
    axis=1,
    steps=36,
  )
  lathe(
    'Pommel',
    [
      (-0.002, 0.009),
      (0.011, 0.014),
      (0.031, 0.016),
      (0.048, 0.022),
      (0.061, 0.024),
      (0.072, 0.022),
      (0.079, 0.017),
      (0.082, 0.012),
      (0.082, 0.0005),
      (0.079, 0.0005),
    ],
    m['seat'],
    lever,
    axis=1,
    steps=48,
  )
  mount('Knob', (0, 0.061, 0), lever)
  for i, x in enumerate([-0.008, 0, 0.008]):
    rail(
      'GatePath' + str(i),
      [(x, 0.0823, -0.007), (x, 0.0823, 0.007)],
      0.00061,
      m['line'],
      lever,
      steps=6,
    )
  rail('GatePathH', [(-0.008, 0.0824, 0), (0.008, 0.0824, 0)], 0.00064, m['line'], lever)


def fascia(room, m):
  node = mount('Stack', (0, 0.621, -0.628), room)
  node.rotation_euler.x = -0.519
  node.rotation_euler.z = 0.057
  rows = [
    [(w * u, v * h, z) for u, v in oval(48, 0.22)]
    for w, h, z in [
      (0.119, 0.201, -0.156),
      (0.117, 0.201, -0.044),
      (0.111, 0.201, -0.017),
      (0.108, 0.199, -0.008),
      (0.103, 0.192, -0.005),
    ]
  ]
  closed('StackFrame', rows, m['seat'], node)
  block('Gunmetal', (0, -0.003, -0.008), (0.201, 0.38, 0.025), m['satin'], node, 0.012)
  block('VentWell', (0, 0.136, 0.005), (0.186, 0.099, 0.015), m['black'], node, 0.007)
  block('Clock', (0, 0.168, 0.012), (0.062, 0.018, 0.005), m['gasket'], node, 0.002)
  clock = Ink(0.0153)
  clock.text('1:02', 0, 0.168, 0.0104, aspect=0.572)
  clock.apply('DigitalTime', m['amber'], node)
  for i in range(7):
    y = 0.094 + i * 0.009
    block(
      'Flap' + str(i), (0, y, 0.013), (0.175, 0.0036, 0.013), m['trim'], node, 0.0015, (-0.26, 0, 0)
    )
  for i in range(5):
    block(
      'FasciaWeb' + str(i),
      (-0.064 + i * 0.032, 0.122, 0.014),
      (0.003, 0.06, 0.012),
      m['black'],
      node,
      0.001,
    )
  for i, x in enumerate([-0.05, 0.05]):
    block('Adjuster' + str(i), (x, 0.117, 0.02), (0.024, 0.009, 0.013), m['dark'], node, 0.003)
  for i, (y, h) in enumerate([(0.049, 0.056), (-0.005, 0.036), (-0.071, 0.082), (-0.14, 0.034)]):
    block('DIN' + str(i), (0, y, 0.005), (0.182, h, 0.013), m['black'], node, 0.006)
  for i, (x, y, r) in enumerate(
    [
      (-0.069, 0.053, 0.018),
      (0.069, 0.053, 0.018),
      (-0.067, -0.059, 0.018),
      (0.067, -0.059, 0.018),
      (-0.072, -0.004, 0.011),
      (0.067, -0.004, 0.01),
    ]
  ):
    for j, (a, d, mat) in enumerate(
      [(1.16, 0.012, 'rim'), (1, 0.015, 'seal'), (0.889, 0.025, 'trim')]
    ):
      lathe(
        'Dial' + str(i) + str(j),
        [
          (d - 0.004, r * 0.056),
          (d - 0.004, r * a),
          (d + 0.004, r * a),
          (d + 0.007, r * 0.821 * a),
          (d + 0.007, r * 0.041),
        ],
        m[mat],
        node,
        axis=2,
        center=(x, y, 0),
        steps=28,
      )
    block(
      'Notch' + str(i),
      (x, y + r * 0.61, 0.032),
      (0.0023, r * 0.36, 0.002),
      m['ivory'],
      node,
      0.00073,
    )
  block('Cassette', (0, -0.004, 0.013), (0.09, 0.017, 0.005), m['gasket'], node, 0.002)
  rail('LipTape', [(-0.042, -0.01, 0.016), (0.042, -0.01, 0.016)], 0.001, m['rim'], node)
  for k, y in enumerate([0.033, -0.042, -0.105]):
    for j in range(5):
      x = (j - 2) * 0.019
      block(f'Key{k}_{j}', (x, y, 0.014), (0.017, 0.014, 0.011), m['trim'], node, 0.003)
      letters = Ink(0.0199)
      letters.text(
        [['FAN', 'B', 'F', 'MODE', 'AC'][j], str(j + 1), ['6', '7', '8', 'FM', 'AM'][j]][k],
        x,
        y,
        0.00437,
        aspect=0.557,
      )
      letters.apply(f'Index{k}_{j}', m['ivory'], node)
  for k, y in enumerate([0.057, -0.073]):
    block(f'VFD{k}', (0, y, 0.013), (0.087, 0.021, 0.004), m['gasket'], node, 0.0016)
    letters = Ink(0.0155)
    letters.text(['AUTO 20 AC', 'FM 82.5'][k], 0, y, 0.0106, aspect=0.579, slope=0.094)
    letters.apply(f'LED{k}', m['amber'], node)
  block('Ashtray', (0, -0.14, 0.014), (0.164, 0.031, 0.009), m['satin'], node, 0.004)
  block('Handhold', (0, -0.141, 0.019), (0.045, 0.005, 0.007), m['iron'], node, 0.002)


def build(room, m):
  m.update(
    satin=material('BrushedGraphite', 0x767373, 0.375, 0.526),
    amber=material('Fluorescent', 0xD47137, 0.284, 0.12, 0xB14314),
    ivory=material('Lettering', 0xD2CDC1, 0.572, 0.013, 0x493023),
  )
  tunnel(room, m)
  shift(room, m)
  fascia(room, m)
