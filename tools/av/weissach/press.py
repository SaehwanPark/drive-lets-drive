"""Sections from sill to waist of the narrow 964. See B11, B27, S20.

Aft of the headlamp the raised front wings run down into the door.
The rear quarter broadens first, then rolls over beside the engine lid.
All coordinates are in the coach frame, zero height at the road.
"""

from math import cos, pi, sin, sqrt

from kit import mount, rail, sheet
from profiles import mix, samples, smooth, stations
from surface import cubic

# Z, outer half width, height at shoulder radius, crest X,Y, inboard X,Y.
datum = stations(
  [
    (-1.956, 0.851, 0.633, 0.704, 0.824, 0.482, 0.558),
    (-1.861, 0.876, 0.658, 0.708, 0.827, 0.490, 0.609),
    (-1.735, 0.892, 0.686, 0.704, 0.826, 0.501, 0.659),
    (-1.541, 0.900, 0.728, 0.702, 0.829, 0.517, 0.712),
    (-1.304, 0.903, 0.742, 0.699, 0.824, 0.540, 0.761),
    (-1.112, 0.897, 0.728, 0.703, 0.823, 0.568, 0.787),
    (-0.947, 0.872, 0.711, 0.715, 0.829, 0.615, 0.810),
    (-0.789, 0.842, 0.715, 0.738, 0.84, 0.675, 0.829),
    (-0.702, 0.829, 0.722, 0.743, 0.847, 0.704, 0.841),
    (-0.520, 0.817, 0.729, 0.738, 0.853, 0.713, 0.851),
    (-0.12, 0.814, 0.732, 0.736, 0.855, 0.715, 0.853),
    (0.295, 0.822, 0.731, 0.740, 0.856, 0.716, 0.853),
    (0.526, 0.841, 0.728, 0.747, 0.856, 0.718, 0.854),
    (0.684, 0.858, 0.72, 0.748, 0.858, 0.715, 0.854),
    (0.833, 0.880, 0.716, 0.746, 0.861, 0.703, 0.851),
    (0.979, 0.895, 0.726, 0.739, 0.856, 0.688, 0.846),
    (1.242, 0.90885, 0.734, 0.72, 0.841, 0.634, 0.834),
    (1.43, 0.903, 0.722, 0.71, 0.816, 0.577, 0.805),
    (1.615, 0.889, 0.687, 0.704, 0.777, 0.547, 0.748),
    (1.781, 0.862, 0.661, 0.698, 0.731, 0.537, 0.702),
    (1.913, 0.823, 0.65, 0.68, 0.68, 0.529, 0.667),
    (1.998, 0.748, 0.644, 0.638, 0.653, 0.523, 0.649),
  ]
)

front = -1.30
rear = 1.24
radius = 0.379
nose = -1.956
tail = 1.998


def edge(z):
  return datum(z)[-2:]


def width(y, z):
  w = datum(z)[0]
  # The door tucks under more than the two rolled wheel lips.
  frontness = smooth((-z - 0.65) / 0.48)
  rearward = smooth((z - 0.54) / 0.53)
  shoulder = 1 - 0.82 * max(frontness, rearward)
  u = (y - 0.505) / 0.29
  return w - (0.004 + 0.024 * shoulder) * u * u + 0.0023 * u


def low(z):
  line = 0.534 if z < -1.516 else 0.552 if z > 1.463 else 0.284
  r = min(abs(z - front), abs(z - rear))
  if r < radius:
    return max(line, 0.33 + sqrt(radius**2 - r**2))
  return max(line, 0.33 - 6.8 * (r - radius))


def over(s, z, phi):
  _, fork, hx, hy, bx, by = datum(z)
  top = (hx, hy)
  ax = width(fork, z)
  if phi < 0.68:
    tight = min(0.073, (hy - fork) * 0.57)
    slope = (-width(fork - 0.001, z) + ax) * 1000
    x, y = cubic(
      [(ax, fork), (ax + tight * slope, fork + tight), (mix(ax, hx, 0.46), hy), top], phi / 0.68
    )
  else:
    x, y = cubic(
      [top, (mix(hx, bx, 0.32), hy), (mix(hx, bx, 0.86), by), (bx, by)], (phi - 0.68) / 0.32
    )
  return (s * x, y, z)


def joint(z, f):
  h = datum(z)[1]
  if f <= 0.58:
    y = mix(low(z), h, f / 0.58)
    return width(y, z), y, z
  return over(1, z, (f - 0.58) / 0.42)


def bend(y, start, height):
  d = min(1.0, max(0.0, (y - start) / height))
  return 1 - sqrt(d * (2 - d))


def leading(y):
  return (
    -0.708
    - 0.010 * smooth((y - 0.289) / 0.224)
    + 0.013 * smooth((y - 0.57) / 0.198)
    + 0.046 * bend(y, 0.284, 0.066)
    + 0.046 * bend(-y, -0.841, 0.088)
  )


def trailing(y):
  return 0.398 + 0.208 * ((y - 0.284) / 0.573) ** 1.148 - 0.089 * bend(y, 0.284, 0.067)


def lock(u, back):
  func = trailing if back else leading
  z = 0.548 if back else -0.702
  for _ in range(5):
    _, y, _ = joint(z, u)
    z = func(y)
  return z


def sweep(x, z):
  # Round off the rear corners from the inset of the tail light band.
  r = max(0, abs(x) - edge(tail)[0])
  curve = 0.256 * r + 0.538 * r * r + 1.84 * (max(0, r - 0.146) ** 2 - max(0, r - 0.224) ** 2)
  return z - curve * smooth((z - 1.70) / 0.298)


def cross(s, u, z):
  x, y, _ = joint(z, u)
  return (s * x, y, sweep(x, z))


def axis(s):
  return (s * 0.789, 0.526, -0.704)


def carrier(cabin, origin, s, k):
  pivot = axis(s)
  pin = tuple(a - b for a, b in zip(pivot, origin, strict=True))
  hinge = mount('DoorHinge' + k, pin, cabin)
  return mount('Shell' + k, [-a for a in pivot], hinge)


tiers = [0.00053, 0.0021, 0.0047, 0.0083, 0.013] + samples(0, 0.58, 33) + samples(0.58, 1, 23)[1:]
tiers.sort()


def sides(parent, leaf, m, k, s):
  # Preserve the shut line precisely on both panels and on the moving leaf.
  cuts = [(lock(u, False), lock(u, True)) for u in tiers]
  left = [cross(s, u, a) for u, (a, _) in zip(tiers, cuts)]
  right = [cross(s, u, b) for u, (_, b) in zip(tiers, cuts)]

  # Form the finger well in the sheet itself. Resolve its rolling lip locally.
  def press(u, z):
    x, y, _ = cross(s, u, z)
    r = sqrt(((z - 0.407) / 0.064) ** 2 + ((y - 0.696) / 0.054) ** 2)
    return x - s * 0.018 * (1 - smooth((r - 0.12) / 0.88)), y, z

  strips = samples(0, 0.809, 40)[:-1] + samples(0.809, 0.972, 39)[:-1] + samples(0.972, 1, 6)
  web = samples(0.396, 0.58, 24)[1:-1]
  stamps = sorted([*tiers, *web])
  faces = [(u, lock(u, False), lock(u, True)) for u in stamps]
  panel = [[press(u, mix(a, b, t)) for u, a, b in faces] for t in strips]
  sheet('DoorSkin' + k, panel, m['coat'], leaf, flip=s < 0)
  for name, run in [('HingeCut', left), ('LatchCut', right), ('LowerGap', [r[0] for r in panel])]:
    rail(name + k, run, 0.00268, m['seal'], parent, steps=8)
  # Fold the exposed cut edge so looking into the ajar door doesn't
  # reveal a zero-thickness outer shell.
  for name, run, sign in [('A', left, -1), ('B', right, 1)]:
    rows = []
    for x, y, z in run:
      inset = 0.063 - 0.029 * smooth((y - 0.725) / 0.115)
      rows.append(
        [(x, y, z), (x - s * 0.009, y, z + sign * 0.001), (x - s * inset, y, z - sign * 0.008)]
      )
    sheet('DoorReturn' + name + k, rows, m['coat'], leaf, flip=s * sign > 0)
    sheet(
      'DoorFrame' + name + k,
      [[(x, y, z), (x - s * 0.088, y - 0.003, z + sign * 0.016)] for x, y, z in run],
      m['coat'],
      parent,
      flip=s * sign < 0,
    )
  sheet(
    'DoorBase' + k,
    [[r[0], (r[0][0] - s * 0.071, 0.293, r[0][2])] for r in panel],
    m['coat'],
    leaf,
    flip=s > 0,
  )
  # Dense stations at each arch tip preserve the actual circular opening.
  for axle, sign, name in ((front, -1, 'Wing'), (rear, 1, 'Haunch')):
    start = nose if sign < 0 else 0.72
    last = -0.81 if sign < 0 else tail
    zz = set(samples(start, last, 93))
    for t in samples(0, pi, 88):
      zz.add(axle - radius * cos(t))
    for v in (-1, 1):
      for dy in (0.0, 0.046, 0.204, 0.222):
        z = axle + v * (radius + dy / 6.8 if dy < 0.09 else sqrt(radius**2 - dy**2))
        if start <= z <= last:
          zz.add(z)
    stations1 = []
    for z in sorted(zz):
      if not stations1 or abs(z - stations1[-1]) > 0.00011:
        stations1.append(z)
    rows = [[cross(s, u, z) for u in tiers] for z in stations1]
    if sign < 0:
      for t in samples(0, 1, 11)[1:]:
        rows.append([cross(s, u, mix(last, a, t)) for u, (a, _) in zip(tiers, cuts)])
    else:
      rows = [
        [cross(s, u, mix(b, start, t)) for u, (_, b) in zip(tiers, cuts)]
        for t in samples(0, 1, 14)[:-1]
      ] + rows
    sheet(name + k, rows, m['coat'], parent, flip=s < 0)
    wheelhouse(parent, m, k, s, axle)


def wheelhouse(parent, m, k, s, axle):
  label = ('F' if axle < 0 else 'R') + k
  corner = [(0.161, axle - radius - 0.169 / 6.8), (0.24, axle - radius - 0.09 / 6.8)]
  corner += [(0.33 + radius * sin(a), axle - radius * cos(a)) for a in samples(0, pi, 80)]
  corner += [(0.24, axle + radius + 0.09 / 6.8), (0.161, axle + radius + 0.169 / 6.8)]
  seam = [(s * width(y, z), y, z) for y, z in corner]
  rail('TurnedLip' + label, seam, 0.0037, m['coat'], parent, steps=10)
  sheet(
    'Hem' + label,
    [[p, (p[0] - s * 0.018, p[1] + 0.001, p[2])] for p in seam],
    m['coat'],
    parent,
    flip=s > 0,
  )
  liner = [
    [(x - s * 0.01, y + 0.002, z), (x - s * 0.041, y + 0.006, z), (s * 0.49, y + 0.009, z)]
    for x, y, z in seam
  ]
  sheet('WheelArch' + label, liner, m['liner'], parent, flip=s > 0)
  wall = [row[-1] for row in liner]
  sheet('Tub' + label, [[p, (s * 0.49, 0.163, p[2])] for p in wall], m['tub'], parent, flip=s > 0)
