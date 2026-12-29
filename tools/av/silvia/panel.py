"""A sweeping instrument panel, five individual round registers and a DIN bay."""

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples, smooth
from stencil import Ink


def upper(room, m):
  # Retract the central shelf behind the three instruments on the left.
  profile = [
    (-0.715, 0.677),
    (-0.797, 0.805),
    (-0.83, 0.862),
    (-0.791, 0.872),
    (-0.648, 0.871),
    (-0.556, 0.859),
    (-0.493, 0.832),
    (-0.46, 0.808),
    (-0.446, 0.779),
    (-0.445, 0.735),
    (-0.45, 0.717),
    (-0.481, 0.698),
    (-0.511, 0.675),
    (-0.601, 0.66),
  ]
  rows = []
  for x in sorted({*samples(-0.738, 0.738, 34), -0.534, -0.519, -0.184, -0.172}):
    gap = smooth((0.206 - abs(x + 0.351)) / 0.024)
    tip = 0.044 * smooth((abs(x) - 0.563) / 0.195)
    arc = 0.031 * (x / 0.74) ** 2
    rows.append(
      [
        (x, y - 0.71 * tip, z - arc - 0.092 * gap * smooth((z + 0.637) / 0.114) + tip)
        for z, y in profile
      ]
    )
  closed('Dashboard', rows, m['grain'], room)
  closed(
    'KneePad',
    [
      [
        (x, y, z - (0.054 if -0.541 < x < -0.155 else 0))
        for y, z in [
          (0.502, -0.716),
          (0.524, -0.521),
          (0.561, -0.47),
          (0.661, -0.444),
          (0.692, -0.46),
          (0.703, -0.489),
          (0.732, -0.602),
          (0.703, -0.703),
        ]
      ]
      for x in [
        -0.739,
        -0.713,
        -0.577,
        -0.55,
        -0.521,
        -0.372,
        -0.218,
        -0.172,
        -0.137,
        0.016,
        0.236,
        0.569,
        0.693,
        0.735,
      ]
    ],
    m['side'],
    room,
  )
  block(
    'LowerGlove',
    (0.413, 0.606, -0.487),
    (0.495, 0.13, 0.067),
    m['grain'],
    room,
    0.023,
    (-0.181, 0, 0),
  )
  block('HandleRebate', (0.397, 0.642, -0.445), (0.119, 0.03, 0.018), m['gasket'], room, 0.008)
  block('GlovePull', (0.397, 0.64, -0.436), (0.1, 0.017, 0.018), m['trim'], room, 0.005)
  rail(
    'PassengerBag',
    [(0.354 + u * 0.184, 0.869 - 0.013 * v, -0.64 + 0.081 * v) for u, v in oval(48, 0.386)],
    0.0017,
    m['seal'],
    room,
  )
  rail(
    'SplitDash',
    [(x, 0.687, -0.469 - 0.023 * x * x) for x in samples(0.147, 0.695, 25)],
    0.002,
    m['gasket'],
    room,
  )
  for i, x in enumerate([-0.613, 0.608]):
    pad = mount('Defrost' + str(i), (x, 0.84, -0.631), room)
    pad.rotation_euler.x = -1.505
    block('DefrostEdge' + str(i), (0, 0, 0), (0.117, 0.067, 0.018), m['seal'], pad, 0.008)
    for j in range(5):
      block(
        f'DemistSlot{i}{j}',
        (0, 0.01 * (j - 2), 0.011),
        (0.085 - 0.004 * abs(j - 2), 0.004, 0.005),
        m['gasket'],
        pad,
        0.001,
      )
  for i, x in enumerate([-0.496, 0, 0.496]):
    block(
      f'Mist{i}', (x, 0.869 - 0.021 * abs(x), -0.751), (0.389, 0.01, 0.037), m['seal'], room, 0.004
    )
    for j in [-1, 1]:
      block(
        f'ScreenSlot{i}{j}',
        (x, 0.875 - 0.021 * abs(x), -0.751 + 0.006 * j),
        (0.367, 0.004, 0.005),
        m['gasket'],
        room,
        0.001,
      )


def vent(room, x, y, z, angle, name, m):
  pod = mount('Outlet' + name, (x, y, z), room)
  pod.rotation_euler.z = angle
  for key, shape, mat in [
    (
      'Ring',
      [
        (-0.047, 0.024),
        (-0.041, 0.053),
        (-0.026, 0.057),
        (-0.005, 0.053),
        (0.006, 0.045),
        (0.006, 0.043),
        (0.001, 0.041),
        (-0.024, 0.039),
      ],
      'grain',
    ),
    (
      'Silver',
      [(-0.003, 0.043), (0.006, 0.046), (0.008, 0.044), (0.007, 0.04), (0.003, 0.039)],
      'alloy',
    ),
    (
      'Felt',
      [
        (-0.03, 0.001),
        (-0.029, 0.042),
        (0.004, 0.04),
        (0.004, 0.036),
        (-0.018, 0.033),
        (-0.019, 0.001),
      ],
      'gasket',
    ),
  ]:
    lathe(key + name, shape, m[mat], pod, axis=2, steps=44)
  for i in range(-2, 3):
    width = (0.036**2 - (0.0135 * i) ** 2) ** 0.5
    block(
      f'Vent{name}Slat{i}',
      (0, 0.0135 * i, -0.003),
      (2 * width, 0.003, 0.017),
      m['trim'],
      pod,
      0.0012,
      (-0.138, 0, 0),
    )
  for i in [-1, 1]:
    block(
      f'Vent{name}Rib{i}', (0.026 * i, 0, -0.011), (0.004, 0.052, 0.012), m['grain'], pod, 0.001
    )
  block('Slider' + name, (0, 0, 0.003), (0.019, 0.007, 0.011), m['grain'], pod, 0.002)


def controls(room, m):
  console = mount('Stack', (0, 0.562, -0.361), room)
  console.rotation_euler.x = -0.457
  block('StackSurround', (0, 0, -0.058), (0.247, 0.313, 0.113), m['alloy'], console, 0.024)
  block('DinPocket', (0, 0.044, -0.009), (0.189, 0.186, 0.019), m['gasket'], console, 0.007)
  block('Blanking', (0, 0.105, 0.004), (0.179, 0.054, 0.014), m['grain'], console, 0.005)
  block('Tray', (0, 0.025, 0.006), (0.178, 0.008, 0.026), m['trim'], console, 0.003)
  block('Climate', (0, -0.011, 0.007), (0.183, 0.064, 0.014), m['seal'], console, 0.004)
  block('LiquidCrystal', (0, 0.003, 0.016), (0.104, 0.021, 0.006), m['lcd'], console, 0.002)
  labels = Ink(0.022)
  labels.text('AUTO    22.5', 0, 0.003, 0.008, weight=0.12)
  labels.apply('Setting', m['gasket'], console)
  for i in range(2):
    block(
      'Recirc' + str(i),
      (-0.069, -0.003 + 0.013 * i, 0.017),
      (0.028, 0.01, 0.008),
      m['trim'],
      console,
      0.002,
    )
  legends = Ink(0.026)
  for i, title in enumerate(['VENT', 'FAN', 'MODE', 'A/C', 'OFF', 'AUTO']):
    x = -0.074 + 0.0296 * i
    block('AC' + str(i), (x, -0.029, 0.019), (0.028, 0.018, 0.008), m['grain'], console, 0.002)
    legends.text(title, x, -0.029, 0.006, aspect=0.621)
  legends.apply('PanelPrint', m['face'], console)
  for x, y, r, mat, key in [
    (0.071, 0.004, 0.016, 'grain', 'Temp'),
    (-0.065, -0.085, 0.021, 'trim', 'Outlet'),
    (0, -0.085, 0.016, 'grain', 'Heat'),
    (0.064, -0.085, 0.021, 'needle', 'Hazard'),
  ]:
    lathe(
      key + 'Cup',
      [(0, 0.001), (0, r + 0.004), (0.009, r + 0.003), (0.014, r), (0.012, 0.001)],
      m['gasket'],
      console,
      axis=2,
      center=(x, y, 0),
      steps=32,
    )
    lathe(
      key + 'Button',
      [(0.009, 0.001), (0.011, r * 0.92), (0.021, r * 0.953), (0.023, r * 0.837), (0.023, 0.001)],
      m[mat],
      console,
      axis=2,
      center=(x, y, 0),
      steps=32,
    )
  rail(
    'HazardSymbol',
    [
      (0.064, -0.075, 0.024),
      (0.053, -0.092, 0.024),
      (0.075, -0.092, 0.024),
      (0.064, -0.075, 0.024),
    ],
    0.0013,
    m['face'],
    console,
    steps=6,
  )


def build(room, m):
  upper(room, m)
  for x, y, z, r, key in [
    (-0.646, 0.743, -0.423, 0.231, 'Driver'),
    (-0.11, 0.772, -0.42, 0.051, 'One'),
    (0, 0.772, -0.419, 0, 'Two'),
    (0.11, 0.772, -0.42, -0.061, 'Three'),
    (0.636, 0.746, -0.424, -0.247, 'Passenger'),
  ]:
    vent(room, x, y, z, r, key, m)
  controls(room, m)
