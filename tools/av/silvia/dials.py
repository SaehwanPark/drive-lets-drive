"""Titanium binnacle, silver cards and independent positive-X pointers."""

from math import cos, pi, sin

from kit import block, lathe, material, mount, rail
from profiles import closed, oval
from stencil import Ink


def socket(node, key, r, m):
  for label, profile, mat in [
    (
      'Seat',
      [
        (-0.021, 0.002),
        (-0.021, r + 0.004),
        (-0.005, r + 0.004),
        (0.006, r + 0.003),
        (0.007, r + 0.001),
        (0.005, r),
        (-0.004, r),
        (-0.004, 0.002),
      ],
      'gasket',
    ),
    (
      'Collar',
      [(0, r), (0.006, r), (0.007, r + 0.0014), (0.006, r + 0.0023), (0, r + 0.0023)],
      'alloy',
    ),
    ('Card', [(-0.006, 0.0005), (-0.006, r), (-0.003, r), (-0.003, 0.0005)], 'dial'),
  ]:
    lathe(label + key, profile, m[mat], node, axis=2, steps=72)


def spindle(node, key, r, start, sweep, m):
  axis = mount(key, (0, 0, 0.002), node)
  axis.rotation_euler.y = -start
  axis['start'] = start
  axis['sweep'] = sweep
  closed(
    key + 'Needle',
    [
      [(x, u * w, h * v) for u, v in oval(8, 0.68)]
      for x, w, h in [
        (-r * 0.192, 0.0015, 0.001),
        (-r * 0.163, 0.002, 0.0011),
        (0, 0.00184, 0.0013),
        (0.69 * r, 0.0011, 0.00094),
        (0.952 * r, 0.00065, 0.00052),
      ]
    ],
    m['needle'],
    axis,
  )
  lathe(
    key + 'Pin',
    [(0.003, 0.0003), (0.003, 0.127 * r), (0.006, 0.131 * r), (0.008, 0.116 * r), (0.008, 0.0003)],
    m['seal'],
    node,
    axis=2,
    steps=26,
  )
  return axis


def instrument(base, key, x, y, r, tach, m):
  node = mount(key + 'Cup', (x, y, -0.016), base)
  socket(node, key, r, m)
  ink = Ink(-0.0026)
  hot = Ink(-0.0025)
  first = 3.66 if tach else 3.58
  extent = 4.165 if tach else 3.956
  for i in range(46):
    a = first - i * extent / 45
    u, v = cos(a), sin(a)
    big = i % 5 == 0
    hi = r - 0.0009
    lo = r - (0.0053 if big else 0.0028)
    target = hot if tach and i >= 36 else ink
    target.line((u * lo, v * lo), (u * hi, v * hi), 0.001 if big else 0.000643)
    if big:
      mid = r - 0.0119
      text = str(i // 5 if tach else i * 4)
      ink.text(
        text, u * mid, v * mid, 0.0076 if tach else 0.0052, aspect=0.558, weight=0.152, slope=0.141
      )
    if tach and i >= 36:
      a1 = first - extent * (i + 0.936) / 45
      hot.line(
        (u * (hi - 0.0013), v * (hi - 0.0013)),
        (cos(a1) * (hi - 0.0013), sin(a1) * (hi - 0.0013)),
        0.00287,
      )
  ink.text(
    'X1000 R/MIN' if tach else 'KM/H', 0, 0.015, 0.00411, aspect=0.535, slope=0.127, weight=0.127
  )
  ink.apply('Index' + key, m['print'], node)
  if tach:
    hot.apply('SpeedLimit', m['needle'], node)
  axis = spindle(node, key, r, first, extent * (8000 / 9000 if tach else 320 / 180), m)
  if not tach:
    axis['limitFraction'] = 180 / 320
  axis['windowX'] = 94 if tach else -96
  axis['windowY'] = -17


def auxiliaries(base, m):
  node = mount('TwinMeters', (0.102, 0.006, -0.016), base)
  socket(node, 'Aux', 0.043, m)
  ink = Ink(-0.0026)
  for s, name in [(-1, 'Fuel'), (1, 'Water')]:
    x = 0.026 * s
    y = 0.014 - 0.006 * s
    for i in range(5):
      ang = (0.84 - 0.42 * i) + (0.0 if s < 0 else pi)
      u, v = cos(ang), sin(ang)
      ink.line((x + u * 0.017, y + v * 0.017), (x + u * 0.019, y + v * 0.019), 0.0008)
      if i in [0, 4]:
        text = ('F' if i == 0 else 'E') if s < 0 else ('C' if i == 0 else 'H')
        ink.text(text, x + 0.015 * u, y + 0.021 * v, 0.0049)
    lathe(
      'Point' + name,
      [(0.001, 0.0001), (0.001, 0.004), (0.003, 0.004), (0.003, 0.0001)],
      m['seal'],
      node,
      center=(x, y, 0),
      axis=2,
      steps=24,
    )
    rail(
      'Indication' + name,
      [(x, y, 0.001), (x - s * 0.015, y - 0.006, 0.001)],
      0.00088,
      m['needle'],
      node,
      steps=6,
    )
  ink.apply('AuxPrint', m['print'], node)


def binnacle(room, m):
  # The eyebrow returns over the dials, leaving room behind the spokes.
  contour = [
    (-0.189, -0.06),
    (-0.184, 0.009),
    (-0.173, 0.044),
    (-0.146, 0.072),
    (-0.097, 0.095),
    (-0.047, 0.106),
    (0, 0.109),
    (0.047, 0.106),
    (0.097, 0.095),
    (0.146, 0.072),
    (0.173, 0.044),
    (0.184, 0.009),
    (0.189, -0.06),
  ]
  rows = []
  for x, y in contour:
    rows.append(
      [
        (-0.351 + x * w, 0.784 + y * h, z)
        for w, h, z in [
          (1.06, 0.31, -0.654),
          (1.074, 0.847, -0.532),
          (1.031, 1.143, -0.461),
          (0.999, 1.147, -0.402),
          (0.98, 1.098, -0.383),
          (0.949, 1.043, -0.381),
          (0.918, 0.947, -0.391),
          (0.896, 0.933, -0.512),
        ]
      ]
    )
  closed('HoodedCluster', rows, m['grain'], room)
  rail(
    'ShadowLine',
    [(x * 0.936 - 0.351, 0.784 + y * 0.98, -0.385) for x, y in contour],
    0.004,
    m['side'],
    room,
  )


def display(base, label, x, y, w, h, m):
  block('Rebate' + label, (x, y, -0.006), (w + 0.0055, h + 0.005, 0.008), m['dark'], base, 0.002)
  block(label, (x, y, -0.0023), (w + 0.002, h + 0.002, 0.004), m['gasket'], base, 0.0017)


def load(cabin, ref, m):
  pos = (-0.674, 0.972, -0.525)
  node = mount('PillarPod', tuple(x - y for x, y in zip(pos, ref, strict=True)), cabin)
  node.rotation_euler.z = 0.382
  node.rotation_euler.x = -0.18
  closed(
    'GaugeBack',
    [
      [(r * u, r * v, z) for u, v in oval(36)]
      for r, z in [
        (0.021, -0.102),
        (0.039, -0.078),
        (0.038, -0.041),
        (0.034, -0.006),
        (0.032, 0.003),
      ]
    ],
    m['grain'],
    node,
  )
  unit = mount('LoadMeter', (0, 0, 0.011), node)
  socket(unit, 'Load', 0.026, m)
  ink = Ink(-0.0026)
  for i in range(21):
    v = 3.92 - i * 4.7 / 20
    u, w = cos(v), sin(v)
    k = 0.021 if i % 4 == 0 else 0.023
    ink.line((u * k, w * k), (u * 0.025, w * 0.025), 0.00084 if i % 4 == 0 else 0.000567)
    if i in [0, 10, 20]:
      ink.text(str(5 * i), u * 0.0165, w * 0.017, 0.0037, weight=0.161)
  ink.text('LOAD', -0.0025, -0.017, 0.00369, weight=0.161)
  ink.apply('PodPrint', m['print'], unit)
  spindle(unit, 'LoadPointer', 0.026, 3.92, 4.7, m)


def build(room, cabin, ref, m):
  m['dial'] = material('OrangeReflection', 0xCDC9BC, 0.396, 0.228, 0xCE7632)
  m['print'] = material('GraphitePrint', 0x121518, 0.569, 0.042)
  binnacle(room, m)
  base = mount('DialMount', (0, 0.791 - ref[1], -0.442 - ref[2]), cabin)
  block('Recess', (0, 0, -0.083), (0.362, 0.143, 0.073), m['seal'], base, 0.024)
  closed(
    'Fascia',
    [[(u * 0.177, 0.011 + 0.078 * v, z) for u, v in oval(44, 0.688)] for z in [-0.064, -0.031]],
    m['alloy'],
    base,
    soft=False,
  )
  instrument(base, 'RoadSpeed', -0.101, 0.004, 0.042, False, m)
  instrument(base, 'EngineSpeed', 0, 0.022, 0.052, True, m)
  auxiliaries(base, m)
  for s in [-1, 1]:
    for i, x, y in [(1, 0.053, 0.058), (2, 0.068, 0.052), (3, 0.06, 0.043)]:
      lathe(
        f'Telltale{i}{s}',
        [(0, 0.0001), (0, 0.006), (0.005, 0.006), (0.005, 0.0001)],
        m['gasket'],
        base,
        axis=2,
        center=(s * x, y, -0.033),
        steps=20,
      )
  display(base, 'DisplayRoadSpeed', -0.096, -0.017, 0.0396, 0.0164, m)
  display(base, 'DisplayEngineSpeed', 0.094, -0.017, 0.0437, 0.016, m)
  display(base, 'GearWindow', 0, -0.001, 0.014, 0.023, m)
  load(cabin, ref, m)
