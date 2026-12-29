"""Both rear doors follow the rising belt. The short fronts have live hinges."""

from math import cos, hypot, pi, sin, sqrt

from kit import block, lathe, mount, rail, sheet

from .metal import SIDES, ease, mix, press, profile, roll, steps

NOSE = -2.032
CUT = -0.703
POST = 0.395
END = 2.065
SILL = 0.238

BROWS = (
  (-2.032, 0.736),
  (-1.83, 0.761),
  (-1.42, 0.801),
  (-1.10, 0.846),
  (-0.703, 0.897),
  (-0.45, 0.906),
  (0.402, 0.919),
  (1.145, 0.929),
  (1.397, 0.944),
  (1.72, 0.949),
  (2.03, 0.893),
  (2.065, 0.879),
)
FOLD = (
  (-2.032, 0.692),
  (-1.817, 0.797),
  (-1.654, 0.826),
  (-1.26, 0.834),
  (-0.832, 0.83),
  (0, 0.829),
  (0.866, 0.832),
  (1.26, 0.834),
  (1.798, 0.828),
  (1.99, 0.797),
  (2.065, 0.717),
)
CURVE = (
  (0.16, -0.061),
  (0.239, -0.044),
  (0.344, -0.016),
  (0.524, -0.003),
  (0.656, 0.001),
  (0.724, 0.0),
  (0.835, -0.017),
  (0.893, -0.048),
  (0.945, -0.071),
)


def brow(z):
  return profile(z, BROWS)


def radius(z):
  return 0.377 if z < 0 else 0.354


def sill(z):
  dy = abs(abs(z) - 1.26)
  y = SILL
  r = radius(z)
  if dy <= r:
    y = 0.314 + sqrt(max(0, r * r - dy * dy))
  if z < -1.636:
    y = max(y, 0.507 + 0.018 * ease((-z - 1.71) / 0.32))
  if z > 1.61:
    y = max(y, 0.225 + 0.298 * ease((z - 1.604) / 0.079))
  return y


def flank(z, y):
  turn = abs(abs(z) - 1.26)
  r = hypot(turn, max(0, y - 0.314)) - radius(z)
  flare = 0.0136 * (1 - ease((r - 0.007) / 0.045)) * ease((y - 0.237) / 0.27)
  flare += 0.0038 * ease((y - 0.361) / 0.346) * (1 - ease((r - 0.049) / 0.12))
  pocket = (
    0.053 * ease((z - 1.785) / 0.191) * ease((y - 0.57) / 0.059) * (1 - ease((y - 0.797) / 0.083))
  )
  return min(0.8442, profile(z, FOLD) + profile(y, CURVE) + flare) - pocket


def surface(side, z, y, offset=0):
  return side * (flank(z, y) + offset), y, z


def edge(z):
  return flank(z, brow(z))


def stations(a, b):
  cuts = steps(a, b, max(10, round((b - a) / 0.033)))
  for center in (-1.26, 1.26):
    r = radius(center)
    cuts.extend(
      center + r * sin(u) for u in steps(-pi / 2, pi / 2, 52) if a < center + r * sin(u) < b
    )
    for d in [-1, 1]:
      for extra in [0.002, 0.013, 0.025, 0.059]:
        z = center + d * (r + extra)
        if a < z < b:
          cuts.append(z)
  return sorted({round(c, 6) for c in cuts})


def panel(s, key, a, b, m, parent):
  cols = []
  foot = []
  top = []
  for z in stations(a, b):
    base = sill(z)
    hi = brow(z)
    cols.append(
      [
        surface(s, z, mix(base, hi, f))
        for f in [
          0,
          0.012,
          0.026,
          0.06,
          0.09,
          0.13,
          0.2,
          0.3,
          0.42,
          0.51,
          0.6,
          0.67,
          0.73,
          0.78,
          0.82,
          0.86,
          0.9,
          0.935,
          0.96,
          0.98,
          0.993,
          1,
        ]
      ]
    )
    foot.append(
      [surface(s, z, base), surface(s, z, base, -0.006), surface(s, z, base + 0.005, -0.014)]
    )
    top.append(
      [surface(s, z, hi), surface(s, z, hi + 0.001, -0.005), surface(s, z, hi - 0.01, -0.026)]
    )
  sheet(key, cols, m['coat'], parent, flip=s < 0)
  sheet('Hem' + key, foot, m['deep'], parent, flip=s < 0)
  sheet('Top' + key, top, m['coat'], parent, flip=s > 0)


def arches(side, key, m, parent):
  for axle, tag in [(-1.26, 'F' + key), (1.26, 'R' + key)]:
    r = radius(axle)
    reveal = []
    liner = []
    for a in steps(-pi / 2, pi / 2, 52):

      def lip(off, inset, axle=axle, r=r, a=a):
        z = axle + (r + off) * sin(a)
        y = 0.314 + (r + off) * cos(a)
        y = max(y, sill(z)) if abs(z) > 1.636 or z > 1.61 else y
        return surface(side, z, y, inset)

      z = axle + r * sin(a)
      y = 0.314 + r * cos(a)
      if y < sill(z) - 0.002 and abs(z) > 1.57:
        continue
      reveal.append(
        [
          lip(0.027, 0.0004),
          lip(0.014, 0.0008),
          lip(0.005, 0.0006),
          lip(0.001, -0.003),
          lip(0.001, -0.014),
        ]
      )
      x = 0.47 if axle < 0 else 0.515
      liner.append([(side * x, y, z), (side * 0.662, y, z), lip(0, -0.014)])
    sheet('Rolled' + tag, reveal, m['coat'], parent, flip=side > 0)
    sheet('Black arch' + tag, liner, m['liner'], parent, flip=side < 0)
    for d in (-1, 1):
      z = axle + d * (r + 0.005)
      if abs(z) < 1.26:
        block(
          'Liner foot' + tag,
          (side * 0.671, 0.268, z),
          (0.227, 0.14, 0.014),
          m['liner'],
          parent,
          0.005,
        )


def band(s, key, a, b, m, node):
  rows = []
  for z in steps(a, b, 44):
    y = 0.554 + 0.011 * z
    f = 0.09 + 0.91 * min(ease((z - a) / 0.028), ease((b - z) / 0.028))
    rows.append(
      [
        surface(s, z, y + h * f, x * f * (0.5 if key.startswith('Fore') else 0.86))
        for h, x in [
          (-0.018, -0.0008),
          (-0.016, 0.003),
          (-0.011, 0.007),
          (0.009, 0.008),
          (0.015, 0.005),
          (0.017, -0.0006),
        ]
      ]
    )
  sheet('Bead' + key, rows, m['coat'], node, flip=s < 0)
  rail(
    'Under bead' + key,
    [surface(s, z, 0.537 + 0.011 * z, 0.001) for z in steps(a + 0.008, b - 0.008, 21)],
    0.0009,
    m['deep'],
    node,
    steps=6,
  )


def pull(s, key, z, y, m, node, front=False):
  x = flank(z, y)
  frame = [
    [(s * (x + f), y + v, z + u) for u, v in roll(w, h, r, 6)]
    for f, w, h, r in [
      (-0.004, 0.169, 0.078, 0.028),
      (0.006, 0.16, 0.073, 0.027),
      (0.008, 0.148, 0.064, 0.025),
      (0.003, 0.137, 0.055, 0.021),
    ]
  ]
  press('Pull well' + key, frame, m['deep'], node)
  sheet('Bright lip' + key, frame[:3], m['coat'], node, wrap=True, flip=s < 0)
  rows = []
  for k in steps(-1, 1, 18):
    out = 0.007 + 0.010 * (1 - k * k)
    rows.append(
      [(s * (x + out + xx), y + 0.012 + h, z + k * 0.071) for xx, h in roll(0.014, 0.033, 0.005)]
    )
  press('Latch' + key, rows, m['coat'], node)
  if front:
    mount('PullPoint' + key, (s * (x + 0.019), y + 0.012, z), node)
    lathe(
      'Lock' + key,
      [(-0.003, 0.002), (-0.003, 0.009), (0.002, 0.008), (0.002, 0.002)],
      m['steel'],
      node,
      0,
      (s * (x + 0.007), y - 0.017, z - 0.057),
      26,
    )


def seal(s, name, path, m, node):
  rail('Shut' + name, [surface(s, z, y, 0.0007) for z, y in path], 0.0029, m['cord'], node)


def valance(s, key, m, node):
  def rocker(z, q):
    w = 0.80 + 0.014 * sin(q * pi)
    toe = 0.031 * ease((0.19 - q) / 0.19) + 0.013 * ease((q - 0.85) / 0.15)
    rise = 0.018 * sin(q * pi) ** 2
    return [
      (s * (w + x), y + rise - toe, z)
      for x, y in [
        (-0.084, 0.224),
        (-0.023, 0.264),
        (-0.012, 0.262),
        (0.009, 0.243),
        (0.019, 0.22),
        (0.027, 0.201),
        (0.021, 0.191),
        (-0.057, 0.186),
        (-0.084, 0.203),
      ]
    ]

  press('Skirt' + key, [rocker(-0.883 + q * 1.781, q) for q in steps(0, 1, 53)], m['coat'], node)
  block('Shut rail' + key, (s * 0.728, 0.255, 0.02), (0.091, 0.102, 1.714), m['deep'], node, 0.012)
  for z in [CUT, POST]:
    block(
      'Jamb' + ('A' if z < 0 else 'B') + key,
      (s * 0.733, 0.578, z),
      (0.068, 0.611, 0.054),
      m['sill'],
      node,
      0.018,
    )


def quarters(chassis, cabin, eyes, m):
  doors = {}
  for s, key in SIDES:
    fixed = mount('Quarter' + key, parent=chassis)
    pin = (s * 0.78, 0.768, CUT + 0.013)
    hinge = mount('DoorHinge' + key, tuple(x - q for x, q in zip(pin, eyes)), cabin)
    door = mount('DoorPress' + key, tuple(-x for x in pin), hinge)
    doors[key] = door
    panel(s, 'Guard' + key, NOSE, CUT - 0.002, m, fixed)
    panel(s, 'Leaf' + key, CUT + 0.002, POST - 0.002, m, door)
    panel(s, 'Haunch' + key, POST + 0.002, END, m, fixed)
    arches(s, key, m, fixed)
    valance(s, key, m, fixed)
    for z, sym in ((CUT, 'A'), (POST, 'B')):
      seal(s, sym + key, [(z, y) for y in steps(0.247, brow(z), 42)], m, fixed)
      panel_side = 1 if z == CUT else -1
      cut = z + panel_side * 0.002
      sheet(
        'Fold' + sym + key,
        [
          [
            surface(s, cut, y),
            surface(s, cut, y, -0.007),
            surface(s, cut + 0.005 * panel_side, y, -0.062),
          ]
          for y in steps(0.247, brow(cut), 19)
        ],
        m['deep'],
        door,
        flip=(panel_side * s > 0),
      )
    seal(
      s,
      'Rear' + key,
      [(0.838 + 0.436 * ease((y - 0.48) / 0.357), y) for y in steps(0.238, 0.939, 40)],
      m,
      fixed,
    )
    pull(s, key, POST - 0.14, 0.802, m, door, True)
    pull(s, 'Rear' + key, 1.145, 0.817, m, fixed)
    band(s, 'Fore' + key, -0.951, CUT - 0.003, m, fixed)
    band(s, 'Door' + key, CUT + 0.003, POST - 0.003, m, door)
    band(s, 'Back' + key, POST + 0.003, 0.876, m, fixed)
    block(
      'Repeater' + key, (s * 0.834, 0.748, -0.812), (0.018, 0.042, 0.08), m['pin'], fixed, 0.008
    )
    lathe(
      'Stud' + key,
      [(-0.005, 0.006), (-0.003, 0.023), (0.003, 0.023), (0.004, 0.006)],
      m['dark'],
      fixed,
      0,
      (s * 0.826, 0.499, -0.805),
      36,
    )
    if s > 0:
      path = roll(0.167, 0.15, 0.026, 7)
      seal(s, 'Fuel', [(1.69 + z, 0.785 + y) for z, y in path + path[:1]], m, fixed)
    else:
      block('Whip foot', (-0.793, 0.867, 1.731), (0.023, 0.061, 0.042), m['crush'], fixed, 0.006)
  return doors
