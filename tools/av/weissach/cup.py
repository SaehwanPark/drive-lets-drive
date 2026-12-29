"""Five curved openings, tucked black fasteners and a folded rim, B100–104."""

from math import cos, sin, tau

from kit import lathe, mesh, mount, rail

from .discs import brakes
from .drill import lattice


def rubber(spin, m, side, id):
  # Full sidewall bulge midway between the 17-inch bead and tread.
  shoulder = [
    (0.104, 0.264),
    (0.105, 0.269),
    (0.104, 0.285),
    (0.101, 0.296),
    (0.097, 0.307),
    (0.091, 0.318),
    (0.084, 0.325),
    (0.073, 0.329),
    (0.064, 0.33),
  ]
  section = [(-0.09, 0.224), (-0.094, 0.235), (-0.1, 0.248)] + [(-x, r) for x, r in shoulder]
  for x in (-0.051, -0.017, 0.017, 0.051):
    section.extend(
      [
        (x - 0.0058, 0.33),
        (x - 0.004, 0.329),
        (x - 0.0031, 0.324),
        (x + 0.0031, 0.324),
        (x + 0.004, 0.329),
        (x + 0.0058, 0.33),
      ]
    )
  section.extend(reversed(shoulder))
  section.extend([(0.102, 0.253), (0.099, 0.246), (0.096, 0.24), (0.096, 0.232), (0.093, 0.223)])
  lathe('Tyre_' + id, [(side * x, r) for x, r in section], m['wall'], spin, steps=96)
  for n, (x, r) in enumerate(((0.1, 0.248), (0.104, 0.267), (0.1, 0.299))):
    lathe(
      'Rib' + str(n) + id,
      [
        (side * (x + a), r + b)
        for a, b in ((0, -0.0017), (0.002, -0.001), (0.002, 0.001), (-0.001, 0.0018))
      ],
      m['rubber'],
      spin,
      steps=88,
    )
  # Swept shoulder cuts, inset into the crown.
  points, faces = [], []
  for s in (-1, 1):
    for k in range(58):
      i = len(points)
      a = (k + (0.4 if s > 0 else 0)) * tau / 58
      for n, (x, r) in enumerate(
        (
          (0.057, 0.33),
          (0.067, 0.33),
          (0.074, 0.329),
          (0.084, 0.325),
          (0.091, 0.318),
          (0.097, 0.307),
        )
      ):
        b = a + s * side * (0.016 * n - 0.0018 * n * n)
        for j in (-1, 1):
          c = b + j * (0.0063 + 0.001 * (k % 2))
          points.append((x * s, (r + 0.00032) * cos(c), (r + 0.00032) * sin(c)))
        if n:
          v = i + 2 * n
          f = (v - 2, v, v + 1, v - 1)
          faces.append(f[::-1] if s > 0 else f)
  mesh('ShoulderGrooves' + id, points, faces, m['port'], spin, smooth=True)
  # Short mould witness bars, sidewall hatching and paired inspection dots.
  rim, tiles = [], []
  for k in range(140):
    d = k % 35
    a = k * tau / 140
    if 8 < d < 25:
      continue
    i = len(rim)
    for r, x in ((0.272, 0.1058), (0.285, 0.10469), (0.296, 0.10186)):
      b = a - 0.4 * (r - 0.27)
      for sign in (-1, 1):
        v = b + sign * 0.009
        rim.append((side * x, r * cos(v), r * sin(v)))
    for f in ((0, 2, 3, 1), (2, 4, 5, 3)):
      tiles.append(tuple(i + p for p in (f if side > 0 else f[::-1])))
  mesh('WitnessMarks' + id, rim, tiles, m['rubber'], spin, smooth=True)
  for j in (0, 1):
    a = 2.38 + j * 0.048
    lathe(
      'Mould' + str(j) + id,
      [(side * x, r) for x, r in ((0.103, 0.001), (0.104, 0.003), (0.105, 0.003), (0.105, 0.0001))],
      m['gold' if j else 'rotor'],
      spin,
      center=(0, 0.279 * cos(a), 0.279 * sin(a)),
      steps=10,
    )


def pattern(spin, m, side, id):
  front = id[0] == 'F'
  offset = 0.0 if front else -0.011
  phase = 0.007 if front else 0.157

  def lat(name, profile, material='cast', count=100, cy=0, cz=0):
    return lathe(
      name + id,
      [(side * x, r) for x, r in profile],
      m[material],
      spin,
      center=(0, cy, cz),
      steps=count,
    )

  # Separate the bead seat and its rolled flange from the cast centre.
  lat(
    'Barrel',
    [
      (-0.09, 0.204),
      (-0.09, 0.221),
      (0.089, 0.226),
      (0.094, 0.22),
      (0.082, 0.209),
      (0.052, 0.193),
      (0.009, 0.189),
      (-0.053, 0.199),
    ],
    'oxide',
  )
  lat(
    'Bead',
    [(-0.082, 0.215), (-0.093, 0.217), (-0.095, 0.23), (-0.087, 0.229), (-0.086, 0.224)],
    'lip',
  )
  lat(
    'Roll',
    [
      (0.082, 0.194),
      (0.09, 0.2),
      (0.099, 0.212),
      (0.102, 0.221),
      (0.102, 0.229),
      (0.1, 0.233),
      (0.096, 0.234),
      (0.092, 0.23),
      (0.088, 0.222),
      (0.073, 0.203),
    ],
    'lip',
  )
  lat(
    'Bowl',
    [
      (0.034, 0.191),
      (0.057 + offset, 0.193),
      (0.078 + offset, 0.192),
      (0.08 + offset, 0.194),
      (0.085 + offset, 0.197),
      (0.096, 0.208),
      (0.099, 0.217),
      (0.096, 0.221),
      (0.081, 0.214),
      (0.031, 0.197),
    ],
    'cast',
  )

  def opening(t):
    a = cos(t)
    return 0.146 + 0.039 * a - 0.006 * (1 - a * a), 0.0652 * sin(t) * (1 + 0.195 * a)

  def bulge(r):
    return 0.079 + offset + 0.012 * sin((r - 0.096) * 29.3)

  casting = lattice(
    'Cup' + id,
    spin,
    m['cast'],
    side,
    5,
    0.096,
    0.193,
    phase,
    opening,
    bulge,
    0.049 + offset,
    16,
    0.011,
    boundary=(0,),
    finish=False,
  )

  def bolt(t):
    return 0.065 + 0.019 * cos(t), 0.019 * sin(t)

  def dish(r):
    return 0.079 + offset - 0.0026 * sin((0.096 - r) * 50)

  lattice(
    'Cup' + id,
    spin,
    m['cast'],
    side,
    5,
    0.037,
    0.096,
    phase + tau / 10,
    bolt,
    dish,
    0.049 + offset,
    16,
    0.0076,
    boundary=(2,),
    join=casting,
  )
  lat(
    'BadgeRim',
    [
      (0.034, 0.002),
      (0.034, 0.038),
      (0.079 + offset, 0.038),
      (0.081 + offset, 0.036),
      (0.08 + offset, 0.031),
      (0.06, 0.031),
      (0.06, 0.002),
    ],
    'cast',
  )
  lat(
    'HubButton',
    [
      (0.067 + offset, 0.0001),
      (0.067 + offset, 0.035),
      (0.081 + offset, 0.035),
      (0.082 + offset, 0.033),
      (0.083 + offset, 0.026),
      (0.084 + offset, 0.0001),
    ],
    'lip',
    60,
  )
  lat(
    'CentreRing',
    [
      (0.083 + offset, 0.027),
      (0.084 + offset, 0.027),
      (0.084 + offset, 0.029),
      (0.082 + offset, 0.029),
    ],
    'oxide',
    60,
  )
  for j in range(5):
    a = phase + tau * (j + 0.5) / 5
    cy, cz = 0.065 * cos(a), 0.065 * sin(a)
    lat(
      'StudBase' + str(j),
      [
        (0.032, 0.002),
        (0.032, 0.022),
        (0.05 + offset, 0.023),
        (0.063 + offset, 0.02),
        (0.062 + offset, 0.0188),
        (0.044 + offset / 2, 0.0178),
        (0.041, 0.0004),
      ],
      'lug',
      24,
      cy,
      cz,
    )
    lat(
      'Nut' + str(j),
      [
        (0.037, 0.0003),
        (0.037, 0.013),
        (0.051 + offset / 2, 0.013),
        (0.054 + offset / 2, 0.011),
        (0.055 + offset / 2, 0.0003),
      ],
      'lug',
      6,
      cy,
      cz,
    )
  # Fine diagonal strokes are the game's own identification on the centre cap.
  for j in range(3):
    y = (j - 1) * 0.009
    rail(
      'Dash' + str(j) + id,
      [(side * (0.0842 + offset), y - 0.003, -0.012), (side * (0.0842 + offset), y + 0.003, 0.012)],
      0.0016,
      m['oxide'],
      spin,
      steps=8,
    )
  a = phase + tau * 2 / 5
  lat(
    'Stem',
    [(0.078, 0.0001), (0.078, 0.008), (0.087, 0.008), (0.102, 0.0046), (0.102, 0.0001)],
    'lug',
    12,
    0.203 * cos(a),
    0.203 * sin(a),
  )


def corners(spec, root, m):
  for wheel in spec['wheels']:
    id = wheel['label']
    side = -1 if id.endswith('L') else 1
    pivot = mount('Steer_' + id, wheel['center'], root)
    spin = mount('Spin_' + id, parent=pivot)
    rubber(spin, m, side, id)
    pattern(spin, m, side, id)
    brakes(spin, pivot, m, side, id)
