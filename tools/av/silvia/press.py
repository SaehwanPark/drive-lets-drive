"""S15 outer pressings. Use a common crease datum on both sides of each shut."""

from math import cos, pi, sin

from kit import mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

# Wheel centres −1.380 and +1.320. The shallow shoulder runs up to the
# rear lamp. Top of each blank, half width, lower and upper crease heights.
nose = -1.927
tail = 2.029
line = stations(
  [
    (nose, 0.621, 0.884, 0.364, 0.474),
    (-1.797, 0.686, 0.906, 0.37, 0.503),
    (-1.581, 0.749, 0.923, 0.374, 0.536),
    (-1.38, 0.791, 0.929, 0.38, 0.561),
    (-1.12, 0.819, 0.914, 0.382, 0.591),
    (-0.77, 0.853, 0.899, 0.389, 0.623),
    (-0.12, 0.885, 0.892, 0.401, 0.661),
    (0.54, 0.919, 0.899, 0.409, 0.693),
    (1.07, 0.938, 0.923, 0.416, 0.718),
    (1.32, 0.936, 0.93, 0.423, 0.729),
    (1.626, 0.919, 0.921, 0.43, 0.74),
    (1.88, 0.904, 0.909, 0.438, 0.752),
    (tail, 0.892, 0.901, 0.445, 0.758),
  ]
)

# Make the fold itself narrow. A broad ridge centred several cm above
# the upper crease keeps the light moving even when the door is flat on.
drop = stations(
  [
    (0, -0.061),
    (0.13, -0.037),
    (0.28, -0.021),
    (0.309, -0.018),
    (0.321, -0.009),
    (0.332, -0.006),
    (0.36, -0.006),
    (0.55, -0.001),
    (0.65, 0),
    (0.676, -0.001),
    (0.689, -0.0025),
    (0.7, -0.002),
    (0.771, -0.004),
    (0.84, -0.009),
    (0.925, -0.024),
    (0.976, -0.047),
    (1, -0.079),
  ]
)


def height(z, u):
  h, _, k, c = line(z)
  if u < 0.32:
    return mix(0.196, k, u / 0.32)
  if u < 0.69:
    return mix(k, c, (u - 0.32) / 0.37)
  return mix(c, h, (u - 0.69) / 0.31)


def fraction(z, y):
  h, _, k, c = line(z)
  if y < k:
    return 0.32 * (y - 0.196) / (k - 0.196)
  if y < c:
    return 0.32 + 0.37 * (y - k) / (c - k)
  return 0.69 + 0.31 * (y - c) / (h - c)


def width(z, y):
  h, w, _, _ = line(z)
  bow = drop(fraction(z, y))[0]
  # Keep a full outer rim over the cut arch. Roll it inward at the crown.
  for center in [-1.38, 1.32]:
    r = ((z - center) ** 2 + max(0, y - 0.338) ** 2) ** 0.5
    bow *= 1 - 0.845 * (1 - smooth((r - 0.385) / 0.136)) * smooth((h - y - 0.01) / 0.068)
  return w + bow


def surface(s, z, y, d=0):
  return (s * min(0.930 if d >= 0 else 0.928, width(z, y) + d), y, z)


def seam(s, back, u):
  z = (
    0.547 + 0.061 * sin(2.06 * u) - 0.109 * (1 - smooth(u / 0.192))
    if back
    else -0.773
    - 0.034 * sin(2.86 * u)
    + 0.032 * (1 - smooth(u / 0.213))
    + 0.023 * smooth((u - 0.762) / 0.238)
  )
  return surface(s, z, height(z, u))


bands = sorted(
  {
    0,
    0.05,
    0.11,
    0.19,
    0.24,
    0.29,
    0.306,
    0.318,
    0.326,
    0.339,
    0.35,
    0.39,
    0.48,
    0.56,
    0.61,
    0.643,
    0.667,
    0.681,
    0.691,
    0.704,
    0.731,
    0.77,
    0.81,
    0.85,
    0.887,
    0.914,
    0.937,
    0.958,
    0.976,
    0.988,
    0.996,
    1,
  }
)


def cut(s, back, leaf, body, m):
  path = [seam(s, back, u) for u in samples(0.094, 1, 72)]
  rail(('LatchShut' if back else 'HingeShut') + leaf.name, path, 0.00245, m['gasket'], body)
  sheet(
    ('StrikerReturn' if back else 'HingeReturn') + leaf.name,
    [[p, (p[0] - s * 0.102, p[1], p[2] + (-0.011 if back else 0.006))] for p in path],
    m['coat'],
    leaf,
    flip=(s > 0) == back,
  )
  fixed = [(x, y, z + (0.005 if back else -0.005)) for x, y, z in path]
  sheet(
    ('StrikeSeal' if back else 'PinSeal') + leaf.name,
    [[p, (p[0] - s * 0.116, p[1], p[2] + (0.012 if back else -0.017))] for p in fixed],
    m['shield'],
    body,
    flip=(s < 0) == back,
  )


def handle(leaf, s, a, m, body):
  def fit(name, z, y, rz, ry, d, h, mat):
    closed(
      name + a,
      [
        [surface(s, z + i * rz * k + j * 0.007, y + j * ry * k, q) for i, j in oval(36, 0.655)]
        for k, q in [(0.95, d), (1, d + 0.001), (0.987, d + h * 0.8), (0.913, d + h)]
      ],
      m[mat],
      leaf,
    )

  fit('CatchCup', 0.435, 0.775, 0.106, 0.035, 0.0004, 0.0025, 'gasket')
  fit('Lip', 0.435, 0.775, 0.103, 0.033, 0.0017, 0.0035, 'coat')
  fit('FingerWell', 0.413, 0.772, 0.074, 0.026, 0.0033, 0.004, 'shield')
  fit('Paddle', 0.416, 0.785, 0.073, 0.013, 0.007, 0.007, 'coat')
  mount('PullPoint' + a, surface(s, 0.465, 0.778, 0.009), leaf)
  fit('KeyRing', 0.508, 0.77, 0.009, 0.009, 0.004, 0.003, 'dark')
  fit('Keyhole', 0.508, 0.77, 0.006, 0.006, 0.007, 0.001, 'ash')
  rail(
    'KeySlot' + a, [surface(s, 0.508, q, 0.0084) for q in [0.766, 0.774]], 0.0012, m['gasket'], leaf
  )
  if s == 1:
    fuel = [surface(s, 1.435 + p * 0.085, 0.815 + q * 0.063, -0.0003) for p, q in oval(48, 0.31)]
    rail('FuelDoor', fuel + fuel[:1], 0.0015, m['gasket'], body)


def wheelhouse(s, a, z, body, m):
  label = ('F' if z < 0 else 'R') + a
  radius = 0.378 if z < 0 else 0.369
  span = samples(-pi * 0.5, pi * 0.5, 56)

  def cutline(rad, offset):
    shape = [(z - rad, 0.196), (z - rad, 0.257)]
    shape.extend((z + sin(q) * rad, 0.338 + cos(q) * rad) for q in span)
    shape.extend([(z + rad, 0.257), (z + rad, 0.196)])
    return [surface(s, b, y, offset) for b, y in shape]

  opening = cutline(radius, 0)
  edges = cutline(radius + 0.013, 0.002)
  returns = cutline(radius - 0.006, -0.011)
  inside = [(s * 0.492, y + 0.012, zz) for _, y, zz in returns]
  sheet('Rolled' + label, [edges, opening, returns], m['coat'], body, flip=s < 0)
  sheet('WingLiner' + label, [returns, inside], m['shield'], body, flip=s < 0)
  sheet(
    'InnerArch' + label,
    [inside, [(v[0], 0.159, z + 0.91 * (v[2] - z)) for v in inside]],
    m['shield'],
    body,
    flip=s < 0,
  )
  shell = []
  for x, y, b in opening:
    top = line(b)[0]
    shell.append(
      [
        surface(s, b, mix(y, top, u))
        for u in sorted([*samples(0, 0.9, 36), 0.92, 0.94, 0.957, 0.973, 0.985, 0.994, 1])
      ]
    )
  sheet('Overarch' + label, shell, m['coat'], body, flip=s < 0)
  return z - radius, z + radius


def skin(s, a, leaf, body, m):
  fa, fb = wheelhouse(s, a, -1.38, body, m)
  ra, rb = wheelhouse(s, a, 1.32, body, m)
  for name, x1, x2, parent, count in [
    ('Bow', nose, fa, body, 8),
    ('Fender', fb, False, body, 14),
    ('Door', False, True, leaf, 32),
    ('Haunch', True, ra, body, 17),
    ('Quarter', rb, tail, body, 18),
  ]:
    rows = []
    for u in samples(0, 1, count):
      row = []
      for v in bands:
        f = seam(s, x1, v)[2] if isinstance(x1, bool) else x1
        b = seam(s, x2, v)[2] if isinstance(x2, bool) else x2
        z = mix(f, b, u)
        row.append(surface(s, z, height(z, v)))
      rows.append(row)
    sheet(name + a, rows, m['coat'], parent, flip=s < 0)
  cut(s, False, leaf, body, m)
  cut(s, True, leaf, body, m)
  panel = [
    surface(s, z, height(z, 0.094))
    for z in samples(seam(s, False, 0.094)[2], seam(s, True, 0.094)[2], 34)
  ]
  rail('BottomSeam' + a, panel, 0.0025, m['gasket'], leaf)
  closed(
    'SillGuard' + a,
    [
      [
        (s * min(0.927, width(z, 0.212) + x * f), y, z)
        for x, y in [
          (-0.085, 0.231),
          (-0.006, 0.235),
          (0.01, 0.228),
          (0.026, 0.212),
          (0.055, 0.188),
          (0.063, 0.166),
          (0.061, 0.157),
          (0.052, 0.152),
          (-0.091, 0.149),
        ]
      ]
      for z, f in [
        (fb + 0.001, 0.51),
        (fb + 0.018, 0.91),
        (-0.93, 1),
        (-0.606, 1),
        (-0.026, 0.918),
        (0.55, 0.983),
        (0.885, 1),
        (ra - 0.031, 1),
        (ra - 0.002, 0.595),
      ]
    ],
    m['coat'],
    body,
  )
  rail(
    'SkirtScribe' + a,
    [
      (s * min(0.927, width(-0.711, 0.212) + x), y, -0.711)
      for x, y in [(0.01, 0.228), (0.026, 0.212), (0.055, 0.188), (0.063, 0.166), (0.061, 0.157)]
    ],
    0.0015,
    m['dark'],
    body,
  )
  handle(leaf, s, a, m, body)
  for name, rz, ry, d, mat in [
    ('Slot', 0.054, 0.027, 0, 'gasket'),
    ('Lens', 0.047, 0.023, 0.005, 'signal'),
  ]:
    closed(
      'Repeater' + name + a,
      [
        [surface(s, -0.912 + i * rz * k, 0.506 + j * ry * k, h + d) for i, j in oval(28, 0.588)]
        for k, h in [(0.94, -0.002), (1, 0.003), (0.92, 0.008), (0.59, 0.011)]
      ],
      m[mat],
      body,
    )


def build(body, doors, m):
  for a, s in [('L', -1), ('R', 1)]:
    skin(s, a, doors[a], body, m)
