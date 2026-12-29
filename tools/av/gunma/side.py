"""Folded sill, four doors, the front fender extractor and the two broad arches."""

from math import cos, exp, hypot, pi, sin

from kit import block, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

FRONT = -1.34
REAR = 1.30
R = 0.394
H = 0.348
START = -1.918
END = 1.986
HINGE = -0.835
B = 0.321

# z, top of shoulder, half-breadth of the window sill, breadth of the fold
datum = stations(
  [
    (START, 0.846, 0.757, 0.816),
    (-1.734, 0.886, 0.762, 0.872),
    (-1.371, 0.913, 0.792, 0.905),
    (-1.094, 0.938, 0.817, 0.892),
    (-0.870, 0.95, 0.831, 0.866),
    (-0.505, 0.959, 0.832, 0.877),
    (0.322, 0.971, 0.828, 0.875),
    (0.786, 0.983, 0.832, 0.872),
    (1.276, 0.998, 0.823, 0.907),
    (1.523, 1.004, 0.807, 0.898),
    (1.795, 0.992, 0.765, 0.877),
    (END, 0.959, 0.722, 0.831),
  ]
)
cut = stations(
  [
    (0.19, 0),
    (0.225, -0.016),
    (0.248, -0.013),
    (0.264, 0.001),
    (0.302, 0.006),
    (0.372, 0.009),
    (0.453, 0.012),
    (0.541, 0.013),
    (0.684, 0.013),
    (0.741, 0.012),
    (0.797, 0.006),
    (0.852, 0.004),
    (0.895, 0.009),
    (0.924, 0.012),
    (0.946, 0.009),
    (0.98, -0.007),
    (1.04, -0.028),
  ]
)


def toe(z):
  if z < -0.9:
    return 0.175 + 0.01 * smooth((-z - 1.7) / 0.2)
  if z > 0.915:
    return 0.172 + 0.046 * smooth((z - 1.54) / 0.55)
  return 0.172


def crown(z):
  return datum(z)[0]


def half(y, z):
  high, edge, fold = datum(z)
  axle = FRONT if z < 0 else REAR
  flare = abs(z - axle)
  rad = hypot(flare, max(y - H, 0))
  flare_zone = (1 - smooth((rad - 0.413) / 0.158)) * smooth((0.816 - y) / 0.118)
  peak = 0.933 + 0.007 * (1 - smooth((rad - 0.399) / 0.027))
  waist = fold + cut(y)[0] - 0.009 * smooth((0.36 - y) / 0.17)
  # Crease below the handles. Continue the flare into the wider shoulder.
  ridge = high - 0.191
  waist += 0.016 * exp(-(((y - ridge) / 0.019) ** 2)) * smooth(1.2 - (abs(z) - 0.4) / 1.45)
  bottom = 0.292 + 0.017 * (z + 0.32)
  waist += (
    0.009
    * exp(-(((y - bottom) / 0.019) ** 2))
    * smooth((z + 0.893) / 0.235)
    * smooth((1.018 - z) / 0.278)
  )
  flare_zone *= smooth((z - START) / 0.099) * smooth((END - z) / 0.151)
  x = mix(waist, peak, flare_zone)
  for latch in (0.198, 1.132):
    x -= 0.015 * exp(-(((z - latch) / 0.063) ** 4) - ((y - (crown(latch) - 0.134)) / 0.043) ** 2)
  return min(0.94, mix(x, edge, smooth((y - high + 0.073) / 0.073)))


def skin(s, y, z, offset=0):
  return s * (half(y, z) + offset), y, z


def flank(parent, m, s, key, axle):
  front = axle < 0
  mark = ('Fore' if front else 'Aft') + key
  lo = axle - R
  hi = axle + R
  # Follow the opening continuously. The vertical pieces on either side
  # are strips of their own so the arch lip turns down to meet the sill.
  arc = [(axle + R * sin(a), H + R * cos(a), a) for a in samples(-pi / 2, pi / 2, 60)]
  roll = []
  for side, z in ((-1, lo), (1, hi)):
    chain = [(z, y, side * pi / 2) for y in samples(toe(z), H, 8)]
    if side < 0:
      roll += chain[:-1]
    else:
      roll += arc + list(reversed(chain[:-1]))
  lip = []
  for z, y, a in roll:
    x = half(y, z)
    lip.append(
      [
        (s * (x - u), y + v * cos(a), z + v * sin(a))
        for u, v in (
          (0.049, 0.002),
          (0.014, 0),
          (0.006, 0),
          (0.002, 0.001),
          (0, 0.003),
          (0, 0.008),
          (0.002, 0.011),
        )
      ]
    )
  sheet('BeadArch' + mark, lip, m['coat'], parent, flip=s < 0)
  inside = []
  for z, y, a in roll:
    back = 0.514 if front else 0.662
    inside.append(
      [
        (s * x, y + r * cos(a), z + r * sin(a))
        for x, r in ((half(y, z) - 0.04, 0.005), (0.788, 0.008), (back + 0.04, 0.021), (back, 0.02))
      ]
    )
  sheet('Well' + mark, inside, m['liner'], parent, flip=s > 0)
  # The inside wall is behind the full swept tyre, including the outer
  # shoulder on rebound at steering lock.
  x = s * (0.511 if front else 0.66)
  sheet(
    'ArchBack' + mark,
    [[(x, mix(0.168, y + 0.03, t), z) for z, y, a in arc] for t in (0, 0.51, 1)],
    m['liner'],
    parent,
    flip=s > 0,
  )

  def panel(tag, points):
    grid = [[skin(s, mix(y, crown(z), u), z) for z, y in points] for u in samples(0, 1, 44)]
    sheet(tag + mark, grid, m['coat'], parent, flip=s > 0)

  panel('LipTop', [(z, y) for z, y, a in arc])
  if front:
    panel('FrontSkirt', [(z, toe(z)) for z in samples(START, lo, 17)])
    panel('Trailing', [(z, toe(z)) for z in samples(hi, HINGE - 0.003, 17)])
  else:
    panel('Forward', [(z, toe(z)) for z in samples(0.877, lo, 7)])
    panel('RearSkirt', [(z, toe(z)) for z in samples(hi, END, 23)])


def centre(y):
  return B + 0.032 * (y - 0.970) - 0.01 * sin((y - 0.215) * 4.267)


def boundary(u):
  return HINGE + 0.008 * (1 - u) ** 2


def handle(p, m, s, key, fore):
  tag = ('Driver' if fore else 'Back') + key
  z = 0.198 if fore else 1.132
  y = crown(z) - 0.134
  x = half(y, z) + 0.013
  closed(
    'Handle' + tag,
    [
      [(s * (x + dx + r * 0.013 * u), y + r * 0.013 * v, z + d) for u, v in oval(16, 0.629)]
      for d, dx, r in (
        (-0.091, -0.019, 0.23),
        (-0.083, -0.003, 0.858),
        (-0.068, 0.011, 1),
        (-0.041, 0.019, 0.934),
        (0.044, 0.019, 0.921),
        (0.065, 0.016, 1.026),
        (0.085, 0.002, 0.948),
        (0.091, -0.014, 0.42),
      )
    ],
    m['coat'],
    p,
  )
  block('Latch' + tag, (s * (x + 0.012), y, 0.057 + z), (0.025, 0.021, 0.01), m['gloss'], p, 0.004)
  mount(('PullPoint' if fore else 'AftPull') + key, (s * (x + 0.019), y, z), p)


def vent(coach, m, s, key):
  # The narrow vertical vent stands forward of the door cut. Its
  # descending rear edge leads into the upper face of the sill.
  def slot(y):
    return -0.873 - 0.018 * smooth((y - 0.21) / 0.36), 0.035 - 0.017 * smooth((y - 0.222) / 0.32)

  box = []
  for y in samples(0.214, 0.57, 31):
    c, w = slot(y)
    box.append(
      [(s * min(0.937, half(y, c + w * u) + 0.0048), y, c + w * u) for u in samples(-1, 1, 8)]
    )
  sheet('Duct' + key, box, m['gloss'], coach, flip=s > 0)
  for j, y in enumerate(samples(0.232, 0.557, 21)):
    c, w = slot(y)
    rail(
      'Slot' + str(j) + key,
      [(s * min(0.938, half(y, z) + 0.006), y, z) for z in samples(c - w, c + w, 7)],
      0.00165,
      m['seal'],
      coach,
      steps=5,
    )
  for d in (-1, 1):
    rail(
      'Fold' + str(d) + key,
      [(s * min(0.934, abs(x)), y, z) for row in box for x, y, z in [row[0 if d < 0 else -1]]],
      0.005,
      m['coat'],
      coach,
    )
  closed(
    'Sabre' + key,
    [
      [(s * (min(0.936, half(y, z) + 0.009) + 0.003 * u), y + v * h, z) for u, v in oval(12, 0.34)]
      for z, y, h in (
        (-1.052, 0.593, 0.005),
        (-1.032, 0.582, 0.017),
        (-0.985, 0.577, 0.02),
        (-0.918, 0.574, 0.021),
        (-0.84, 0.572, 0.023),
      )
    ],
    m['foil'],
    coach,
  )


def doors(coach, cabin, origin, m, s, key):
  flank(coach, m, s, key, FRONT)
  flank(coach, m, s, key, REAR)
  vent(coach, m, s, key)
  # Place the hinge in the eye assembly. Author the metal, card and
  # window in the same ground frame via a single cancelling transform.
  hx, hy, hz = s * 0.867, 0.628, HINGE
  x, y, z = origin
  hinge = mount('DoorHinge' + key, (hx - x, hy - y, hz - z), cabin)
  frame = mount('Leaf' + key, (-hx, -hy, -hz), hinge)

  def door(u, v, fore=True):
    y = mix(0.219, 0.967, u)
    a, b = (boundary(u) + 0.0012, centre(y) - 0.0022) if fore else (centre(y) + 0.0022, 0.877)
    z = mix(a, b, v)
    return skin(s, mix(0.219, crown(z), u), z)

  for fore, parent, name in ((True, frame, 'FrontDoor'), (False, coach, 'BackDoor')):
    rows = [[door(u, v, fore) for v in samples(0, 1, 51)] for u in samples(0, 1, 51)]
    sheet(name + key, rows, m['coat'], parent, flip=s > 0)
    if fore:
      for j, seam in enumerate(([row[0] for row in rows], [row[-1] for row in rows], rows[0])):
        return_edge = [[(x - s * d, y, z) for x, y, z in seam] for d in (0, 0.005, 0.077)]
        sheet('FoldedDoor' + key + str(j), return_edge, m['coat'], frame, flip=(s < 0) ^ (j == 0))
        rail('SealDoor' + key + str(j), seam, 0.0022, m['seal'], frame)
    handle(parent, m, s, key, fore)
  # Door edge climbs over the rear arch. Keep the inner skin fixed.
  edge = stations(
    [
      (0, 0.727),
      (0.018, 0.808),
      (0.047, 0.84),
      (0.151, 0.874),
      (0.288, 0.888),
      (0.465, 0.931),
      (0.58, 1.012),
      (0.679, 1.135),
      (0.74, 1.283),
      (0.786, 1.33),
      (0.907, 1.36),
      (1, 1.375),
    ]
  )
  seam = []
  for u in samples(0, 1, 97):
    z = edge(u)[0]
    y = mix(0.219, crown(z), u)
    seam.append((s * min(0.9374, half(y, z) + 0.00174), y, z))
  rail('BackCut' + key, seam, 0.0026, m['seal'], coach)
  rail(
    'Kick' + key,
    [skin(s, 0.218, z, 0.001) for z in samples(0.29, 0.816, 14)],
    0.0024,
    m['seal'],
    coach,
  )
  closed(
    'Rocker' + key,
    [
      [
        (s * x, y, z)
        for x, y in [
          (0.765, 0.143),
          (0.881, 0.143),
          (0.922, 0.155),
          (0.929, 0.161),
          (0.928, 0.181),
          (0.912, 0.191),
          (0.863, 0.209),
          (0.854, 0.219),
          (0.832, 0.226),
          (0.795, 0.223),
          (0.759, 0.191),
        ]
      ]
      for z in (-0.949, -0.91, 0.846, 0.909)
    ],
    m['coat'],
    coach,
  )
  rail(
    'Step' + key,
    [(s * 0.91, 0.188, z) for z in [-0.922, -0.7, 0.698, 0.895]],
    0.0037,
    m['gloss'],
    coach,
  )
  for name, z0 in [('Post', 0.326), ('Pillar', -0.855)]:
    z1 = z0 - 0.009 if z0 > 0 else z0 + 0.009
    closed(
      name + key,
      [
        [(s * (0.792 + 0.037 * u), y, z1 + v * 0.022) for u, v in oval(14, 0.48)]
        for y in (0.199, 0.23, 0.841, 0.966)
      ],
      m['coat'],
      coach,
    )
  block(
    'Threshold' + key, (s * 0.762, 0.227, -0.265), (0.117, 0.059, 1.149), m['pearl'], coach, 0.016
  )
  block('Scuff' + key, (s * 0.768, 0.257, -0.21), (0.066, 0.008, 0.648), m['trim'], coach, 0.003)
  return frame
