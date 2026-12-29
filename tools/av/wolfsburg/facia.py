"""Asymmetric brow, vane inserts, MIB-style media stack and separate air controls."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples, smooth, stations
from stencil import Ink


def pad(trim, m):
  p = mount('CrownPad', parent=trim)

  def section(x):
    pos = smooth((abs(x + 0.37) - 0.16) / 0.099)
    u = abs(x) / 0.785
    h = 1.009 - 0.036 * u * u
    brow = 1 - pos
    z = -0.522 + 0.046 * u * u - 0.169 * brow
    track = -0.94 + 0.113 * u * u
    return [
      (x, y, d)
      for y, d in (
        (0.744, track + 0.051),
        (0.931 - 0.047 * u * u, track),
        (0.972 - 0.043 * u * u, track + 0.027),
        (h, track + 0.126),
        (h + 0.018, track + 0.19),
        (h + 0.018, z - 0.101),
        (h + 0.011, z - 0.054),
        (h - 0.011, z - 0.022),
        (h - 0.094, z - 0.002),
        (0.864, z),
        (0.811, -0.494),
        (0.737, -0.525),
        (0.702, track + 0.231),
      )
    ]

  closed('Fascia', [section(x) for x in samples(-0.766, 0.766, 68)], m['seat'], p)
  # Thin crown extending towards the driver. Inner and outer sections are
  # drawn separately so the recess throws a shadow across both barrels.
  contour = stations(
    [
      (-0.215, 0.936),
      (-0.202, 1.032),
      (-0.177, 1.071),
      (-0.107, 1.089),
      (0, 1.097),
      (0.117, 1.082),
      (0.184, 1.057),
      (0.207, 1.023),
      (0.219, 0.934),
    ]
  )

  def hood(q, z, down):
    v = abs(q) / 0.219
    return (
      -0.37 + q,
      contour(q)[0] + 0.01 * v - 0.064 * smooth((-z - 0.532) / 0.276) - down,
      z - 0.051 * v**3,
    )

  ticks = samples(-0.215, 0.219, 47)
  sheet(
    'Brow',
    [
      [hood(q, z, d) for q in ticks]
      for z, d in (
        (-0.793, 0.008),
        (-0.735, 0),
        (-0.621, 0),
        (-0.556, 0),
        (-0.524, 0.002),
        (-0.513, 0.004),
        (-0.509, 0.011),
        (-0.517, 0.017),
        (-0.553, 0.022),
        (-0.657, 0.028),
        (-0.748, 0.023),
      )
    ],
    m['seat'],
    p,
    flip=True,
  )
  rail('ShadowLine', [hood(q, -0.514, 0.014) for q in ticks], 0.0045, m['seal'], p)
  block('BrowBase', (-0.37, 0.891, -0.606), (0.398, 0.052, 0.146), m['black'], p, 0.018)
  block('LowerPad', (-0.377, 0.798, -0.612), (0.68, 0.177, 0.188), m['seat'], p, 0.054)
  block('Cubby', (-0.653, 0.72, -0.503), (0.169, 0.102, 0.044), m['seal'], p, 0.017)
  block('CubbyLatch', (-0.654, 0.748, -0.479), (0.054, 0.02, 0.017), m['dark'], p, 0.006)
  block('Glove', (0.412, 0.748, -0.573), (0.598, 0.196, 0.209), m['hide'], p, 0.038, (-0.123, 0, 0))
  block('ReleaseDoor', (0.379, 0.785, -0.458), (0.113, 0.031, 0.016), m['seal'], p, 0.006)
  block('GloveLever', (0.379, 0.788, -0.45), (0.101, 0.014, 0.014), m['trim'], p, 0.004)
  closed(
    'PassengerFillet',
    [
      [(x, 0.89 + v * h, z + 0.017 * u) for u, v in oval(16, 0.443)]
      for x, z, h in (
        (0.1, -0.505, 0.06),
        (0.193, -0.493, 0.051),
        (0.313, -0.488, 0.037),
        (0.62, -0.465, 0.033),
        (0.747, -0.458, 0.024),
      )
    ],
    m['gloss'],
    p,
  )
  rail(
    'MetalInlay',
    [(x, 0.884, -0.491 + 0.049 * x * x / 0.547) for x in samples(0.131, 0.748, 37)],
    0.0047,
    m['silver'],
    p,
  )
  for j in range(5):
    rail(
      'Weft' + str(j),
      [(x, 0.891 + 0.004 * j, -0.49 + 0.04 * x / 0.748) for x in samples(0.207, 0.698, 15)],
      0.00095,
      m['weave'],
      p,
      steps=5,
    )
  for s, key in ((-1, 'L'), (1, 'R')):
    block(
      'Defog' + key,
      (s * 0.618, 0.992, -0.727),
      (0.177, 0.009, 0.061),
      m['seal'],
      p,
      0.004,
      (-0.137, 0, 0),
    )
    for j in range(4):
      block(
        'Diffuser' + str(j) + key,
        (s * 0.618, 0.994 + 0.001 * j, -0.741 + j * 0.011),
        (0.158, 0.007, 0.004),
        m['trim'],
        p,
        0.001,
      )
    pillar = mount('OuterVent' + key, (s * 0.654, 0.964, -0.487), p)
    pillar.rotation_euler.x = -0.188
    pillar.rotation_euler.z = -s * 0.12
    vent(pillar, m, key, 0, 0, 0.129, 0.089, -s)
  switch = mount('Controls', (-0.657, 0.832, -0.496), p)
  switch.rotation_euler.x = -0.139
  block('LightingPanel', (0, 0, 0), (0.163, 0.094, 0.036), m['gloss'], switch, 0.017)
  knob(switch, m, 'Lights', -0.022, 0.002, 0.037, '0', False)
  block('Dimmer', (0.042, 0.003, 0.019), (0.027, 0.046, 0.016), m['trim'], switch, 0.006)
  for j in range(8):
    block(
      'WheelRidge' + str(j),
      (0.042, 0.004 + (j - 3) * 0.004, 0.028),
      (0.019, 0.0015, 0.003),
      m['dark'],
      switch,
      0.0005,
    )
  block(
    'SwitchMarker',
    (-0.022, 0.003, 0.044),
    (0.012, 0.056, 0.013),
    m['silver'],
    switch,
    0.005,
    (0, 0, -0.23),
  )


def vent(p, m, key, x, y, w, h, lean):
  parent = mount('AirDuct' + key, (x, y, 0), p)

  def rim(sc, z):
    return [
      (a * sc * w * 0.5 + lean * 0.008 * b, b * sc * h * 0.5 + lean * 0.006 * a, z)
      for a, b in oval(32, 0.41)
    ]

  closed(
    'LouvreFrame' + key,
    [rim(v, z) for v, z in ((1.162, -0.055), (1.134, 0.004), (1.094, 0.009), (0.981, 0.011))],
    m['gloss'],
    parent,
  )
  r = rim(1, 0.013)
  rail('Alu' + key, r + r[:1], 0.002, m['silver'], parent)
  for j in range(5):
    block(
      f'Fin{key}{j}',
      ((j - 2) * lean * 0.0035, (j - 2) * h * 0.164, 0.014),
      (w * (0.961 if j in (1, 2, 3) else 0.87), 0.006, 0.027),
      m['trim'],
      parent,
      0.0018,
      (0.19, 0, lean * 0.066),
    )
  block('Tab' + key, (0, 0.001, 0.026), (0.042, 0.011, 0.018), m['dark'], parent, 0.004)
  block('Nose' + key, (0, 0.002, 0.035), (0.037, 0.003, 0.003), m['silver'], parent, 0.001)
  block('Thumb' + key, (0, -h * 0.642, 0.006), (0.055, 0.013, 0.015), m['gloss'], parent, 0.004)
  for j in range(9):
    block(
      f'Detent{j}' + key,
      ((j - 4) * 0.0041, -h * 0.642, 0.014),
      (0.0016, 0.008, 0.003),
      m['can'],
      parent,
      0.0005,
    )


def knob(node, m, key, x, y, r, title, mark):
  p = mount('Pot' + key, (x, y, 0.018), node)
  lathe(
    'PotShell' + key,
    [(-0.012, 0.001), (-0.012, r), (0.009, r), (0.016, r * 0.887), (0.019, 0.001)],
    m['trim'],
    p,
    2,
    steps=42,
  )
  lathe(
    'PotRing' + key,
    [(0.009, r), (0.013, r * 0.991), (0.014, r * 0.945), (0.011, r * 0.918)],
    m['silver'],
    p,
    2,
    steps=44,
  )
  for j in range(24):
    t = pi * j / 12
    block(
      'Flute' + str(j) + key,
      (r * cos(t), r * sin(t), 0.003),
      (0.001, 0.0016, 0.008),
      m['gasket'],
      p,
      angles=(0, 0, t),
    )
  label = Ink(0.0197)
  label.text(title, 0, 0, r * 0.21, weight=0.131)
  label.apply('Setting' + key, m['light'], p)
  if mark:
    for j, color in enumerate(['cool', 'warn']):
      rail(
        'ArcMark' + color + key,
        [(r * 0.746 * cos(t), r * 0.746 * sin(t), 0.0185) for t in samples(0.65 + j, 1.52 + j, 14)],
        0.0011,
        m[color],
        p,
        steps=7,
      )


def media(trim, m):
  # Face points slightly left. Controls are decoration, independent of
  # the live gauges, game settings and audio graph.
  p = mount('Stack', (-0.023, 0.806, -0.486), trim)
  p.rotation_euler.x = -0.218
  p.rotation_euler.z = -0.101
  block('ScreenBezel', (0, -0.007, -0.02), (0.331, 0.402, 0.072), m['gloss'], p, 0.028)
  for s, key in [(-1, 'L'), (1, 'R')]:
    vent(p, m, 'Middle' + key, s * 0.08, 0.141, 0.124, 0.064, 0)
    block('RackTrim' + key, (s * 0.158, -0.053, 0.01), (0.012, 0.279, 0.023), m['trim'], p, 0.005)
  block('Hazard', (0, 0.141, 0.012), (0.033, 0.046, 0.018), m['seal'], p, 0.005)
  rail(
    'Triangle',
    [(-0.008, 0.136, 0.022), (0, 0.15, 0.022), (0.008, 0.136, 0.022), (-0.008, 0.136, 0.022)],
    0.0013,
    m['warn'],
    p,
  )
  block('RadioBorder', (0, 0.019, 0.017), (0.268, 0.139, 0.011), m['silver'], p, 0.004)
  block('Radio', (0, 0.019, 0.022), (0.262, 0.134, 0.008), m['black'], p, 0.003)
  block('Display', (0, 0.021, 0.027), (0.147, 0.088, 0.004), m['screen'], p, 0.0017)
  display = Ink(0.0294)
  display.text('DRIVE', -0.035, 0.044, 0.011, weight=0.125)
  display.text('AWD', -0.046, 0.015, 0.009)
  display.text('6 MT', -0.042, 0.003, 0.0066)
  display.line((-0.062, 0.032), (0.06, 0.032), 0.0013)
  display.apply('RadioText', m['print'], p)
  for j in range(4):
    block(
      'Road' + str(j),
      (0.021 + (j % 2) * 0.027, 0.014 - (j // 2) * 0.021, 0.029),
      (0.009, 0.014, 0.003),
      m['accent'],
      p,
      0.001,
    )
  for s, key in ((-1, 'L'), (1, 'R')):
    x = s * 0.1
    knob(p, m, 'Media' + key, x, -0.029, 0.014, 'O', False)
    labels = Ink(0.0311)
    for j, title in enumerate(
      ('BAND', 'MEDIA', 'PHONE', 'VOICE') if s < 0 else ('MUTE', 'SOUND', 'CAR', 'MENU')
    ):
      block(
        'Pad' + str(j) + key,
        (x, 0.07 - j * 0.021, 0.027),
        (0.049, 0.019, 0.007),
        m['seal'],
        p,
        0.002,
      )
      labels.text(title, x, 0.07 - j * 0.021, 0.0056, weight=0.121)
    labels.apply('Keys' + key, m['light'], p)
  block('Keyline', (0, -0.074, 0.019), (0.231, 0.029, 0.011), m['silver'], p, 0.005)
  for j in range(8):
    block(
      'Fan' + str(j), ((j - 3.5) * 0.028, -0.074, 0.026), (0.026, 0.022, 0.008), m['seal'], p, 0.002
    )
    block(
      'FanBar' + str(j), ((j - 3.5) * 0.028, -0.074, 0.031), (0.011, 0.003, 0.002), m['print'], p
    )
  for j, title in enumerate(('MAX', 'AUTO', 'A/C')):
    knob(p, m, 'Climate' + str(j), (j - 1) * 0.081, -0.129, 0.03, title, j != 1)
  block('Slide', (0, -0.17, 0.018), (0.187, 0.008, 0.011), m['rim'], p, 0.002)
  block('PocketDoor', (0, -0.235, 0.018), (0.246, 0.103, 0.027), m['black'], p, 0.01)
  block('Toe', (0, -0.249, -0.054), (0.283, 0.346, 0.122), m['trim'], p, 0.021)
