"""The arch lips feed a long shoulder, broken by the rear brake scoops."""

from math import cos, pi, sin

from kit import rail, sheet
from profiles import blend, mix, samples, smooth, stations

FORE = -2.025
TAIL = 2.063
LEFT = -0.891
RIGHT = 0.948
LOW = 0.19
HIGH = 0.90

# Each station gives the outside of the pressing, lower return and height
# where it meets the deck. The C pillar is well inboard of the rear crest.
station = stations(
  [
    (FORE, 0.884, 0.272, 0.782),
    (-1.896, 0.912, 0.247, 0.825),
    (-1.615, 0.939, 0.218, 0.852),
    (-1.42, 0.944, 0.213, 0.866),
    (-1.13, 0.939, 0.202, 0.875),
    (-0.803, 0.925, 0.197, 0.888),
    (-0.537, 0.917, 0.199, 0.887),
    (0.319, 0.906, 0.203, 0.890),
    (0.688, 0.912, 0.201, 0.903),
    (1.027, 0.936, 0.203, 0.928),
    (1.38, 0.95, 0.206, 0.943),
    (1.632, 0.946, 0.211, 0.942),
    (1.865, 0.918, 0.227, 0.922),
    (TAIL, 0.874, 0.24, 0.884),
  ]
)
depth = stations(
  [
    (LOW, 0.115),
    (0.201, 0.071),
    (0.218, 0.043),
    (0.235, 0.035),
    (0.271, 0.03),
    (0.291, 0.029),
    (0.31, 0.031),
    (0.4, 0.025),
    (0.545, 0.009),
    (0.639, 0.003),
    (0.713, 0.001),
    (0.758, 0),
    (0.784, 0.002),
    (0.812, 0.007),
    (0.846, 0.02),
    (0.87, 0.037),
    (0.89, 0.058),
    (HIGH, 0.083),
  ]
)
scallop = stations(
  [
    (0.25, 0),
    (0.294, 0),
    (0.317, 0.022),
    (0.341, 0.032),
    (0.392, 0.043),
    (0.443, 0.04),
    (0.481, 0.024),
    (0.515, 0.01),
    (0.55, 0),
  ]
)
outline = stations(
  [
    (0.19, -0.544, 0.526),
    (0.267, -0.556, 0.531),
    (0.321, -0.562, 0.61),
    (0.423, -0.608, 0.69),
    (0.559, -0.676, 0.761),
    (0.699, -0.686, 0.775),
    (0.787, -0.657, 0.752),
    (0.9, -0.574, 0.689),
  ]
)
aperture = stations(
  [
    (0.31, 0),
    (0.322, 0.055),
    (0.351, 0.086),
    (0.407, 0.107),
    (0.443, 0.088),
    (0.467, 0.038),
    (0.478, 0),
  ]
)
levels = sorted(
  {
    0.19,
    0.197,
    0.204,
    0.212,
    0.222,
    0.235,
    0.25,
    0.26,
    0.264,
    0.267,
    0.271,
    0.275,
    0.283,
    0.288,
    0.291,
    0.294,
    0.304,
    0.31,
    0.316,
    0.322,
    0.331,
    0.341,
    0.351,
    0.367,
    0.38,
    0.392,
    0.407,
    0.422,
    0.438,
    0.443,
    0.456,
    0.467,
    0.472,
    0.478,
    0.481,
    0.496,
    0.515,
    0.532,
    0.55,
    0.573,
    0.592,
    0.608,
    0.627,
    0.639,
    0.65,
    0.676,
    0.695,
    0.713,
    0.737,
    0.749,
    0.758,
    0.767,
    0.784,
    0.798,
    0.812,
    0.832,
    0.846,
    0.859,
    0.87,
    0.882,
    0.89,
    0.896,
    0.90,
  }
)


def point(s, z, v, back=False):
  w, base, h = station(z)
  fade = smooth((z + 0.638) / 1.24)
  undo = smooth((z - 0.7) / 0.267)
  if back:
    end = outline(v)[1] + aperture(v)[0]
    fade *= 1 - 0.97 * smooth(aperture(v)[0] / 0.087) * (1 - smooth((z - end) / 0.13))
  x = w - depth(v)[0] - scallop(v)[0] * fade * (1 - undo)
  return (s * x, mix(base, h, (v - LOW) / (HIGH - LOW)), z)


def wheelarch(key, s, front, frame, m):
  axle, r = (-1.42, 0.419) if front else (1.38, 0.4)
  start, end = (FORE, LEFT) if front else (RIGHT, TAIL)
  label = key + ('Front' if front else 'Rear')
  edge = [(z, None) for z in samples(start, axle - r - 0.014, 9)[:-1]]
  edge += [
    (axle - r - 0.014, LOW),
    (axle - r - 0.007, 0.219),
    (axle - r - 0.004, 0.254),
    (axle - r - 0.002, 0.293),
  ]
  for a in samples(-pi / 2, pi / 2, 60):
    z = axle + r * sin(a)
    y = 0.338 + r * cos(a)
    _w, base, h = station(z)
    edge.append((z, LOW + (y - base) * (HIGH - LOW) / (h - base)))
  edge += [
    (axle + r + 0.002, 0.293),
    (axle + r + 0.004, 0.254),
    (axle + r + 0.007, 0.219),
    (axle + r + 0.014, LOW),
  ]
  edge += [(z, None) for z in samples(axle + r + 0.014, end, 11)[1:]]
  lines = []
  for v in levels:
    t = (v - LOW) / (HIGH - LOW)
    row = []
    for i, (z, y) in enumerate(edge):
      # Open the fan as it grows above the near-vertical lip.
      k = smooth((z - start) / 0.054) * smooth((end - z) / 0.096)
      at = mix(z, mix(start, end, i / (len(edge) - 1)), 0.175 * t * k)
      lo = LOW if y is None else y
      row.append(point(s, at, mix(lo, HIGH, t), not front))
    lines.append(row)
  sheet('Quarter' + label, lines, m['coat'], frame, flip=s > 0)
  edge = lines[0]
  sill = [(x - s * 0.022, y + 0.001, z) for x, y, z in edge]
  sheet(
    'PressedReturn' + label,
    [edge, [(x - 0.005 * s, y - 0.001, z) for x, y, z in edge], sill],
    m['coat'],
    frame,
    flip=s < 0,
  )
  liner = s * (0.514 if front else 0.654)
  rear = [(liner, y + 0.001, z) for x, y, z in sill]
  sheet('ArchLiner' + label, [sill, rear], m['liner'], frame, flip=s < 0)
  bottom = [(x, station(z)[1] - 0.011, z) for x, y, z in rear]
  sheet('ArchWall' + label, [bottom, rear], m['seal'], frame, flip=s > 0)
  rail(
    'RolledHem' + label,
    [(x - s * 0.0034, y + 0.002, z) for x, y, z in edge[9:-11]],
    0.0034,
    m['coat'],
    frame,
  )


def swage(key, s, frame, door, m):
  a, b, c, inner, front, back, rock = [], [], [], [], [], [], []
  for v in levels:
    start, end = outline(v)
    gap = aperture(v)[0]
    g = 0.0019
    a.append([point(s, z, v) for z in samples(LEFT, start - g, 16)])
    c.append([point(s, z, v, True) for z in samples(end + gap + g, RIGHT, 14)])
    top = [point(s, z, v) for z in samples(start + g, end - g, 36)]
    if v >= 0.271:
      b.append(top)
    if v <= 0.267:
      rock.append(top)
    u = top[-1]
    r = c[-1][0]
    well = smooth(gap / 0.052)
    # Two parts meet at the mouth. Door skin dives towards the
    # throat; the rear quarter folds inward around the wheel.
    throat = (s * (0.798 - 0.036 * well), u[1], end + 0.012)
    back.append([u, (u[0] - 0.009 * s, u[1], end + 0.0001), blend(u, throat, 0.29)])
    front.append([r, (r[0] - 0.009 * s, r[1], r[2]), blend(r, throat, 0.19)])
    inner.append([back[-1][-1], throat, front[-1][-1]])
  for part, surface, base in [
    ('Blade', a, frame),
    ('OuterDoor', b, door),
    ('Rocker', rock, frame),
    ('Flow', c, frame),
    ('ScoopLip', front, frame),
    ('RearRockerReturn', back[: len(rock)], frame),
    ('DoorReturn', back[len(rock) :], door),
  ]:
    sheet(part + key, surface, m['coat'], base, flip=(s > 0) ^ (part == 'ScoopLip'))
  sheet('SideDuct' + key, inner, m['gasket'], frame, flip=s > 0)
  sheet(
    'DoorGap' + key,
    [[row[-1], line[0]] for row, line in zip(a[-len(b) :], b, strict=True)],
    m['seal'],
    frame,
    flip=s > 0,
  )
  sheet('LowerGap' + key, [rock[-1], b[0]], m['seal'], frame, flip=s > 0)
  strip = [row[-1] for row, v in zip(b, levels[-len(b) :], strict=True) if v >= 0.478]
  rail('DoorShut' + key, strip, 0.00247, m['gasket'], door)
  rail('RearSill' + key, [row[-1] for row in b[:7]], 0.00235, m['seal'], door)
  sill = a[0] + rock[0] + c[0]
  sheet(
    'FloorLip' + key,
    [sill, [(s * 0.593, y + 0.014, z) for x, y, z in sill]],
    m['seal'],
    frame,
    flip=s < 0,
  )


def build(frame, doors, m):
  for key, s in [('L', -1), ('R', 1)]:
    wheelarch(key, s, True, frame, m)
    wheelarch(key, s, False, frame, m)
    swage(key, s, frame, doors[key], m)
