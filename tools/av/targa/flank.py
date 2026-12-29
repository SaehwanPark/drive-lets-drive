"""From the front intake return to the rear corner. The long door has no upper frame."""

from math import cos, pi, sin

from kit import mount, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

FRONT = -1.826
BACK = 1.819
sweep = stations(
  [
    # z / outermost x / sill / top y / shoulder inset / wall fullness
    (FRONT, 0.862, 0.169, 0.674, 0.034, 0.3),
    (-1.70, 0.881, 0.168, 0.763, 0.049, 0.2),
    (-1.535, 0.892, 0.16, 0.823, 0.07, 0.16),
    (-1.31, 0.905, 0.159, 0.868, 0.099, 0.12),
    (-1.112, 0.9, 0.159, 0.885, 0.108, 0.21),
    (-0.905, 0.876, 0.158, 0.882, 0.094, 0.56),
    (-0.69, 0.85, 0.156, 0.864, 0.078, 0.85),
    (-0.226, 0.837, 0.155, 0.844, 0.068, 1),
    (0.11, 0.834, 0.156, 0.846, 0.066, 1),
    (0.385, 0.839, 0.157, 0.855, 0.07, 0.91),
    (0.63, 0.863, 0.158, 0.876, 0.086, 0.62),
    (0.837, 0.892, 0.159, 0.899, 0.122, 0.29),
    (1.048, 0.91, 0.16, 0.908, 0.153, 0.1),
    (1.33, 0.91, 0.161, 0.899, 0.187, 0.09),
    (1.526, 0.901, 0.162, 0.872, 0.179, 0.09),
    (1.665, 0.88, 0.166, 0.839, 0.163, 0.18),
    (BACK, 0.847, 0.181, 0.777, 0.151, 0.28),
  ]
)
section = stations(
  [
    # t / mass below the belt / moving reflection at door / crown
    (0, 0.063, 0.005, 0),
    (0.023, 0.039, 0.004, 0),
    (0.051, 0.022, 0.003, 0),
    (0.083, 0.011, 0.004, 0),
    (0.10, 0.009, 0.007, 0),
    (0.136, 0.009, 0.011, 0),
    (0.172, 0.01, 0.017, 0),
    (0.21, 0.01, 0.022, 0),
    (0.246, 0.009, 0.019, 0),
    (0.31, 0.008, 0.013, 0),
    (0.405, 0.004, 0.005, 0),
    (0.51, 0.001, 0.001, 0),
    (0.61, 0, 0, 0),
    (0.698, 0, 0, 0),
    (0.78, 0.003, 0.002, 0),
    (0.846, 0.008, 0.004, 0.005),
    (0.914, 0.011, 0.005, 0.059),
    (0.953, 0.01, 0.006, 0.177),
    (0.979, 0.005, 0.004, 0.375),
    (0.991, 0.001, 0.001, 0.584),
    (0.998, 0, 0, 0.805),
    (1, 0, 0, 1),
  ]
)
SPLIT = 0.135
HEIGHTS = sorted(
  set(
    samples(0, 1, 31)
    + [
      0.019,
      0.053,
      0.088,
      0.136,
      0.169,
      0.21,
      0.839,
      0.938,
      0.953,
      0.975,
      0.986,
      0.991,
      0.997,
      0.999,
    ]
  )
)
LEVEL = [(t - SPLIT) / (1 - SPLIT) for t in HEIGHTS if t > SPLIT] + [0.0]
LEVEL = sorted(set(LEVEL + [0.002, 0.005, 0.011, 0.021, 0.038, 0.053] + samples(0.61, 0.862, 30)))


def wall(s, z, t):
  W, lo, top, shoulder, door = sweep(z)
  a, b, c = section(t)
  return (s * (W - a - b * door - c * shoulder), mix(lo, top, t), z)


def elevation(s, z, y):
  _, lo, top, *_ = sweep(z)
  return wall(s, z, (y - lo) / (top - lo))


def upper(s, z):
  return wall(s, z, 1)


def pocket(z):
  return wall(1, z, 0)[0]


def arch(waist, m, s, k, front):
  axis = -1.31 if front else 1.26
  home = axis - 0.391
  end = axis + 0.391

  def line(z, y=None):
    _, bottom, top, *_ = sweep(z)
    return z, 0 if y is None else (y - bottom) / (top - bottom)

  edges = [line(home), line(axis - 0.383, 0.259)]
  edges += [line(axis - 0.378 * cos(t), 0.327 + 0.385 * sin(t)) for t in samples(0, pi, 54)]
  edges.extend((line(axis + 0.383, 0.259), line(end)))
  start = FRONT if front else 0.786
  finish = -0.844 if front else BACK
  grid = (
    [line(z) for z in samples(start, home, 8)[:-1]]
    + edges
    + [line(z) for z in samples(end, finish, 8)[1:]]
  )
  loft = [[wall(s, z, mix(v, 1, t)) for t in HEIGHTS] for z, v in grid]
  label = ('Bow' if front else 'Haunch') + k
  sheet(label, loft, m['coat'], waist, flip=s < 0)
  rings = []
  for z, t in edges:
    x, y, z = wall(s, z, t)
    rings.append(
      [
        (x, y, z),
        (x - 0.008 * s, y - 0.002, z),
        (x - 0.017 * s, y - 0.002, z),
        (x - 0.022 * s, y, z),
      ]
    )
  sheet('Edge' + label, rings, m['coat'], waist, flip=s > 0)
  rows = []
  for (z, t), ring in zip(edges, rings, strict=True):
    x, y, _ = ring[-1]
    floor = 0.49 if front else 0.622
    rows.append(
      [
        (x, y, z),
        (x - 0.03 * s, y + 0.003, z),
        (s * floor, y + 0.004, z),
        (s * (floor - 0.011), y, z),
      ]
    )
  sheet('Shade' + label, rows, m['liner'], waist, flip=s > 0)
  sheet(
    'Inner' + label,
    [[row[-1], blend(row[-1], (row[-1][0], 0.294, axis), 0.996)] for row in rows],
    m['gasket'],
    waist,
    flip=s > 0,
  )
  return loft


def start(t):
  return (
    -0.746
    - 0.014 * sin(pi * t)
    + 0.067 * (1 - smooth(t * 5) ** 0.3)
    + 0.057 * smooth((t - 0.89) / 0.11)
  )


def end(t):
  return (
    0.176
    + 0.373 * smooth(t * 1.364) ** 0.278
    + 0.032 * smooth((t - 0.60) / 0.25)
    - 0.011 * smooth((t - 0.91) / 0.09)
  )


def exterior(cabin, origin, coach, m, s, k):
  arch(coach, m, s, k, True)
  arch(coach, m, s, k, False)
  originX, originY, originZ = origin
  pivot = (s * 0.813, 0.534, -0.727)
  hinge = mount(
    'DoorHinge' + k, (pivot[0] - originX, pivot[1] - originY, pivot[2] - originZ), cabin
  )
  door = mount('Coupler' + k, [-w for w in pivot], hinge)
  # Keep the cast lip on the body when the long door swings out.
  fixed = [
    (lambda t: -0.844, lambda t: start(t) - 0.0028),
    (lambda t: end(t) + 0.0028, lambda t: 0.786),
  ]
  for i, (front, back) in enumerate(fixed):
    strip = [
      [wall(s, mix(front(v), back(v), u), mix(SPLIT, 1, v)) for v in LEVEL]
      for u in samples(0, 1, 13)
    ]
    sheet(('CowlEnd' if i == 0 else 'LatchEnd') + k, strip, m['coat'], coach, flip=s < 0)
  sheet(
    'Rocker' + k,
    [[wall(s, z, t) for t in samples(0, SPLIT, 9)] for z in samples(-0.844, 0.786, 64)],
    m['coat'],
    coach,
    flip=s < 0,
  )

  def panel(u, v):
    x, y, z = wall(s, mix(start(v) + 0.0028, end(v) - 0.0028, u), mix(SPLIT + 0.007, 1, v))
    dy, dz = (y - 0.693) / 0.053, (z - 0.395) / 0.118
    inset = smooth(1 - abs(dz) ** 2 - abs(dy - 0.075 * dz) ** 2)
    return x - s * 0.033 * inset, y, z

  ugrid = samples(0, 0.748, 41)[:-1] + samples(0.748, 0.984, 38)[:-1] + samples(0.984, 1, 3)
  face = [[panel(u, v) for v in LEVEL] for u in ugrid]
  sheet('Skin' + k, face, m['coat'], door, flip=s < 0)
  for j, edge in enumerate(
    (face[0], face[-1], [row[0] for row in face], [row[-1] for row in face])
  ):
    key = str(j) + k
    sheet(
      'Return' + key,
      [[(x - h * s, y, z) for h in (0, 0.007, 0.054)] for x, y, z in edge],
      m['coat'],
      door,
      flip=(j in (1, 2)) == (s > 0),
    )

  def jamb(t, delta):
    z = start(t) - 0.0028 if delta < 0 else end(t) + 0.0028
    x, y, _ = wall(s, z, mix(SPLIT, 1, t))
    return [
      (x - s * d, y, z + delta * w)
      for d, w in ((0, 0), (0.012, 0), (0.025, 0.008), (0.075, 0.008), (0.116, 0.021))
    ]

  for direction in [-1, 1]:
    rows = [jamb(t, direction) for t in LEVEL]
    name = ('Jamb' if direction < 0 else 'BPost') + k
    sheet(name, rows, m['coat'], coach, flip=(direction * s) < 0)
    rail('Seal' + name, [r[-2] for r in rows], 0.012, m['seal'], coach)
  floor = [wall(s, z, SPLIT) for z in samples(start(0), end(0), 36)]
  sheet(
    'Threshold' + k,
    [
      [
        (x - d * s, y + h, z)
        for d, h in ((0, 0), (0.011, 0.007), (0.083, 0.007), (0.118, 0.018), (0.145, 0.018))
      ]
      for x, y, z in floor
    ],
    m['coat'],
    coach,
    flip=s < 0,
  )
  rail(
    'ThresholdTrim' + k,
    [(x - s * 0.078, y + 0.012, z) for x, y, z in floor],
    0.009,
    m['seal'],
    coach,
  )
  for tag, a, b in [('Nose', FRONT, -1.701), ('Tunnel', -0.919, 0.869), ('Tail', 1.651, BACK)]:
    sheet(
      'TurnUnder' + tag + k,
      [[wall(s, z, 0), (s * 0.555, 0.161, z)] for z in samples(a, b, 32)],
      m['gasket'],
      coach,
      flip=s > 0,
    )
  rail('Belt' + k, [row[-1] for row in face], 0.008, m['seal'], door)
  # Panel break follows the metal edge, not the stationary car.
  gap = face[0][::-1] + [r[0] for r in face[1:-1]] + face[-1]
  rail('Shut' + k, [(x - 0.0008 * s, y, z) for x, y, z in gap], 0.0022, m['gasket'], door, steps=8)
  pull(door, m, s, k)
  return door


def pull(door, m, s, k):
  # The aperture tapers towards the nose. Front and rear supports blend
  # through a slight crown at the push button on the rear end.
  def well(a, b):
    z = 0.395 + 0.112 * a
    y = 0.693 + 0.049 * b * (1 + 0.119 * a) + 0.004 * a
    x, _, _ = elevation(1, z, y)
    return (s * (x + 0.0008), y, z)

  shape = oval(64, 0.871)
  rail('CupLine' + k, [well(u, v) for u, v in shape + [shape[0]]], 0.0018, m['seal'], door)
  rim = []
  for r, h in [(1, 0), (0.96, 0.0016), (0.87, 0.0014), (0.81, -0.007), (0.76, -0.015)]:
    rim.append([(x + s * h, y, z) for x, y, z in [well(r * u, r * v) for u, v in shape]])
  sheet('Dimple' + k, rim, m['coat'], door, wrap=True, flip=s > 0)
  sections = []
  for z, w, d, lift in [
    (0.296, 0.002, 0.004, -0.002),
    (0.305, 0.008, 0.01, 0),
    (0.33, 0.012, 0.011, 0.012),
    (0.374, 0.012, 0.012, 0.017),
    (0.434, 0.013, 0.013, 0.017),
    (0.469, 0.013, 0.014, 0.01),
    (0.486, 0.012, 0.014, 0.004),
    (0.492, 0.01, 0.01, -0.003),
  ]:
    y = 0.693 + 0.03 * (z - 0.395)
    x, _, _ = elevation(1, z, y)
    sections.append([(s * (x + lift + d * a), y + w * b, z) for a, b in oval(16, 0.63)])
  closed('Opener' + k, sections, m['coat'], door)
  z = 0.439
  x, y, _ = elevation(1, z, 0.694)
  closed(
    'Touch' + k,
    [[(s * (x + h), y + 0.0057 * u, z + 0.0057 * v) for u, v in oval(18)] for h in [0.027, 0.031]],
    m['gloss'],
    door,
  )
  mount('PullPoint' + k, (s * (x + 0.021), 0.693, 0.401), door)
