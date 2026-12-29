"""Five overlapping wells and separate elapsed-time instrument. B189, B196, B201, B204, B213."""

from math import cos, pi, radians, sin, tau

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples
from stencil import Ink


def disk(tag, p, m, x, y, z, r, d):
  return closed(
    tag, [[(x + r * a, y + r * b, z + t) for a, b in oval(64)] for t in [-d, 0]], m, p, soft=False
  )


def pod(tag, p, m, r, depth, frame='hide'):
  disk(tag + 'Face', p, m['gasket'], 0, 0, 0, r, 0.024)
  lathe(
    tag + 'Tube',
    [
      (-0.05, r - 0.007),
      (-0.034, r + 0.003),
      (-0.004, r + 0.004),
      (depth - 0.002, r + 0.004),
      (depth + 0.001, r + 0.002),
      (depth, r),
      (0.002, r - 0.002),
      (-0.003, r - 0.004),
    ],
    m['gloss'],
    p,
    axis=2,
    steps=72,
  )
  lathe(
    tag + 'Ring',
    [
      (depth - 0.001, r + 0.004),
      (depth + 0.001, r + 0.004),
      (depth + 0.002, r),
      (depth, r - 0.0007),
    ],
    m[frame],
    p,
    axis=2,
    steps=84,
  )


def mark(ink, t, r, d, length):
  ink.line((cos(t) * r, sin(t) * r), (cos(t) * (r - length), sin(t) * (r - length)), d)


def pointer(tag, m, p, r, z, t, colour='orange'):
  arm = mount(tag, (0, 0, z), p)
  arm.rotation_euler = (0, -t, 0)
  closed(
    tag + 'Point',
    [
      [(x, w * a, 0.00083 * b) for a, b in oval(10, 0.48)]
      for x, w in [(-0.003, 0.0022), (0.004, 0.0021), (r, 0.00079)]
    ],
    m[colour],
    arm,
  )
  disk(tag + 'Centre', p, m['trim'], 0, 0, z + 0.0018, 0.079 * r, 0.0041)
  return arm


def large(p, m, rev):
  name = 'EngineSpeed' if rev else 'RoadSpeed'
  r = 0.063 if rev else 0.051
  pod(name, p, m, r, 0.013 if rev else 0.008, 'neutral')
  zero = radians(225)
  span = radians(267 if rev else 197)
  main = Ink(0.001)
  red = Ink(0.0011)
  steps = 9 if rev else 8
  minor = 5
  for j in range(steps * minor + 1):
    a = zero - span * j / (steps * minor)
    digit = j % minor == 0
    mark(
      red if rev and j >= 37 else main,
      a,
      r - 0.005,
      0.00181 if digit else 0.00067,
      0.0053 if digit else 0.0028,
    )
    if digit:
      value = j // minor * (1 if rev else 25)
      d = r - 0.017
      main.text(
        str(value),
        d * cos(a),
        d * sin(a),
        0.009 if rev else 0.00537,
        aspect=0.706 if rev else 0.585,
        weight=0.139,
      )
  main.text('1/MIN X 1000' if rev else 'MPH', 0, 0.016, 0.0043, weight=0.115)
  main.apply(name + 'Print', m['white'], p)
  if rev:
    red.apply('Range', m['redTick'], p)
    disk('CentrePivot', p, m['neutral'], 0, 0, 0.002, 0.006, 0.0015)
  # Needle zero is measured from +X. Live input is a fraction of the
  # game scale (8,000 rpm and 320 km/h), not of the printed last tick.
  travel = span * (8000 / 9000 if rev else 320 / (200 * 1.609344))
  needle = pointer(name, m, p, r - 0.006, 0.005, zero - (travel * 0.115 if rev else 0))
  needle['start'] = zero
  needle['sweep'] = travel
  if rev:
    needle['windowX'] = 110
    needle['windowY'] = 9
  else:
    needle['windowX'] = 0
    needle['windowY'] = -23


def auxiliaries(p, m, s, k):
  pod('Outer' + k, p, m, 0.041, 0.008)
  plate = Ink(0.001)
  for e in [1, -1]:
    cx = s * 0.006
    cy = e * 0.009
    t = -pi * 0.36 if e < 0 else pi * 0.19
    for i in range(16):
      angle = t + (i / 15 - 0.5) * 1.57
      a = 0.027
      b = a - (0.004 if i % 3 == 0 else 0.002)
      plate.line(
        (cx + s * cos(angle) * a, cy + sin(angle) * a),
        (cx + s * cos(angle) * b, cy + sin(angle) * b),
        0.0012 if i % 3 == 0 else 0.00059,
      )
    plate.text(
      ('OIL' if e > 0 else 'BAR') if s < 0 else ('F' if e > 0 else '4/4'), -0.009 * s, cy, 0.00487
    )
    g = mount(('Heat' if e > 0 else 'Amount') + k, (cx, cy, 0), p)
    pointer(
      'Static' + k + str(e),
      m,
      g,
      0.025,
      0.0031,
      (pi - 0.395 if s < 0 else 0.435) if e > 0 else (-1.983 if s < 0 else -0.979),
    )
  plate.apply('Print' + k, m['white'], p)


def cluster(cabin, m):
  datum = mount('DialMount', (0, -0.321, -0.552), cabin)
  datum.rotation_euler = (-0.19, 0, 0)
  block('PanelBase', (0, 0.003, -0.057), (0.425, 0.117, 0.032), m['gasket'], datum, 0.014)
  tach = mount('RevCard', (0, 0.021, -0.014), datum)
  speed = mount('SpeedCard', (-0.11, 0.009, -0.024), datum)
  large(tach, m, True)
  large(speed, m, False)
  for s, k in [(-1, 'L'), (1, 'R')]:
    aux = mount('Auxiliary' + k, (s * 0.197, -0.011, -0.038), datum)
    auxiliaries(aux, m, s, k)
  lcd = mount('NavCard', (0.11, 0.009, -0.024), datum)
  pod('Multi', lcd, m, 0.051, 0.008, 'neutral')
  disk('TFT', lcd, m['navy'], 0, 0, 0.001, 0.049, 0.001)
  label = Ink(0.0023)
  label.text('RPM', 0, 0.018, 0.0064, weight=0.124)
  label.text('3.8', 0, -0.024, 0.0056, slope=0.143)
  label.apply('ReadoutLegend', m['white'], lcd)
  # These three apertures sit immediately underneath the live digit geometry.
  for tag, x, y, w, h in [
    ('Engine', 0.11, 0.009, 0.051, 0.019),
    ('Engaged', 0, -0.001, 0.02, 0.026),
    ('Road', 0, -0.023, 0.047, 0.019),
  ]:
    block(tag + 'Well', (x, y, -0.0031), (w, h, 0.005), m['gloss'], datum, 0.001)
  text = Ink(-0.00052)
  text.text('KM/H', 0, -0.036, 0.0041, weight=0.15)
  text.apply('Metric', m['white'], datum)
  block('Alarm', (-0.022, 0.029, -0.008), (0.015, 0.008, 0.002), m['redTick'], datum, 0.0008)
  # Two warning telltales are updated from game state.
  tell = Ink(-0.0062)
  tell.text('P', -0.022, 0.029, 0.0052)
  tell.apply('ParkWarning', m['white'], datum)
  block('Traction', (0.025, 0.029, -0.006), (0.012, 0.006, 0.002), m['orange'], datum, 0.00079)
  rail(
    'TrimLedge',
    [
      (-0.217, -0.058, -0.034),
      (-0.146, -0.056, -0.018),
      (0, -0.046, -0.005),
      (0.146, -0.056, -0.018),
      (0.217, -0.058, -0.034),
    ],
    0.0047,
    m['jacket'],
    datum,
  )


def chronograph(p, m):
  centre = mount('Chrono', (0.022, 0.895, -0.55), p)
  centre.rotation_euler = (-0.276, 0, 0.199)
  pod('Timer', centre, m, 0.038, 0.007, 'alloy')
  # Small hood projects over the sweep at 12.
  closed(
    'TimerCap',
    [
      [(0.047 * cos(a) * r, 0.047 * sin(a) * r, d) for a in samples(0.148, pi - 0.148, 40)]
      + [(0.042 * cos(a) * r, 0.042 * sin(a) * r, d) for a in samples(pi - 0.148, 0.148, 40)]
      for r, d in [(0.901, -0.061), (1, -0.032), (1, 0.008), (0.97, 0.016)]
    ],
    m['seat'],
    centre,
  )
  plate = Ink(0.001)
  for i in range(60):
    t = pi * 0.5 - i * tau / 60
    mark(plate, t, 0.035, 0.00081 if i % 5 == 0 else 0.00039, 0.0025 if i % 5 == 0 else 0.00137)
    if i % 5 == 0:
      plate.text(str(i or 60), 0.028 * cos(t), 0.028 * sin(t), 0.0049)
  plate.text('SEC', 0, 0.013, 0.0041)
  plate.apply('TimerScale', m['white'], centre)
  disk('TimerInset', centre, m['neutral'], 0, -0.015, 0.001, 0.008, 0.003)
  minute = mount('SubDial', (0, -0.015, 0), centre)
  pointer('Minute', m, minute, 0.0062, 0.0024, pi * 0.5, 'white')
  pointer('Second', m, centre, 0.034, 0.0053, pi * 0.5)
