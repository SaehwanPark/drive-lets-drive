"""B58. Left 8,000 rpm, right 180 mph, with metric inner ring and two sub-dials."""

from math import cos, pi, sin

from kit import block, lathe, mount
from profiles import closed, oval
from stencil import Ink

START = pi
SWEEP = 1.25 * pi
SCALE = 180 * 1.609344
DISTANCE = 0.689
DROP = 0.343


def polar(a, r):
  return r * cos(a), r * sin(a)


def segment(ink, a, r, d, w):
  ink.line(polar(a, r), polar(a, d), w)


def readout(tray, m):
  # This plane is exactly parallel to the live km/h / gear / rpm glyph mesh.
  block('Recess', (0, 0.004, -0.019), (0.079, 0.127, 0.015), m['dark'], tray, 0.007)
  block('LCD', (0, 0.004, -0.009), (0.069, 0.112, 0.009), m['glassBlue'], tray, 0.003)
  for tag, y, w, h in [
    ('GearWindow', -0.001, 0.017, 0.026),
    ('DisplayRoadSpeed', 0.031, 0.044, 0.018),
    ('DisplayEngineSpeed', -0.027, 0.048, 0.018),
  ]:
    block(tag, (0, y, -0.0025), (w, h, 0.003), m['black'], tray, 0.0013)
  text = Ink(-0.0007)
  text.text('KM/H', 0, 0.047, 0.005)
  text.text('RPM', 0, -0.041, 0.005)
  text.text('6MT', -0.019, 0.004, 0.004)
  text.text('AWD', 0.019, 0.004, 0.004)
  text.apply('Readout', m['mark'], tray)
  tick = Ink(-0.0006)
  for y in [0.016, -0.015]:
    tick.line((-0.03, y), (0.03, y), 0.001)
  tick.apply('FrameLine', m['redTick'], tray)


def disc(base, m, kind):
  tach = kind == 'EngineSpeed'
  p = mount('Dial' + kind, (-0.099 if tach else 0.099, -0.006, 0), base)
  lathe(
    'Bevel' + kind,
    [
      (-0.013, 0.055),
      (-0.012, 0.064),
      (-0.004, 0.065),
      (0.002, 0.064),
      (0.005, 0.062),
      (0.004, 0.059),
      (-0.004, 0.057),
    ],
    m['dark'],
    p,
    2,
    steps=78,
  )
  lathe(
    'Lip' + kind,
    [
      (0.001, 0.062),
      (0.004, 0.063),
      (0.006, 0.062),
      (0.006, 0.061),
      (0.005, 0.0603),
      (0.001, 0.061),
    ],
    m['edge'],
    p,
    2,
    steps=84,
  )
  lathe(
    'Scale' + kind,
    [(-0.018, 0.0001), (-0.018, 0.059), (-0.009, 0.06), (-0.007, 0.056), (-0.007, 0.0001)],
    m['card'],
    p,
    2,
    steps=88,
  )
  red = Ink(-0.0057)
  white = Ink(-0.00525)
  tiny = Ink(-0.0059)
  scale = 40 if tach else 45
  for i in range(scale + 1):
    a = START - SWEEP * i / scale
    major = i % 5 == 0
    segment(white, a, 0.058, 0.051 if major else 0.0548, 0.00135 if major else 0.00071)
    if not major:
      segment(red, a, 0.0535, 0.0516, 0.00066)
    else:
      x, y = polar(a, 0.0444 if tach else 0.0421)
      white.text(
        str(i // 5 if tach else i * 4),
        x,
        y,
        0.008 if tach else 0.00585,
        aspect=0.592,
        slope=0.153,
        weight=0.124,
        tracking=0.21,
      )
  if tach:
    for i in range(29):
      a = START - SWEEP * (6700 + i * 1300 / 28) / 8000
      segment(red, a, 0.052, 0.056, 0.00145)
    # Preserve the game's redline on top of the model year's printed red band.
    segment(white, START - SWEEP * 7200 / 8000, 0.0506, 0.059, 0.0018)
    white.text('X1000 R/MIN', 0, 0.016, 0.0038)
    red.text('TURBO', 0, 0.026, 0.0047, slope=0.242, weight=0.149)
  else:
    for k in range(29):
      a = START - SWEEP * (10 * k) / SCALE
      segment(tiny, a, 0.033, 0.0356 if k % 2 == 0 else 0.034, 0.00056)
      if k > 0 and k % 2 == 0:
        x, y = polar(a, 0.028)
        tiny.text(str(k * 10), x, y, 0.00296, weight=0.148, aspect=0.518, tracking=0.163)
    white.text('MPH', 0.015, -0.039, 0.0042)
    white.text('KM/H', 0, 0.013, 0.0037)
    # Short red marker stripe within the main speed indications.
    segment(red, START - SWEEP / 2, 0.048, 0.05, 0.001)
    tiny.apply('Metric', m['pale'], p)
  white.apply('Graduations' + kind, m['mark'], p)
  red.apply('Scarlet' + kind, m['redTick'], p)
  pivot = mount(kind, (0, 0, 0.003), p)
  pivot['start'] = START
  pivot['limitFraction'] = 1.0 if tach else SCALE / 280
  pivot['sweep'] = SWEEP / pivot['limitFraction']
  pivot['windowX'] = 0
  pivot['windowY'] = -27 if tach else 31
  pivot.rotation_euler.y = -START
  closed(
    'Blade' + kind,
    [
      [(x, 0.0018 * y * k, 0.0014 * z) for y, z in oval(10, 0.613)]
      for x, k in [(-0.009, 0.95), (-0.005, 1), (0.047, 0.667), (0.056, 0.343)]
    ],
    m['pointer'],
    pivot,
  )
  lathe(
    'HubCap' + kind,
    [(0.006, 0.0001), (0.002, 0.012), (0.006, 0.012), (0.01, 0.009), (0.011, 0.0001)],
    m['seal'],
    p,
    2,
    steps=34,
  )
  sub = mount('Water' if tach else 'Fuel', (-0.023, -0.016, -0.004), p)
  small = Ink(0.001)
  for j in range(9):
    a = 2.782 + 1.944 * j / 8
    segment(small, a, 0.021, 0.016 if j % 4 == 0 else 0.019, 0.00079)
  small.text('H' if tach else 'F', -0.022, 0.007, 0.004)
  small.text('C' if tach else 'E', 0.006, -0.021, 0.004)
  small.apply('Sub' + kind, m['pale'], sub)
  line = Ink(0.0011)
  segment(line, 3.745 if tach else 3.449, 0, 0.019, 0.0014)
  line.apply('Parked' + kind, m['pointer'], sub)
  lathe(
    'Stub' + kind,
    [(0, 0.0003), (0, 0.006), (0.004, 0.005), (0.004, 0.0003)],
    m['black'],
    sub,
    2,
    steps=18,
  )


def cluster(cabin, m):
  p = mount('DialMount', (0, -DROP, -DISTANCE), cabin)
  closed(
    'InstrumentShell',
    [
      [(w * u, h * v + 0.009, z) for u, v in oval(56, 0.678)]
      for z, w, h in [
        (-0.042, 0.151, 0.068),
        (-0.038, 0.187, 0.089),
        (-0.028, 0.195, 0.099),
        (-0.021, 0.193, 0.094),
      ]
    ],
    m['card'],
    p,
  )
  # Matching the live overlay also in depth keeps its upper digits in front.
  windows = mount('ReadoutPlane', parent=p)
  windows.rotation_euler.x = -0.19
  readout(windows, m)
  for kind in ['EngineSpeed', 'RoadSpeed']:
    disc(p, m, kind)
  block('ShiftBar', (0, 0.065, -0.006), (0.041, 0.007, 0.006), m['pointer'], p, 0.002)
  for s, key in [(-1, 'L'), (1, 'R')]:
    block('Arrow' + key, (s * 0.052, 0.064, -0.017), (0.012, 0.006, 0.005), m['dark'], p, 0.002)
