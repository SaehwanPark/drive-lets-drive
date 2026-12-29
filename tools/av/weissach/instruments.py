"""B127–133. Five stand-alone black bezels. Keep the three game apertures on the tilted plane."""

from math import cos, pi, radians, sin, tau

from kit import block, lathe, mount, rail
from profiles import closed, oval
from stencil import Ink


def pin(name, p, m, x, y, r, z, length):
  closed(
    name,
    [[(x + r * a, y + r * b, d) for a, b in oval(32)] for d in [z - length, z]],
    m,
    p,
    soft=False,
  )


def well(tag, frame, m, x, y, r):
  seat = mount(tag, (x, y, -0.012), frame)
  pin(tag + 'Card', seat, m['dial'], 0, 0, r, 0.00001, 0.021)
  lathe(
    tag + 'Tube',
    [
      (-0.038, r - 0.006),
      (-0.017, r + 0.005),
      (0.01, r + 0.004),
      (0.012, r + 0.003),
      (0.013, r),
      (0.011, r - 0.0017),
      (0.001, r - 0.0023),
      (-0.003, r - 0.005),
    ],
    m['gasket'],
    seat,
    axis=2,
    steps=80,
  )
  lathe(
    tag + 'Bright',
    [
      (0.011, r + 0.003),
      (0.0124, r + 0.0032),
      (0.0132, r),
      (0.0122, r - 0.0014),
      (0.0119, r + 0.00087),
    ],
    m['dark'],
    seat,
    axis=2,
    steps=80,
  )
  # Glass sits behind the live digits and in front of the individual needles.
  pin(tag + 'Glass', seat, m['crystal'], 0, 0, r - 0.0012, 0.00945, 0.00056)
  return seat


def hand(label, p, m, x, y, r, a, z=0.005, thick=0.00186):
  base = mount(label + 'Bush', (x, y, z), p)
  hub = mount(label, parent=base)
  hub.rotation_euler.y = -a
  closed(
    label + 'Arrow',
    [
      [(q, v * w, u * 0.00074) for u, v in oval(12, 0.411)]
      for q, w in [
        (-0.004, thick * 0.86),
        (0.004, thick),
        (0.68 * r, thick * 0.717),
        (r, thick * 0.374),
      ]
    ],
    m['verm'],
    hub,
  )
  pin(label + 'Pivot', base, m['lug'], 0, 0, thick * 3.18, -0.00084, 0.0029)
  return hub


def tick(ink, t, r, d, w, x=0, y=0):
  ink.line((x + r * cos(t), y + r * sin(t)), (x + (r - d) * cos(t), y + (r - d) * sin(t)), w)


def large(frame, m, rev):
  tag = 'Engine' if rev else 'Road'
  x = 0 if rev else 0.124
  y = 0.018 if rev else 0.014
  r = 0.059 if rev else 0.055
  p = well(tag + 'Can', frame, m, x, y, r)
  white = Ink(0.001)
  red = Ink(0.0011)
  zero = radians(225 if rev else 234)
  step = radians(33.75 / 5 if rev else 9)
  for i in range(41 if rev else 31):
    a = zero - i * step
    major = i % 5 == 0 if rev else i % 4 == 2
    middle = not rev and i % 2 == 0
    if not rev and i == 0:
      continue
    tick(
      red if (i >= 34 if rev else i == 5) else white,
      a,
      r - 0.007,
      0.0068 if major else 0.00403,
      0.0019 if major else 0.00081,
    )
    if rev and i % 5 == 0 and 0 < i < 40:
      white.text(str(i // 5), 0.041 * cos(a), 0.041 * sin(a), 0.00886, aspect=0.934, weight=0.183)
    if middle:
      h = 0.00435 if major else 0.00324
      rho = 0.0369 if major else 0.0391
      white.text(str(10 * i), rho * cos(a), rho * sin(a), h, aspect=0.619, weight=0.138)
  if rev:
    white.text('1/MIN X 1000', 0, 0.013, 0.00364, tracking=0.151)
    annunciator = Ink(0.0012)
    for s in (-1, 1):
      annunciator.line((s * 0.016, 0.024), (s * 0.007, 0.024), 0.002)
      for j in (-1, 1):
        annunciator.line((s * 0.016, 0.024), (s * 0.013, 0.024 + j * 0.003), 0.002)
    annunciator.apply('TurnSignal', m['rubber'], p)
  else:
    white.text('KM/H', 0, -0.0315, 0.00348, weight=0.138)
    white.text('RPM', 0, 0.0304, 0.00334)
    rail('TripReset', [(0, -0.04, 0.008), (0, -0.04, 0.023)], 0.0019, m['gasket'], p)
    pin('TripKnob', p, m['lug'], 0, -0.04, 0.0026, 0.025, 0.007)
  white.apply(tag + 'Print', m['ivory'], p)
  red.apply(tag + 'Range', m['alert'], p)
  # 4,000 rpm and 160 km/h point vertically. The sim feeds a fraction
  # of the next full thousand (9k) or of the game's 320 km/h scale.
  pivot = hand(tag + 'Speed', p, m, 0, 0, r - 0.009, zero - (4.75 * step if rev else 0))
  pivot['start'] = zero
  pivot['sweep'] = step * (45 if rev else 32)
  pivot['limitFraction'] = 8 / 9 if rev else 300 / 320
  pivot['windowX'] = 124
  pivot['windowY'] = 32 if rev else 5


def twin(frame, m, inner):
  tag = 'Lube' if inner else 'Level'
  p = well(tag + 'Can', frame, m, -0.121 if inner else -0.226, 0.017, 0.053 if inner else 0.042)
  plate = Ink(0.001)
  red = Ink(0.0011)
  for s, k in [(-1, 'L'), (1, 'R')]:
    cx = (0.015 if inner else 0.012) * s
    cy = -0.001
    h = 0.026 if inner else 0.021
    for j in range(6):
      a = radians(-49 + j * 18)
      vx = s * cos(a)
      vy = sin(a)
      hot = (s < 0 and inner and j == 5) or (not inner and j == 0)
      tick(
        red if hot else plate, a if s > 0 else pi - a, h, 0.0044, 0.0038 if hot else 0.00125, cx, cy
      )
      if s > 0 and inner:
        plate.text(str(j), cx + vx * (h - 0.007), cy + vy * (h - 0.007), 0.00334, aspect=0.872)
      if j:
        b = a - radians(18)
        plate.line((cx + s * h * cos(b), cy + h * sin(b)), (cx + vx * h, cy + vy * h), 0.0009)
    if not inner or s < 0:
      plate.text('TANK' if not inner and s < 0 else 'TEMP' if inner else 'OIL', cx, -0.014, 0.0032)
    else:
      plate.text('BAR', cx, -0.014, 0.0036)
    tilt = (-0.148 if s < 0 else 0.183) if inner else (-0.058 if s > 0 else 0.227)
    hand(tag + 'Needle' + k, p, m, cx, cy, h - 0.001, tilt if s > 0 else pi - tilt, thick=0.00124)
  plate.apply(tag + 'Text', m['ivory'], p)
  red.apply(tag + 'Reserve', m['alert'], p)
  for j, y in enumerate([0.021, -0.024]):
    n = 3 if inner else 2
    for i in range(n):
      block(
        tag + 'Tile' + str(j) + str(i),
        (0.014 * (i - (n - 1) * 0.5), y, 0.00146),
        (0.0125, 0.009, 0.0011),
        m['warning'],
        p,
        0.00046,
      )
  if inner:
    block('ParkingLens', (0, 0.021, 0.00291), (0.0123, 0.0091, 0.0014), m['alert'], p, 0.0006)
    park = Ink(0.00379)
    park.text('P', 0, 0.021, 0.0059, weight=0.163)
    park.apply('ParkWarning', m['ivory'], p)


def clock(frame, m):
  p = well('Quartz', frame, m, 0.232, 0.017, 0.042)
  label = Ink(0.001)
  label.text('QUARTZ', 0, 0.011, 0.00361, aspect=0.719)
  for i in range(12):
    a = pi / 2 - tau * i / 12
    tick(label, a, 0.035, 0.0057 if i % 3 == 0 else 0.0027, 0.00169 if i % 3 == 0 else 0.00084)
    label.text(
      str(i or 12),
      0.026 * cos(a),
      0.026 * sin(a),
      0.00476 if i % 3 == 0 else 0.00381,
      aspect=0.734,
      weight=0.147,
    )
  label.apply('ClockNumerals', m['ivory'], p)
  hand('Hour', p, m, 0, 0, 0.021, pi, 0.0052, 0.00151)
  hand('Minute', p, m, 0, 0, 0.034, pi / 6, 0.008, 0.00105)


def cluster(cabin, m):
  frame = mount('DialMount', (0, -0.318, -0.526), cabin)
  frame.rotation_euler.x = -0.19
  block('ClusterShell', (0, 0.018, -0.054), (0.547, 0.146, 0.059), m['skin'], frame, 0.028)
  block('ClockPanel', (0, 0.018, -0.029), (0.543, 0.136, 0.015), m['skin'], frame, 0.006)
  for inner in [True, False]:
    large(frame, m, inner)
    twin(frame, m, inner)
  clock(frame, m)
  for tag, x, y, w, h in [
    ('Road', 0.124, 0.005, 0.0435, 0.0186),
    ('Engine', 0.124, 0.032, 0.0467, 0.0181),
    ('Engaged', 0, -0.001, 0.0178, 0.026),
  ]:
    block(tag + 'Well', (x, y, -0.0021), (w, h, 0.0031), m['gasket'], frame, 0.00098)
  # Perforated sounder between the two large cases.
  pin('BuzzerCover', frame, m['rubber'], -0.064, -0.032, 0.009, -0.012, 0.011)
  for i in range(8):
    a = tau * i / 8
    pin(
      'BuzzerSlot' + str(i),
      frame,
      m['gasket'],
      -0.064 + 0.004 * cos(a),
      -0.032 + 0.004 * sin(a),
      0.00072,
      -0.0117,
      0.001,
    )
