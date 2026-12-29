"""Low moulding below the windscreen and the driver-side instrument hood."""

from math import cos, sin

from kit import block, lathe, material, mount, rail

from .section import SIDES, section, smooth, steps


def line(x):
  # The central vents climb towards the instrument shroud.
  d = abs(x) / 0.739
  c = smooth((x + 0.216) / 0.366) * smooth((0.654 - x) / 0.153)
  r = 0.958 + 0.035 * c - 0.047 * d**5
  front = -0.983 + 0.125 * d * d
  edge = -0.52 + 0.031 * d * d
  return [
    (x, y, z)
    for y, z in [
      (0.535, -0.797),
      (0.765, front + 0.01),
      (0.891 - 0.024 * d, front),
      (0.904 - 0.024 * d, front + 0.018),
      (r - 0.026, front + 0.142),
      (r - 0.004, -0.734),
      (r, -0.679),
      (r - 0.002, -0.603),
      (r - 0.011, edge - 0.035),
      (r - 0.025, edge - 0.012),
      (r - 0.056, edge),
      (0.81, edge + 0.012),
      (0.76, edge + 0.026),
      (0.732, edge + 0.028),
      (0.695, edge + 0.01),
      (0.638, -0.54),
      (0.529, -0.589),
      (0.502, -0.627),
    ]
  ]


def molding(root, m):
  profile = [line(x) for x in steps(-0.732, 0.732, 69)]
  section('CrashPad', profile, m['grain'], root, soft=True)
  for j in (8, 12):
    rail('DashJoin' + str(j), [row[j] for row in profile], 0.0024, m['seal'], root)
  for key, s in SIDES:
    path = [(s * x, 0.914 - 0.022 * x * x, -0.853 + 0.051 * x * x) for x in steps(0.093, 0.697, 18)]
    rail('Demist' + key, path, 0.009, m['seal'], root)
    block('EndCap' + key, (s * 0.705, 0.697, -0.644), (0.072, 0.414, 0.309), m['seat'], root, 0.034)
    # Side register and the small duct in the return.
    x = s * 0.642
    block('SideShell' + key, (x, 0.822, -0.477), (0.116, 0.185, 0.055), m['seat'], root, 0.025)
    block('SideVent' + key, (x, 0.825, -0.449), (0.086, 0.139, 0.018), m['seal'], root, 0.008)
    for j in range(8):
      block(
        'SideSlat' + key + str(j),
        (x, 0.767 + 0.016 * j, -0.438),
        (0.074, 0.005, 0.016),
        m['trim'],
        root,
        0.002,
        (0.16, 0, 0),
      )
    block('Tab' + key, (x, 0.83, -0.426), (0.023, 0.009, 0.015), m['grain'], root, 0.003)
    for j in range(3):
      block(
        'QuarterVent' + key + str(j),
        (x, 0.913 + j * 0.009, -0.505 - j * 0.011),
        (0.064, 0.005, 0.019),
        m['seal'],
        root,
        0.002,
        (0.498, 0, 0),
      )
  block(
    'Airbag',
    (-0.362, 0.829, -0.478),
    (0.433, 0.185, 0.079),
    m['grain'],
    root,
    0.038,
    (-0.119, 0, 0),
  )
  block(
    'BinSeal',
    (-0.354, 0.647, -0.474),
    (0.443, 0.173, 0.043),
    m['gasket'],
    root,
    0.018,
    (-0.139, 0, 0),
  )
  block(
    'Glovebox',
    (-0.354, 0.65, -0.445),
    (0.431, 0.168, 0.057),
    m['seat'],
    root,
    0.022,
    (-0.139, 0, 0),
  )
  block('LatchWell', (-0.358, 0.687, -0.408), (0.094, 0.028, 0.011), m['gasket'], root, 0.005)
  block('LatchGrip', (-0.358, 0.692, -0.403), (0.078, 0.018, 0.017), m['trim'], root, 0.006)
  block('KneeBolster', (0.383, 0.657, -0.464), (0.447, 0.194, 0.116), m['seat'], root, 0.052)
  for i in range(3):
    block(
      'KneeSwitch' + str(i),
      (0.543 + i * 0.032, 0.712, -0.397),
      (0.026, 0.045, 0.033),
      m['trim'],
      root,
      0.006,
    )


def binnacle(root, m):
  # Deep arched visor around the printed faces. The hidden return is
  # short enough that the hood remains beyond the dial glass.
  rows = []
  for x in steps(-0.216, 0.216, 54):
    f = abs(x) / 0.216
    h = 1.027 - 0.084 * f**4
    lip = -0.351 - 0.019 * f * f
    rows.append(
      [
        (0.34 + x, y, z)
        for y, z in [
          (0.958, -0.698),
          (h - 0.023, -0.529),
          (h - 0.007, lip - 0.111),
          (h, lip - 0.049),
          (h - 0.001, lip - 0.018),
          (h - 0.005, lip - 0.006),
          (h - 0.013, lip),
          (h - 0.023, lip - 0.001),
          (h - 0.028, lip - 0.026),
          (h - 0.029, lip - 0.109),
          (0.883, -0.523),
          (0.836, -0.504),
        ]
      ]
    )
  section('ClusterHood', rows, m['grain'], root, soft=True)
  rail('HoodStitch', [r[7] for r in rows], 0.0018, m['trim'], root)
  block('ClusterToe', (0.34, 0.794, -0.444), (0.421, 0.046, 0.115), m['trim'], root, 0.018)
  for side, s in SIDES:
    block(
      'Cheek' + side,
      (0.34 + s * 0.185, 0.88, -0.43),
      (0.056, 0.157, 0.109),
      m['grain'],
      root,
      0.025,
    )
  block(
    'StalkSeat',
    (0.348, 0.788, -0.327),
    (0.108, 0.085, 0.182),
    m['trim'],
    root,
    0.032,
    (-0.384, 0, 0),
  )


def vents(root, m):
  top = mount('Heater', parent=root)
  block(
    'VentIsland',
    (-0.003, 0.858, -0.455),
    (0.284, 0.227, 0.061),
    m['grain'],
    top,
    0.026,
    (-0.116, 0, 0),
  )
  for key, s in SIDES:
    x = -0.014 + s * 0.055
    rows = []
    for u in steps(-0.051, 0.051, 12):
      a = x + u
      h = 0.962 - 0.048 * smooth((-a + 0.012) / 0.117)
      rows.append([(a, 0.855, -0.427), (a, 0.856, -0.417), (a, h - 0.009, -0.431), (a, h, -0.449)])
    section('Opening' + key, rows, m['gasket'], top, soft=True)
    for j in range(6):
      z = -0.412 - j * 0.00275
      y = 0.863 + j * 0.015
      left = max(x - 0.048, -0.092 + 0.023 * (j - 2)) if s < 0 and j > 2 else x - 0.048
      right = x + 0.048
      if right - left > 0.01:
        block(
          'Vane' + key + str(j),
          ((left + right) / 2, y, z),
          (right - left, 0.005, 0.017),
          m['trim'],
          top,
          0.0018,
          (-0.107, 0, 0),
        )
    block('Knurl' + key, (x, 0.878, -0.401), (0.024, 0.009, 0.011), m['seat'], top, 0.003)
  block('Roller', (0.113, 0.9, -0.413), (0.017, 0.064, 0.018), m['trim'], top, 0.008)
  block('ClockWell', (-0.025, 0.815, -0.409), (0.135, 0.036, 0.033), m['gasket'], top, 0.012)
  block('Clock', (-0.025, 0.815, -0.393), (0.079, 0.029, 0.007), m['lcd'], top, 0.003)
  for i in (-1, 1):
    block(
      'ClockKey' + str(i),
      (-0.025 + i * 0.057, 0.819, -0.391),
      (0.019, 0.014, 0.011),
      m['trim'],
      top,
      0.003,
    )
  lathe(
    'Warning',
    [(0, 0.016), (0.009, 0.017), (0.01, 0.001), (0, 0.001)],
    m['caliper'],
    top,
    axis=2,
    center=(0.082, 0.82, -0.411),
    steps=24,
  )


def center(root, m):
  base = mount('Stack', (0, 0.765, -0.403), root)
  base.rotation_euler.x = -0.181
  block('Surround', (0, -0.133, -0.048), (0.262, 0.34, 0.11), m['seat'], base, 0.03)
  block('Climate', (0, -0.029, 0.003), (0.226, 0.079, 0.017), m['seal'], base, 0.008)
  block('PanelLCD', (-0.022, -0.021, 0.014), (0.092, 0.036, 0.006), m['lcd'], base, 0.002)
  for j in range(6):
    for k in (0, 1):
      block(
        'ACButton' + str(j) + str(k),
        (-0.098 + 0.019 * k, -0.002 - 0.0102 * j, 0.015),
        (0.016, 0.008, 0.008),
        m['trim'],
        base,
        0.002,
      )
  for i in range(5):
    x = -0.055 + i * 0.01
    block(
      'Blower' + str(i),
      (x, -0.029 + 0.001 * i, 0.0175),
      (0.007, 0.003 + 0.002 * i, 0.0007),
      m['phosphor'],
      base,
    )
  for i in range(7):
    a = 1.1 * i / 6
    block(
      'Preset' + str(i),
      (0.078 + 0.026 * cos(a + 1.07), -0.026 + 0.026 * sin(a + 1.07), 0.014),
      (0.002, 0.002, 0.003),
      m['reflector'],
      base,
    )
  for j in range(5):
    block(
      'ClimateKey' + str(j),
      (-0.056 + j * 0.017, -0.053, 0.016),
      (0.014, 0.014, 0.009),
      m['trim'],
      base,
      0.003,
    )
  for i, r in enumerate((0.023, 0.012)):
    x = 0.079 - 0.037 * i
    lathe(
      'ACDial' + str(i),
      [(0.01, r), (0.025, r), (0.028, r - 0.004), (0.028, 0.0005), (0.011, 0.0005)],
      m['trim'],
      base,
      axis=2,
      center=(x, -0.026, 0),
      steps=36,
    )
    block(
      'Slash' + str(i), (x, -0.026 + r - 0.006, 0.029), (0.002, 0.009, 0.001), m['reflector'], base
    )
  block('DIN', (0, -0.133, 0.012), (0.212, 0.11, 0.026), m['gasket'], base, 0.008)
  block('DINBlank', (0, -0.134, 0.024), (0.19, 0.094, 0.012), m['trim'], base, 0.005)
  block('Drawer', (0, -0.229, 0.015), (0.21, 0.048, 0.057), m['seat'], base, 0.01)
  rail('DINBead', [(x, -0.131, 0.031) for x in (-0.091, 0.091)], 0.0017, m['gasket'], base, steps=6)
  block('Receiver', (0.028, -0.213, 0.047), (0.124, 0.009, 0.029), m['trim'], base, 0.004)
  lathe(
    'Aux',
    [(0, 0.015), (0.014, 0.015), (0.014, 0.007), (0, 0.005)],
    m['dark'],
    base,
    axis=2,
    center=(-0.072, -0.226, 0.044),
    steps=28,
  )


def build(room, m):
  m.update(
    phosphor=material('Readout', 0x78EAFC, 0.41, 0.1, 0x5BB1C8),
    grain=material('GrainedPVC', 0x3C4049, 0.683, 0.017, 0x08090B),
    lcd=material('LCD', 0x263A4A, 0.22, 0.123, 0x0D2331),
  )
  root = mount('Dash', parent=room)
  molding(root, m)
  binnacle(root, m)
  vents(root, m)
  center(root, m)
