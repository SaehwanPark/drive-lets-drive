"""Blue analogue faces. The game supplies the three live numeric windows."""

from math import cos, pi, radians, sin

from kit import block, lathe, material, mesh, mount

from .section import panel

# Small vector numerals derived from the sweep. All outlines are hand-set.
GLYPH = {
  '0': [
    (0.1, 0.8),
    (0.2, 0.974),
    (0.73, 1),
    (0.95, 0.82),
    (0.95, 0.19),
    (0.78, 0.01),
    (0.28, 0.003),
    (0.1, 0.19),
    (0.1, 0.8),
  ],
  '1': [(0.16, 0.773), (0.62, 1), (0.62, 0.014)],
  '2': [
    (0.08, 0.753),
    (0.22, 0.969),
    (0.757, 1),
    (0.949, 0.811),
    (0.925, 0.658),
    (0.087, 0.019),
    (0.96, 0.019),
  ],
  '3': [
    (0.07, 0.932),
    (0.81, 0.979),
    (0.952, 0.858),
    (0.926, 0.69),
    (0.405, 0.53),
    (0.898, 0.447),
    (1, 0.188),
    (0.803, 0.011),
    (0.16, 0.035),
    (0.045, 0.204),
  ],
  '4': [(0.795, 0.015), (0.795, 0.975), (0.063, 0.31), (0.996, 0.31)],
  '5': [
    (0.975, 0.955),
    (0.132, 0.955),
    (0.09, 0.566),
    (0.742, 0.6),
    (0.957, 0.464),
    (0.957, 0.146),
    (0.799, 0.015),
    (0.213, 0.015),
    (0.054, 0.18),
  ],
  '6': [
    (0.865, 0.94),
    (0.352, 0.975),
    (0.099, 0.667),
    (0.09, 0.172),
    (0.314, 0.005),
    (0.771, 0.005),
    (0.956, 0.169),
    (0.944, 0.413),
    (0.74, 0.545),
    (0.399, 0.528),
    (0.116, 0.387),
  ],
  '7': [(0.065, 0.979), (0.956, 0.979), (0.22, 0)],
  '8': [
    (0.344, 0.526),
    (0.12, 0.684),
    (0.154, 0.898),
    (0.294, 0.999),
    (0.72, 0.999),
    (0.898, 0.865),
    (0.873, 0.639),
    (0.618, 0.514),
    (0.271, 0.536),
    (0.073, 0.342),
    (0.092, 0.113),
    (0.299, 0.014),
    (0.807, 0.023),
    (0.957, 0.171),
    (0.946, 0.383),
    (0.618, 0.514),
  ],
  '9': [
    (0.9, 0.611),
    (0.681, 0.456),
    (0.247, 0.468),
    (0.068, 0.682),
    (0.152, 0.898),
    (0.331, 0.991),
    (0.757, 0.989),
    (0.929, 0.825),
    (0.9, 0.427),
    (0.768, 0.15),
    (0.577, 0.033),
    (0.105, 0.083),
  ],
}


def line(points, faces, a, b, w, z):
  x, y = a
  u, v = b
  scale = w / ((x - u) ** 2 + (v - y) ** 2) ** 0.5
  nx = (y - v) * scale
  ny = (u - x) * scale
  k = len(points)
  points.extend(
    [(x - nx, y - ny, z), (u - nx, v - ny, z), (u + nx, v + ny, z), (x + nx, y + ny, z)]
  )
  faces.append((k, k + 1, k + 2, k + 3))


def print_number(p, f, x, y, text, size):
  advance = size * 0.69
  for i, char in enumerate(text):
    left = x + (i - len(text) * 0.5) * advance
    trace = [(left + u * advance * 0.79, y + (v - 0.5) * size) for u, v in GLYPH[char]]
    for j in range(1, len(trace)):
      line(p, f, trace[j - 1], trace[j], 0.00052, -0.0107)


def face(root, m, key, x, h, r):
  dial = mount('Bowl' + key, (x, h, -0.012), root)
  lathe(
    'Bezel' + key,
    [
      (-0.003, r - 0.001),
      (0.005, r - 0.0006),
      (0.011, r),
      (0.012, r + 0.0014),
      (0.011, r + 0.003),
      (-0.005, r + 0.003),
      (-0.007, r - 0.001),
    ],
    m['seal'],
    dial,
    axis=2,
    steps=80,
  )
  lathe(
    'Face' + key,
    [
      (-0.005, 0.0006),
      (-0.005, r),
      (0.0003, r),
      (0.0005, r * 0.78),
      (0.0006, r * 0.37),
      (0.00065, 0.0006),
    ],
    m['blueDial'],
    dial,
    axis=2,
    steps=80,
  )
  return dial


def legends(points, faces, tach, x):
  if tach:
    print_number(points, faces, x + 0.003, 0.012, '1000', 0.0041)
    for n in (-1, 1):
      line(
        points,
        faces,
        (x - 0.008, 0.012 - 0.0016 * n),
        (x - 0.005, 0.012 + 0.0016 * n),
        0.00038,
        -0.0106,
      )
  else:
    for pairs in [
      [(0, 0), (0, 5)],
      [(0, 1), (2.3, 3.6)],
      [(1.1, 2), (2.3, 0)],
      [(4, 0), (4, 3.2), (5, 3.5), (6, 3), (6, 0)],
      [(6, 3), (7, 3.5), (8, 3), (8, 0)],
      [(9, -1), (11, 5)],
      [(13, 0), (13, 5)],
      [(13, 3.3), (15, 3.3), (15, 0)],
    ]:
      for i in range(1, len(pairs)):
        a, b = pairs[i - 1 : i + 1]
        line(
          points,
          faces,
          (x + (a[0] - 7) * 0.0012, 0.01 + a[1] * 0.0012),
          (x + (b[0] - 7) * 0.0012, 0.01 + b[1] * 0.0012),
          0.00036,
          -0.0106,
        )


def scale(root, m, tach):
  key = 'EngineSpeed' if tach else 'RoadSpeed'
  x, r = (-0.069, 0.052) if tach else (0.068, 0.056)
  face(root, m, key, x, 0, r)
  start = radians(211 if tach else 210)
  span = radians(242 if tach else 240)
  p, f, hot, red = [], [], [], []
  for i in range(91):
    a = start - span * i / 90
    width = 0.00067 if i % 5 == 0 else 0.000338
    length = 0.0068 if i % 10 == 0 else (0.0045 if i % 5 == 0 else 0.0028)

    def xy(radius, a=a):
      return (x + radius * cos(a), radius * sin(a))

    if tach and i >= 70:
      line(hot, red, xy(r - 0.0016), xy(r - 0.006), 0.00151, -0.0111)
    line(p, f, xy(r - 0.0017), xy(r - length), width, -0.0108)
    if i % 10 == 0:
      px, py = xy(r - 0.014)
      print_number(p, f, px, py, str(i // 10 if tach else i * 2), 0.0085 if tach else 0.0075)
  legends(p, f, tach, x)
  mesh('Print' + key, p, f, m['ice'], root)
  if tach:
    mesh('Redline', hot, red, m['warning'], root)
  # Set the electronic speedometer stop at 180. The numerical overlay
  # is independent and retains the full preset range of 320 km/h.
  axis = mount(key, (x, 0, -0.0068), root)
  axis['start'] = start
  axis['sweep'] = span * (8 / 9 if tach else 320 / 180)
  axis['limitFraction'] = 1.0 if tach else 180 / 320
  axis['windowX'] = x * 1000
  axis['windowY'] = -24
  axis.rotation_euler.y = -start
  panel(
    'Pointer' + key,
    [(-0.01, 0.0019, 0), (r - 0.004, 0.00056, 0), (r - 0.004, -0.00056, 0), (-0.01, -0.0019, 0)],
    (0, 0, 0.0018),
    m['warning'],
    axis,
  )
  lathe(
    'Boss' + key,
    [(0, 0.001), (0, 0.0076), (0.003, 0.0076), (0.004, 0.006), (0.004, 0.0005)],
    m['trim'],
    axis,
    axis=2,
    steps=28,
  )
  block(
    'Odo' + key,
    (x, -0.024, -0.0033),
    (0.049 if tach else 0.044, 0.020, 0.003),
    m['liner'],
    root,
    0.0012,
  )


def pair(root, m):
  for j, k in enumerate(('Fuel', 'Coolant')):
    x = 0.146
    h = (-1 if j == 0 else 1) * 0.0241 - 0.008
    face(root, m, k, x, h, 0.0202)
    marks = []
    lines = []
    for i in range(9):
      a = pi - 0.829 + i * 0.207
      r = 0.014 if i % 4 == 0 else 0.017
      line(
        marks,
        lines,
        (x + 0.02 * cos(a), h + 0.02 * sin(a)),
        (x + r * cos(a), h + r * sin(a)),
        0.00042,
        -0.0106,
      )
    mesh('Tick' + k, marks, lines, m['ice'], root)
    pin = mount(k, (x, h, -0.007), root)
    pin.rotation_euler.y = -2.64 if j == 0 else -3.22
    block('Arm' + k, (0.006, 0, 0.001), (0.023, 0.0013, 0.001), m['warning'], pin)
    lathe(
      'GaugePin' + k,
      [(0, 0.004), (0.004, 0.004), (0.004, 0.0002), (0, 0.0002)],
      m['trim'],
      pin,
      axis=2,
      steps=20,
    )


def build(cabin, ref, m):
  m.update(
    blueDial=material('Ink', 0x153572, 0.686, 0.018, 0x10285A),
    ice=material('SilkScreen', 0xE1F0F9, 0.37, 0.07, 0xB2DBFF),
    warning=material('Vermilion', 0xF84624, 0.28, 0.09, 0xF22F0E),
  )
  node = mount('DialMount', (0.327 - ref[0], 0.909 - ref[1], -0.438 - ref[2]), cabin)
  node.rotation_euler.x = -0.19
  block('MeterMask', (0.011, 0, -0.029), (0.36, 0.144, 0.031), m['gasket'], node, 0.014)
  block('GearWell', (0, -0.001, -0.0033), (0.019, 0.028, 0.003), m['liner'], node, 0.0013)
  scale(node, m, True)
  scale(node, m, False)
  pair(node, m)
