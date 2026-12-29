"""Three pedals, manual selector with the extra push-down lane, and electric park."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples
from stencil import Ink


def pedals(trim, m):
  for j, (x, y, z, w, h, tilt) in enumerate(
    (
      (-0.58, 0.39, -0.592, 0.098, 0.233, -0.48),
      (-0.462, 0.394, -0.487, 0.067, 0.093, -0.369),
      (-0.334, 0.394, -0.506, 0.069, 0.102, -0.391),
      (-0.219, 0.378, -0.57, 0.049, 0.147, -0.364),
    )
  ):
    key = ('Footrest', 'Clutch', 'FootBrake', 'Accelerator')[j]
    p = mount(key, (x, y, z), trim)
    p.rotation_euler.x = tilt
    if j:
      rail(
        'Stem' + key,
        [(0, 0, -0.015), (0, 0.069, -0.044), (0.008, 0.174, -0.071), (0.014, 0.254, -0.135)],
        0.011,
        m['dark'],
        p,
      )
    else:
      block('SupportRest', (0, 0, -0.053), (0.115, 0.204, 0.096), m['seal'], p, 0.023)
    block('Pad' + key, (0, 0, 0), (w, h, 0.027), m['tape'], p, 0.012)
    block('Plate' + key, (0, 0, 0.014), (w * 0.95, h * 0.96, 0.006), m['silver'], p, 0.002)
    for k, t in enumerate(samples(-0.36, 0.36, 6 if j == 0 else 3)):
      if j == 0 and k == 3:
        continue
      for s in (-1, 1):
        block(
          'Grip' + str(s) + 'x' + str(k) + key,
          (s * w * 0.203, h * t, 0.018),
          (w * 0.358, 0.01, 0.005),
          m['tape'],
          p,
          0.002,
        )
  for j in range(14):
    block(
      'Ridge' + str(j),
      (-0.382, 0.279, -0.472 + 0.019 * j),
      (0.34, 0.004, 0.007),
      m['liner'],
      trim,
      0.0013,
    )


def console(trim, m):
  p = mount('Console', parent=trim)
  closed(
    'Spine',
    [
      [
        (x * w, y * h + 0.253, z)
        for x, y in (
          (-0.953, 0),
          (-1, 0.342),
          (-0.968, 0.91),
          (-0.901, 0.99),
          (-0.787, 1),
          (0.785, 1),
          (0.905, 0.98),
          (0.97, 0.91),
          (1, 0.344),
          (0.951, 0),
        )
      ]
      for z, w, h in (
        (-0.553, 0.149, 0.292),
        (-0.461, 0.149, 0.284),
        (-0.299, 0.144, 0.246),
        (-0.009, 0.135, 0.215),
        (0.028, 0.129, 0.202),
        (0.328, 0.117, 0.203),
        (0.555, 0.107, 0.306),
        (0.623, 0.101, 0.277),
      )
    ],
    m['trim'],
    p,
  )
  block('Tray', (-0.004, 0.523, -0.346), (0.243, 0.019, 0.119), m['gloss'], p, 0.008, (0.19, 0, 0))
  block('TrayTag', (0, 0.529, -0.288), (0.083, 0.007, 0.016), m['silver'], p, 0.002)
  for s in (-1, 1):
    rail(
      'Frame' + str(s),
      [
        (s * 0.123, 0.53, -0.419),
        (s * 0.124, 0.507, -0.285),
        (s * 0.12, 0.484, 0.019),
        (s * 0.114, 0.474, 0.152),
      ],
      0.005,
      m['silver'],
      p,
    )
  block('SelectorPad', (-0.003, 0.489, -0.151), (0.252, 0.039, 0.257), m['black'], p, 0.01)
  block('SelectorRing', (-0.006, 0.503, -0.15), (0.169, 0.018, 0.252), m['silver'], p, 0.008)
  block('Socket', (-0.006, 0.511, -0.15), (0.153, 0.019, 0.237), m['seal'], p, 0.009)
  lathe(
    'Starter',
    [(0.506, 0.001), (0.506, 0.025), (0.516, 0.025), (0.52, 0.022), (0.52, 0.001)],
    m['silver'],
    p,
    1,
    (-0.106, 0, -0.246),
    36,
  )
  for j in range(4):
    block(
      'Mode' + str(j),
      (-0.106, 0.512, -0.202 + j * 0.044),
      (0.033, 0.012, 0.04),
      m['trim'],
      p,
      0.004,
    )
    block(
      'Bank' + str(j),
      (0.099, 0.512, -0.236 + j * 0.057),
      (0.035, 0.012, 0.052),
      m['trim'],
      p,
      0.004,
    )
  legend = mount('TunnelKeys', (0, 0.522, -0.153), p)
  legend.rotation_euler.x = -pi / 2
  ink = Ink(0.0004)
  for text, x, y in (('START', -0.106, 0.092), ('MODE', -0.106, 0.049), ('OFF', -0.106, -0.041)):
    ink.text(text, x, y, 0.0058, weight=0.133)
  ink.apply('ModeWords', m['print'], legend)
  block('CupSlot', (0, 0.471, 0.146), (0.211, 0.036, 0.296), m['seal'], p, 0.013)
  for j, z in enumerate((0.083, 0.195)):
    lathe(
      'Cup' + str(j),
      [
        (0, 0.001),
        (0, 0.052),
        (0.015, 0.053),
        (0.017, 0.05),
        (0.016, 0.046),
        (0.003, 0.045),
        (0.003, 0.001),
      ],
      m['gasket'],
      p,
      1,
      (0.037, 0.487, z),
      46,
    )
    for k in range(3):
      a = k * tau / 3
      block(
        f'CatchCup{j}{k}',
        (0.037 + 0.043 * cos(a), 0.499, z + 0.043 * sin(a)),
        (0.012, 0.013, 0.019),
        m['trim'],
        p,
        0.004,
        (0, -a, 0),
      )
  block('ParkKey', (-0.063, 0.495, 0.068), (0.061, 0.017, 0.073), m['black'], p, 0.006)
  block('SwitchLip', (-0.063, 0.507, 0.039), (0.054, 0.011, 0.009), m['silver'], p, 0.004)
  block('Hold', (-0.063, 0.493, 0.131), (0.058, 0.012, 0.042), m['trim'], p, 0.005)
  letters = mount('Labels', (-0.063, 0.506, 0.076), p)
  letters.rotation_euler.x = -pi / 2
  icons = Ink(0.0005)
  icons.text('P', 0, 0, 0.01)
  icons.text('HOLD', 0, -0.056, 0.006)
  icons.apply('Park', m['light'], letters)
  rail(
    'Circle',
    [(0.012 * x, 0.012 * y, 0) for x, y in oval(25) + [(1, 0)]],
    0.00093,
    m['silver'],
    letters,
  )
  block('Storage', (0, 0.514, 0.401), (0.206, 0.166, 0.249), m['seal'], p, 0.026)
  block('ElbowRest', (0, 0.61, 0.394), (0.225, 0.081, 0.294), m['hide'], p, 0.031)
  rail(
    'RestThread',
    [(0.108 * x, 0.62, 0.394 + 0.146 * z) for x, z in oval(68, 0.219)],
    0.0015,
    m['seam'],
    p,
  )
  block('RearVents', (0, 0.478, 0.599), (0.181, 0.099, 0.074), m['gloss'], p, 0.019)
  for j in range(4):
    block(
      'RearVane' + str(j), (0, 0.462 + 0.015 * j, 0.636), (0.151, 0.006, 0.016), m['trim'], p, 0.002
    )
  selector(p, m)


def selector(p, m):
  axis = mount('Selector', (-0.006, 0.511, -0.151), p)
  closed(
    'Boot',
    [
      [
        (x * w + 0.004 * sin(j * 0.853), y + (0.006 * x + 0.008 * z) * sin(j), z * d)
        for j, (x, z) in enumerate(oval(28, 0.402))
      ]
      for y, w, d in (
        (0.003, 0.079, 0.118),
        (0.019, 0.071, 0.093),
        (0.034, 0.066, 0.057),
        (0.053, 0.047, 0.054),
        (0.056, 0.049, 0.041),
        (0.067, 0.03, 0.036),
        (0.093, 0.016, 0.016),
      )
    ],
    m['seat'],
    axis,
  )
  rail(
    'BootSeam',
    [(0.003, 0.012, 0.108), (0.007, 0.038, 0.051), (0.003, 0.067, 0.032), (0.001, 0.091, 0.016)],
    0.0011,
    m['seam'],
    axis,
    steps=5,
  )
  lathe(
    'Ferrule',
    [(0.077, 0.014), (0.085, 0.015), (0.124, 0.021), (0.125, 0.003), (0.077, 0.003)],
    m['silver'],
    axis,
    1,
    steps=32,
  )
  knob = mount('Knob', (0, 0.148, 0), axis)
  lathe(
    'Knurl',
    [
      (-0.031, 0.007),
      (-0.025, 0.021),
      (-0.014, 0.03),
      (0.002, 0.034),
      (0.014, 0.032),
      (0.021, 0.027),
      (0.025, 0.022),
      (0.024, 0.001),
    ],
    m['leather'],
    knob,
    1,
    steps=52,
  )
  lathe(
    'GateRing',
    [(0.02, 0.025), (0.022, 0.027), (0.026, 0.025), (0.027, 0.023), (0.024, 0.02)],
    m['silver'],
    knob,
    1,
    steps=52,
  )
  lathe(
    'Crown',
    [(0.023, 0.023), (0.027, 0.023), (0.027, 0.001), (0.023, 0.001)],
    m['screen'],
    knob,
    1,
    steps=44,
  )
  cap = mount('Gate', (0, 0.0272, 0), knob)
  cap.rotation_euler.x = -pi / 2
  glyph = Ink(0.00021)
  glyph.line((-0.015, 0), (0.014, 0), 0.00066)
  for i, x in enumerate((-0.015, -0.005, 0.0045, 0.014)):
    glyph.line((x, 0 if not i else -0.007), (x, 0.007), 0.00077)
    glyph.text('R135'[i], x, 0.0105, 0.0048)
    if i:
      glyph.text('246'[i - 1], x, -0.0105, 0.0048)
  glyph.apply('Six', m['light'], cap)
