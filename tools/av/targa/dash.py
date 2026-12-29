"""One stitched brow around the five instruments, two-zone vents and left-side ignition."""

from math import pi, sin

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations
from stencil import Ink

from .five import disk
from .screen import adjusted

top = stations(
  [
    (-0.721, 0.838, -0.51),
    (-0.661, 0.846, -0.476),
    (-0.606, 0.842, -0.465),
    (-0.568, 0.836, -0.459),
    (-0.493, 0.869, -0.458),
    (-0.403, 0.9, -0.458),
    (-0.343, 0.91, -0.453),
    (-0.274, 0.898, -0.456),
    (-0.19, 0.87, -0.458),
    (-0.114, 0.839, -0.458),
    (-0.071, 0.834, -0.463),
    (0.047, 0.84, -0.478),
    (0.333, 0.838, -0.494),
    (0.55, 0.838, -0.479),
    (0.666, 0.832, -0.474),
    (0.72, 0.819, -0.50),
  ]
)


def arch(x, t):
  # Closed leather edge midway between the glass and the face of the vents.
  h, z = top(x)
  reach = abs(x + 0.343)
  h += (0.034 + 0.013 * smooth(reach / 0.181)) * smooth((0.282 - reach) / 0.089)
  a, b, c = adjusted(x / 0.764, 0.06, -0.012)
  v = smooth((t - 0.069) / 0.863)
  return mix(a, x, smooth(t)), mix(b, h, v) + 0.006 * sin(pi * t), mix(c, z, t)


def dash(p, m):
  xs = samples(-0.712, 0.712, 133)
  cloth = []
  for x in xs:
    row = [arch(x, t) for t in samples(0, 1, 32)]
    a, b, c = row[-1]
    g = smooth((0.265 - abs(x + 0.343)) / 0.052)
    for dy, dz in [
      (-0.005, 0.013),
      (-0.013, 0.021),
      (-0.022, 0.02),
      (-0.03 + 0.003 * g, 0.012),
      (-0.032 + 0.006 * g, -0.014),
    ]:
      row.append((a, b + dy, c + dz))
    cloth.append(row)
  sheet('Brow', cloth, m['tan'], p)
  rail('DashLine', [arch(x, 0.919) for x in xs], 0.0014, m['welt'], p, steps=7)
  rail('DashThread', [arch(x, 0.904) for x in xs], 0.00083, m['roll'], p, steps=6)
  sheet(
    'ShadowLid',
    [
      [row[-1], (x, y - 0.015, z - 0.062), (x, y - 0.033, z - 0.139), (x, 0.681, z - 0.159)]
      for row in cloth
      for x, y, z in [row[-1]]
    ],
    m['gasket'],
    p,
  )
  block('DashBack', (0.0, 0.693, -0.688), (1.387, 0.262, 0.17), m['seat'], p, 0.048)
  # Visible defroster slots at the foot of the front glass.
  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'Defrost' + k, [arch(s * x, 0.19) for x in samples(0.161, 0.617, 32)], 0.0062, m['seat'], p
    )
    rail(
      'ScreenJoin' + k, [arch(s * x, 0.018) for x in samples(0, 0.711, 48)], 0.008, m['gasket'], p
    )
    for i in range(5):
      rail(
        'LouvreDash' + str(i) + k,
        [arch(s * (0.613 + i * 0.012), t) for t in samples(0.377, 0.663, 9)],
        0.00384,
        m['liner'],
        p,
        steps=6,
      )
    h = -0.367 if s < 0 else 0.429
    block(
      'DashWall' + k,
      (h, 0.607, -0.543),
      (0.638 if s < 0 else 0.545, 0.204, 0.228),
      m['roll'],
      p,
      0.048,
    )
    block('DashEdge' + k, (s * 0.682, 0.652, -0.548), (0.052, 0.324, 0.221), m['seat'], p, 0.025)
    block(
      'AluDash' + k,
      (s * (0.364 if s < 0 else 0.427), 0.698, -0.433),
      (0.636 if s < 0 else 0.53, 0.044, 0.044),
      m['alloy'],
      p,
      0.02,
    )
    rail('AluJoint' + k, [(s * x, 0.678, -0.428) for x in [0.167, 0.664]], 0.0028, m['gasket'], p)
  # Leather over the passenger storage door and around the duct outlets.
  block('GloveLid', (0.419, 0.76, -0.54), (0.548, 0.116, 0.18), m['tan'], p, 0.037)
  block('Glove', (0.404, 0.607, -0.47), (0.432, 0.13, 0.091), m['tan'], p, 0.029)
  block('GloveLatch', (0.4, 0.63, -0.424), (0.096, 0.038, 0.022), m['gasket'], p, 0.009)
  block('Nickel', (0.4, 0.638, -0.41), (0.078, 0.011, 0.013), m['alloy'], p, 0.004)
  for i, x in enumerate([0.203, 0.526]):
    rail(
      f'Join{i}',
      [(x, 0.681, -0.422), (x, 0.693, -0.411), (x, 0.71, -0.411), (x, 0.72, -0.426)],
      0.00145,
      m['dark'],
      p,
    )
  cover = [arch(x, 0.449) for x in samples(0.189, 0.546, 32)]
  cover += [arch(0.546, t) for t in samples(0.472, 0.783, 16)]
  cover += [arch(x, 0.783) for x in samples(0.533, 0.189, 32)]
  cover += [arch(0.189, t) for t in samples(0.772, 0.459, 16)] + [cover[0]]
  rail('Breakaway', cover, 0.00123, m['roll'], p, steps=7)
  block('Knee', (-0.375, 0.601, -0.44), (0.617, 0.158, 0.064), m['tan'], p, 0.03)
  # Recessed wall around the five individual pods.
  for tag, x, span, h in [
    ('EdgeL', -0.589, 0.037, 0.134),
    ('EdgeR', -0.091, 0.038, 0.129),
    ('Shelf', -0.343, 0.47, 0.024),
  ]:
    block(
      'Recess' + tag,
      (x, 0.753 if tag != 'Shelf' else 0.699, -0.569),
      (span, h, 0.167),
      m['seat'],
      p,
      0.011,
    )
  block('CornerL', (-0.648, 0.763, -0.535), (0.132, 0.125, 0.167), m['tan'], p, 0.032)
  block('Bridge', (0.035, 0.756, -0.535), (0.252, 0.126, 0.161), m['tan'], p, 0.038)
  vent(p, m, 'Left', -0.64, -0.435, 0.116, -0.11)
  vent(p, m, 'Right', 0.615, -0.447, 0.14, 0.125)
  vent(p, m, 'Centre', 0.031, -0.458, 0.231, 0)
  ignition(p, m)
  speaker(p, m)


def vent(p, m, tag, x, z, width, angle):
  pivot = mount('Duct' + tag, (x, 0.765, z), p)
  pivot.rotation_euler = (-0.123, 0, angle)
  w = width * 0.5
  mid = tag == 'Centre'

  def throat(u, v, r, d):
    taper = w * (1 + (0.071 if mid else -0.028) * v)
    return r * taper * u, 0.032 * r * v, d

  ring = oval(40, 0.306)
  for i, (mat, lo, hi, b, a) in enumerate(
    [
      ('alloy', 1.122, 1, -0.041, 0.012),
      ('seal', 1.034, 0.951, 0.005, 0.015),
      ('gasket', 0.964, 0.913, 0.01, 0.013),
    ]
  ):
    closed(
      'ChannelDash' + str(i) + tag,
      [[throat(u, v, r, d) for u, v in ring] for r, d in [(lo, b), (lo, a - 0.005), (hi, a)]],
      m[mat],
      pivot,
    )
  for j, h in enumerate(samples(-0.019, 0.019, 4)):
    block(
      'Vein' + str(j) + tag,
      (0, h, 0.014),
      (1.84 * w, 0.0027, 0.011),
      m['trim'],
      pivot,
      0.001,
      angles=(0.102, 0, 0),
    )
  for j, value in enumerate((-0.53, 0.53) if mid else (0,)):
    block(
      'AirTab' + str(j) + tag,
      (w * value, 0.001, 0.023),
      (0.029, 0.007, 0.01),
      m['blade'],
      pivot,
      0.003,
    )
  block(
    'Flow' + tag,
    (0 if mid else w * (0.73 if tag == 'Left' else -0.747), 0, 0.018),
    (0.025, 0.056, 0.011),
    m['seal'],
    pivot,
    0.005,
  )
  for j, a in enumerate((-0.006, 0.006) if mid else (w * (0.73 if tag == 'Left' else -0.747),)):
    block('Roller' + str(j) + tag, (a, 0, 0.024), (0.006, 0.033, 0.006), m['trim'], pivot, 0.0023)


def ignition(p, m):
  pivot = mount('LeftSwitches', (-0.588, 0.641, -0.391), p)
  block('BlackSurround', (0.057, 0, -0.023), (0.206, 0.108, 0.047), m['gasket'], pivot, 0.023)
  disk('LightDial', pivot, m['neutral'], 0, 0, 0.006, 0.041, 0.012)
  disk('Keyway', pivot, m['black'], 0.099, 0, 0.009, 0.039, 0.014)
  lathe(
    'LightRing',
    [(0.003, 0.041), (0.007, 0.041), (0.007, 0.039), (0.004, 0.039)],
    m['alloy'],
    pivot,
    axis=2,
    steps=40,
  )
  block('HeadlightKey', (0, 0, 0.013), (0.019, 0.052, 0.02), m['blade'], pivot, 0.008)
  block('Rotary', (0, 0, 0.02), (0.014, 0.046, 0.01), m['seat'], pivot, 0.004)
  block(
    'KeyContact',
    (0.102, 0, 0.019),
    (0.023, 0.044, 0.054),
    m['jacket'],
    pivot,
    0.01,
    angles=(0, 0, -0.819),
  )
  label = Ink(0.008)
  label.text('AUTO', 0, 0.032, 0.0048)
  label.text('OFF', -0.022, 0.024, 0.0041)
  label.apply('SwitchLegend', m['white'], pivot)
  block('BrakeSocket', (-0.017, -0.09, -0.015), (0.082, 0.056, 0.041), m['seal'], pivot, 0.016)
  key = mount('ParkingBrake', (-0.017, -0.081, 0.006), pivot)
  block('EPB', (0, 0, 0), (0.059, 0.02, 0.02), m['blade'], key, 0.007)
  block('ParkingLED', (0, -0.006, 0.011), (0.019, 0.003, 0.003), m['redTick'], key, 0.0012)
  label = Ink(0.011)
  label.text('P', 0, 0.002, 0.0074)
  label.apply('ParkingLetter', m['gasket'], key)


def speaker(p, m):
  block('ChronoFoot', (0.019, 0.836, -0.628), (0.159, 0.04, 0.184), m['neutral'], p, 0.018)
  block('ClockSeat', (0.021, 0.855, -0.591), (0.095, 0.045, 0.111), m['seat'], p, 0.022)
  for s, k in [(-1, 'L'), (1, 'R')]:
    x = 0.019 + 0.089 * s
    block('Demist' + k, (x, 0.839, -0.628), (0.061, 0.012, 0.169), m['liner'], p, 0.005)
    for j, z in enumerate(samples(-0.684, -0.566, 12)):
      block(f'Blade{j}' + k, (x, 0.846, z), (0.057, 0.004, 0.003), m['neutral'], p, 0.0011)
