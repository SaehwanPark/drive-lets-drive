"""Low wraparound binnacle, louvres, heater unit and three-spoke wheel."""

from math import cos, sin, tau

from kit import block, lathe, material, mount, rail

from .forms import bead, ellipse, grid, inset, mix, pad, profile, span, stamping
from .instruments import cluster

WHEEL = (0, -0.303, -0.475)
TILT = -0.285
RADIUS = 0.164
top = profile(
  (-0.389, -0.256),
  (-0.272, -0.237),
  (-0.229, -0.216),
  (-0.190, -0.186),
  (-0.133, -0.174),
  (-0.014, -0.170),
  (0.103, -0.173),
  (0.170, -0.204),
  (0.221, -0.239),
  (0.359, -0.243),
  (0.719, -0.276),
  (1.074, -0.29),
)


def roll(x, t):
  z = mix(-1.121, -0.565, t) + 0.070 * (abs(x - 0.35) / 0.73) ** 2 * (1 - t)
  z += 0.018 * sin(tau * (x + 0.20) * 0.75) * t
  y = mix(-0.404, top(x), t**0.63) + 0.011 * sin(t * 3.14159)
  return (x, y, z)


def fascia(cabin, m):
  x = span(-0.390, 1.077, 94)
  grid('SoftDash', roll, x, span(0, 1, 34), m['leather'], cabin, (0, 1, 0))
  grid(
    'RolledBrow',
    lambda u, p: (u, top(u) + p[0], roll(u, 1)[2] + p[1]),
    x,
    [
      (0, 0),
      (-0.001, 0.006),
      (-0.005, 0.010),
      (-0.011, 0.011),
      (-0.015, 0.008),
      (-0.019, -0.012),
      (-0.019, -0.078),
    ],
    m['leather'],
    cabin,
    (0, -0.3, 1),
  )
  rail('DashHem', [(u, top(u) - 0.01, roll(u, 1)[2] + 0.008) for u in x], 0.0021, m['seal'], cabin)
  for h in [-1, 1]:
    stations = span(0.355 + h * 0.014, 0.355 + h * 0.585, 37)
    for i in range(4):
      rail(
        'Demister' + str(h) + str(i),
        [roll(u, 0.223 + i * 0.017) for u in stations],
        0.0025,
        m['seal'],
        cabin,
        steps=6,
      )
  for h in [-1, 1]:
    grid(
      'BrowEnd' + str(h),
      lambda u, t: (u, top(u) - 0.017 - t * 0.064, roll(u, 1)[2] - 0.016 + t * 0.033),
      span(-0.390, -0.326, 8) if h < 0 else span(0.977, 1.077, 8),
      [0, 0.5, 1],
      m['leather'],
      cabin,
      (0, 0.3, 1),
    )
    block(
      'EndPanel' + str(h),
      (0.352 + h * 0.699, -0.387, -0.716),
      (0.085, 0.219, 0.339),
      m['leather'],
      cabin,
      0.018,
    )
    block(
      'KneeCap' + str(h),
      (0.352 + h * 0.624, -0.494, -0.714),
      (0.136, 0.226, 0.252),
      m['trim'],
      cabin,
      0.061,
    )
  block('Airbox', (0.348, -0.372, -0.719), (1.397, 0.149, 0.143), m['seal'], cabin, 0.055)
  block('KneeRoll', (0.331, -0.463, -0.652), (1.353, 0.231, 0.209), m['leather'], cabin, 0.064)
  block('Cubby', (0.728, -0.377, -0.613), (0.577, 0.177, 0.083), m['trim'], cabin, 0.030)
  block('Glovebox', (0.731, -0.467, -0.559), (0.511, 0.178, 0.051), m['leather'], cabin, 0.021)
  block('Hasp', (0.732, -0.404, -0.529), (0.083, 0.024, 0.012), m['seal'], cabin, 0.005)
  block('KneePlate', (-0.024, -0.385, -0.592), (0.397, 0.089, 0.114), m['trim'], cabin, 0.032)
  block('SwitchBank', (0.144, -0.291, -0.604), (0.044, 0.106, 0.041), m['leather'], cabin, 0.018)
  for j in range(3):
    block(
      'Toggle' + str(j),
      (0.138, -0.267 - j * 0.023, -0.580),
      (0.029, 0.019, 0.012),
      m['trim'],
      cabin,
      0.003,
    )
    block(
      'Legend' + str(j),
      (0.138, -0.264 - j * 0.023, -0.573),
      (0.012, 0.0017, 0.001),
      m['letter'],
      cabin,
    )
  for suffix, x in [('Left', -0.229), ('Right', 0.166)]:
    block(
      'GaugeReturn' + suffix, (x, -0.276, -0.602), (0.022, 0.119, 0.096), m['seal'], cabin, 0.01
    )


def vent(name, x, y, z, width, cabin, trim, m):
  block(name + 'Recess', (x, y, z - 0.031), (width + 0.016, 0.088, 0.032), m['seal'], cabin, 0.013)
  box = (-width / 2, width / 2, -0.039, 0.039)
  fn = lambda u, v, d: (x + u, y + v, z - 0.013 + d - 0.27 * v)
  stamping(
    name + 'Rim',
    fn,
    [
      (inset(box, -0.011), 5, -0.008),
      (inset(box, -0.006), 5, 0.008),
      (box, 5, 0.009),
      (inset(box, 0.003), 5, -0.008),
    ],
    m['trim'],
    cabin,
    (0, 0, 1),
    16,
  )
  for i in range(5):
    delta = 0.013 * (2 - i)
    block(
      name + 'Fin' + str(i),
      (x, y + delta, z - 0.27 * delta),
      (width - 0.004, 0.0056, 0.017),
      m['trim'],
      trim,
      0.0023,
      angles=(-0.39, 0, 0),
    )
    block(
      name + 'Louvre' + str(i),
      (x - 0.44 * width + i * width * 0.22, y, z - 0.016),
      (0.003, 0.069, 0.010),
      m['seal'],
      cabin,
      0.001,
      angles=(-0.22, 0, 0),
    )
  block(
    name + 'Slide',
    (x + width * 0.13, y, z + 0.006),
    (0.028, 0.009, 0.013),
    m['dark'],
    cabin,
    0.0025,
  )
  block(
    name + 'Index', (x + width * 0.13, y, z + 0.013), (0.015, 0.0018, 0.001), m['letter'], cabin
  )


def stack(cabin, m):
  p = mount('Stack', (0.337, -0.469, -0.515), cabin)
  p.rotation_euler.x = -0.205
  block('Console', (0, -0.018, -0.073), (0.251, 0.304, 0.136), m['leather'], p, 0.034)
  block('Hvac', (0, 0.051, -0.004), (0.211, 0.094, 0.017), m['seal'], p, 0.006)
  for i in range(6):
    x = -0.085 + i * 0.034
    block('Mode' + str(i), (x, 0.077, 0.006), (0.031, 0.021, 0.011), m['trim'], p, 0.002)
    block(
      'ModeLamp' + str(i),
      (x, 0.082, 0.012),
      (0.011, 0.002, 0.0015),
      m['lamp'] if i == 2 else m['letter'],
      p,
    )
  for i in range(2):
    y = 0.045 - 0.025 * i
    block('Temperature' + str(i), (0, y, 0.005), (0.182, 0.012, 0.008), m['liner'], p, 0.003)
    block(
      'SlideTab' + str(i),
      (-0.031 + i * 0.082, y, 0.013),
      (0.020, 0.015, 0.016),
      m['trim'],
      p,
      0.003,
    )
  block('Receiver', (0, -0.038, 0.0), (0.207, 0.061, 0.022), m['black'], p, 0.005)
  block('TapeSlot', (0, -0.025, 0.011), (0.107, 0.008, 0.003), m['liner'], p, 0.001)
  for j in range(6):
    block(
      'Preset' + str(j),
      (-0.047 + j * 0.019, -0.052, 0.013),
      (0.016, 0.010, 0.006),
      m['trim'],
      p,
      0.002,
    )
  for k in [-1, 1]:
    ellipse(
      'Volume' + str(k),
      (k * 0.079, -0.038, 0.015),
      (0.016, 0.016, 0.013),
      m['trim'],
      p,
      steps=24,
      rings=12,
    )
  block('MapPocket', (0, -0.109, -0.002), (0.205, 0.072, 0.02), m['liner'], p, 0.008)


def steering(cabin, m):
  column = mount('Column', WHEEL, cabin)
  column.rotation_euler.x = TILT
  wheel = mount('Handwheel', parent=column)
  lathe(
    'LeatherWheel',
    [(0.0168 * sin(a), RADIUS + 0.0156 * cos(a)) for a in span(0, tau, 22)[:-1]],
    m['leather'],
    wheel,
    axis=2,
    steps=104,
  )
  lathe(
    'InnerWelt',
    [(0.006 + 0.0012 * sin(a), RADIUS - 0.0148 + 0.0012 * cos(a)) for a in span(0, tau, 8)[:-1]],
    m['seal'],
    wheel,
    axis=2,
    steps=96,
  )
  for h in [-1, 1]:
    ellipse('GripPad' + str(h), (h * 0.153, 0.043, 0), (0.019, 0.029, 0.017), m['leather'], wheel)
  for i, angle in enumerate([0.063, 3.14159 - 0.063, -1.5708]):
    spoke = mount('Spoke' + str(i), parent=wheel)
    spoke.rotation_euler.y = -angle
    grid(
      'Armature' + str(i),
      lambda r, a: (r[0], r[1] * cos(a), r[2] + 0.013 * sin(a)),
      [
        (0.022, 0.045, -0.023),
        (0.067, 0.035, -0.022),
        (0.107, 0.020, -0.011),
        (0.130, 0.018, -0.007),
        (0.149, 0.022, -0.003),
        (0.159, 0.026, -0.001),
      ],
      span(0, tau, 24),
      m['leather'],
      spoke,
      (0, -1, 0),
    )
  ellipse('Boss', (0, 0, -0.023), (0.086, 0.061, 0.035), m['leather'], wheel, steps=40, rings=22)
  horn = lambda u, v, d: (u * (1 + v * 6), v, d - 0.0002 - 2.5 * u * u - 3 * v * v)
  pad('HornPad', horn, (-0.071, 0.071, -0.043, 0.042), 3.7, 0.015, m['trim'], wheel, (0, 0, 1), 24)
  bead('HornSeal', horn, (-0.071, 0.071, -0.043, 0.042), 3.7, 0.015, 0.0015, m['seal'], wheel)
  for h in [-1, 1]:
    rail(
      'HornPin' + str(h),
      [horn(0.016 * t * h, 0.009 * t - 0.004, 0.0168) for t in span(0, 1, 9)],
      0.0016,
      m['foil'],
      wheel,
    )
    block(
      'HornButton' + str(h),
      (0.103 * h, 0.006, 0.003),
      (0.034, 0.029, 0.013),
      m['trim'],
      wheel,
      0.005,
    )
    rail(
      'Stalk' + str(h),
      [(h * 0.045, 0, -0.086), (h * 0.114, 0.027, -0.088), (h * 0.193, 0.046, -0.074)],
      0.008,
      m['seal'],
      column,
    )
    block(
      'StalkTip' + str(h),
      (h * 0.172, 0.044, -0.074),
      (0.054, 0.027, 0.027),
      m['trim'],
      column,
      0.012,
    )
    for i in range(3):
      rail(
        'Band' + str(h) + '_' + str(i),
        [(h * (0.165 + i * 0.008), 0.034, -0.061), (h * (0.165 + i * 0.008), 0.054, -0.061)],
        0.0009,
        m['letter'],
        column,
        steps=6,
      )
  block('Shroud', (0, -0.023, -0.105), (0.124, 0.126, 0.169), m['seal'], column, 0.034)


def dashboard(cabin, trim, m):
  m.update(
    leather=m['seat'],
    letter=material('Ivory legends', 0xD6D8D3, 0.450, 0, 0x584734),
    lamp=material('Telltale', 0xE3AD53, 0.345, 0, 0xE77828),
  )
  fascia(cabin, m)
  cluster(cabin, m)
  vent('Left', -0.293, -0.301, -0.548, 0.092, cabin, trim, m)
  vent('Centre', 0.300, -0.303, -0.548, 0.196, cabin, trim, m)
  vent('Far', 0.945, -0.339, -0.530, 0.101, cabin, trim, m)
  stack(cabin, m)
  steering(cabin, m)
