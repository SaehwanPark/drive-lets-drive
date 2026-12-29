"""Twin silver-rimmed pods. 80 mph is at twelve o'clock, 200 at the stop."""

from math import cos, pi, sin

from kit import block, lathe, mount
from profiles import closed, oval, samples
from stencil import Ink

START = pi * 1.25
SWEEP = pi * 1.5
MPH = 1.609344


def at(value, tach):
  if tach:
    return START - SWEEP * value / 8
  fraction = value / 160 if value <= 80 else 0.5 + (value - 80) / 240
  return START - SWEEP * fraction


def polar(angle, r):
  return cos(angle) * r, sin(angle) * r


def small(node, tach, m, key):
  x = 0.006 if tach else -0.006
  aux = mount('SubDial' + key, (x, -0.031, 0), node)
  lathe(
    'SubEdge' + key,
    [(0, 0.012), (0.001, 0.013), (0.001, 0.014), (-0.001, 0.014)],
    m['rim'],
    aux,
    2,
    steps=36,
  )
  ticks = Ink(0.0016)
  for i in range(9):
    a = pi * (1.11 - i * 1.22 / 8)
    ticks.line(polar(a, 0.009 if i % 4 == 0 else 0.011), polar(a, 0.0125), 0.0007)
  ticks.text('C' if tach else 'E', -0.009, -0.005, 0.0038)
  ticks.text('H' if tach else 'F', 0.009, -0.005, 0.0038)
  ticks.apply('Range' + key, m['light'], aux)
  marker = Ink(0.002)
  marker.line((0, 0), polar(pi * (0.49 if tach else 0.28), 0.011), 0.0013)
  marker.apply('Reference' + key, m['cool'], aux)
  lathe(
    'Pin' + key,
    [(0.001, 0.0003), (0.001, 0.0026), (0.003, 0.0026), (0.004, 0.0003)],
    m['trim'],
    aux,
    2,
    steps=20,
  )


def gauge(dial, tach, m):
  key = 'EngineSpeed' if tach else 'RoadSpeed'
  node = mount('Tube' + key, (-0.091 if tach else 0.091, 0, -0.014), dial)
  lathe(
    'Mask' + key,
    [
      (-0.039, 0.061),
      (-0.032, 0.066),
      (0.013, 0.066),
      (0.016, 0.064),
      (0.012, 0.061),
      (0.001, 0.06),
      (-0.002, 0.059),
      (-0.003, 0.0001),
      (-0.034, 0.0001),
    ],
    m['screen'],
    node,
    2,
    steps=84,
  )
  lathe(
    'Edge' + key,
    [
      (0.009, 0.064),
      (0.015, 0.066),
      (0.017, 0.065),
      (0.017, 0.063),
      (0.014, 0.061),
      (0.011, 0.062),
    ],
    m['silver'],
    node,
    2,
    steps=90,
  )
  lathe(
    'Inset' + key,
    [(-0.001, 0.049), (0.002, 0.0495), (0.003, 0.052), (0.002, 0.057), (-0.001, 0.058)],
    m['trim'],
    node,
    2,
    steps=84,
  )
  strokes = Ink(0.0036)
  minor = Ink(0.0032)
  limit = Ink(0.0038)
  step = 40 if tach else 70
  for i in range(step + 1):
    speed = i * 8 / step if tach else (i * 2 if i <= 40 else 80 + 4 * (i - 40))
    angle = at(speed, tach)
    paint = limit if tach and speed >= 6.9 else strokes if i % 5 == 0 else minor
    paint.line(
      polar(angle, 0.049 if i % 5 == 0 else 0.053),
      polar(angle, 0.0575),
      0.0012 if i % 5 == 0 else 0.00054,
    )
    if not i % 5:
      x, y = polar(angle, 0.042 if tach else 0.043)
      if i or not tach:
        strokes.text(
          str(round(speed)), x, y, 0.0079 if tach else 0.00543, aspect=0.58, weight=0.131
        )
  if tach:
    for a, b in zip(samples(6.9, 8, 23)[:-1], samples(6.9, 8, 23)[1:], strict=True):
      limit.line(polar(at(a, True), 0.0588), polar(at(b, True), 0.0588), 0.002)
    limit.apply('Limit', m['warn'], node)
    strokes.text('1/MIN', -0.027, -0.016, 0.0033)
    minor.text('X1000', -0.027, -0.022, 0.0035)
  else:
    for k in range(20, 321, 20):
      angle = at(k / MPH, False)
      x, y = polar(angle, 0.032)
      minor.text(str(k), x, y, 0.00321, aspect=0.506, weight=0.136)
      minor.line(polar(angle, 0.035), polar(angle, 0.0368), 0.00049)
    strokes.text('MPH', 0, 0.019, 0.0044, weight=0.145)
    minor.text('KM/H', 0, 0.012, 0.0038)
  strokes.apply('Scale' + key, m['light'], node)
  minor.apply('Hash' + key, m['print'], node)
  small(node, tach, m, key)
  pointer = mount(key, (0, 0, 0.007), node)
  pointer['windowX'] = 0.0
  pointer['windowY'] = -27.0 if tach else 32.0
  pointer['start'] = START
  pointer['sweep'] = SWEEP
  if not tach:
    pointer['midFraction'] = 80 * MPH / 280
    pointer['limitFraction'] = 200 * MPH / 280
  pointer.rotation_euler.y = -at(0.9 if tach else 0, tach)
  closed(
    'Needle' + key,
    [
      [(x, w * u, 0.00071 * v) for u, v in oval(9, 0.51)]
      for x, w in ((-0.013, 0.0026), (0, 0.0024), (0.046, 0.0013), (0.056, 0.00059))
    ],
    m['cool'],
    pointer,
  )
  lathe(
    'Hub' + key,
    [
      (-0.003, 0.0003),
      (-0.003, 0.008),
      (0.001, 0.008),
      (0.002, 0.007),
      (0.004, 0.006),
      (0.004, 0.0003),
    ],
    m['dark'],
    pointer,
    2,
    steps=40,
  )
  lathe(
    'Trim' + key,
    [(0, 0.008), (0.001, 0.0085), (0.002, 0.0078), (0.001, 0.0073)],
    m['silver'],
    pointer,
    2,
    steps=40,
  )


def gauges(cabin, origin, m):
  dial = mount('DialMount', (0, 0.986 - origin[1], -0.609 - origin[2]), cabin)
  dial.rotation_euler.x = -0.19
  block('Cluster', (0, 0.001, -0.062), (0.376, 0.158, 0.063), m['black'], dial, 0.03)
  block('TFT', (0, 0, -0.016), (0.065, 0.117, 0.021), m['dark'], dial, 0.01)
  block('InnerWindow', (0, 0, -0.006), (0.06, 0.111, 0.009), m['screen'], dial, 0.004)
  for name, w, h, y in (
    ('DisplayRoadSpeed', 0.043, 0.018, 0.032),
    ('GearWindow', 0.018, 0.026, -0.001),
    ('DisplayEngineSpeed', 0.046, 0.018, -0.027),
  ):
    block(name, (0, y, -0.001), (w, h, 0.0011), m['screen'], dial, 0.00039)
  print1 = Ink(-0.00021)
  for y, label in ((0.0481, 'KM/H'), (-0.0427, 'RPM')):
    print1.text(label, 0, y, 0.0054, weight=0.127)
  print1.line((-0.02, 0.018), (0.02, 0.018), 0.0008)
  print1.line((-0.02, -0.015), (0.02, -0.015), 0.0008)
  print1.apply('Legends', m['light'], dial)
  for s in (-1, 1):
    strip = Ink(-0.00029)
    strip.line((s * 0.012, 0.011), (s * 0.012, -0.011), 0.0013)
    strip.apply('GearRail' + str(s), m['accent'], dial)
  for tach in (True, False):
    gauge(dial, tach, m)
