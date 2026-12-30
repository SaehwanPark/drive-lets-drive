"""Nordschleife. The Ahr valley, gravel paths at the fence and an Eifel pasture."""

from math import cos, sin
from random import Random

from ahr_parking import entrance, estate
from forms import Part
from t13 import dark, pale, silver, soot, zinc

chestnut = 0x725842
wire = 0x808F8A
skin = 0xDC956B
cream = 0xE8E1C7


def spectator(seated):
  # Local -X faces the bend. Cuffs at the top tube of the railing, or
  # folded above a camera in the lap of a low canvas folding chair.
  p = Part('FieldSeat' if seated else 'AtRail')
  top = 0xB8BFC6 if seated else 0xD8D4C7
  jeans = 0x384C58 if seated else 0x49444B
  belt = (0.015, 0.493, 0) if seated else (0, 0.893, 0)
  neck = (0.035, 1.085, 0) if seated else (-0.277, 1.382, 0)
  for side in (-1, 1):
    s = side * 0.116
    foot = (-0.456, 0.093, s * 1.6) if seated else (s * 0.9, 0.093, s * 1.38)
    knee = (-0.432, 0.507, s * 1.57) if seated else (-0.065 + s * 0.69, 0.493, s * 1.27)
    p.rod((belt[0], belt[1], s), knee, 0.115, 0.079, jeans, 7, 1, True)
    p.rod(knee, foot, 0.08, 0.053, jeans, 6)
    x, y, z = foot
    p.cuboid((x - 0.057, 0.069, z), (0.252, 0.11, 0.127), soot)
    p.cuboid((x - 0.063, 0.022, z), (0.258, 0.035, 0.135), silver)
  p.rod(belt, neck, 0.189, 0.218, top, 10, 1, True)
  x, y, z = neck
  p.rod((x, y - 0.102, z), (x - 0.006, y + 0.091, 0), 0.218, 0.095, top, 9, 1, True)
  p.rod((x - 0.02, y + 0.063, 0), (x - 0.047, y + 0.157, 0), 0.074, 0.074, skin)
  p.rod((x - 0.076, y + 0.126, 0), (x - 0.047, y + 0.27, 0), 0.085, 0.122, skin, 9, 1, True)
  p.rod((x - 0.047, y + 0.243, 0), (x - 0.02, y + 0.357, 0), 0.127, 0.075, 0x493025, 8, 1, True)
  if not seated:
    p.cuboid((x - 0.161, y + 0.262, 0), (0.185, 0.021, 0.19), 0x253743)
    p.rod((x - 0.033, y + 0.258, 0), (x - 0.037, y + 0.377, 0), 0.151, 0.075, 0x324F64, 8, 1, True)
    p.rod((0.097, 1.014, 0), (-0.039, 1.323, 0), 0.225, 0.187, 0x6F4031, 7, 1, True)
  for s in (-1, 1):
    elbow = (0.011, 0.715, s * 0.253) if seated else (-0.359, 1.158, s * 0.261)
    hand = (-0.246, 0.758, s * 0.116) if seated else (-0.556, 1.115, s * 0.183)
    p.rod((x, y - 0.04, s * 0.173), elbow, 0.103, 0.065, top, 7, 1, True)
    p.rod(elbow, hand, 0.066, 0.047, top, 7, 1, True)
    p.rod(hand, (hand[0] - 0.072, hand[1] - 0.015, hand[2]), 0.046, 0.052, skin, 7, 1, True)
    if seated:
      a = 0.323 * s
      p.rod((0.344, 0.01, a), (-0.277, 0.654, a), 0.022, 0.018, silver, 6)
      p.rod((-0.271, 0.01, a), (0.314, 0.732, a), 0.022, 0.02, silver, 6)
      p.rod((0.217, 0.302, a), (0.384, 1.022, a), 0.022, 0.023, wire, 5)
  if seated:
    p.cuboid((0.017, 0.394, 0), (0.55, 0.053, 0.648), 0x36594D)
    p.plate(
      (0.248, 0.398, -0.33),
      (0.248, 0.398, 0.33),
      (0.382, 1.01, 0.33),
      (0.382, 1.01, -0.33),
      0x436557,
    )
    p.cuboid((-0.307, 0.734, 0), (0.168, 0.122, 0.24), dark)
    p.rod((-0.325, 0.734, 0), (-0.529, 0.731, 0), 0.056, 0.071, soot, 8, 1, True)
  return p


def camp():
  p, light = Part('Flysheet'), Part('CampLantern')
  # Sag the ridge between the poles and give the free edge its own seam.
  for s in (-1, 1):
    z = 1.834 * s
    for i in range(6):
      u = (i / 6) * z
      v = ((i + 1) / 6) * z

      def at(x, t):
        return (x, 2.126 + 0.085 * x + 0.035 * t * t - 0.126 * sin((x + 1.608) * 0.985), t)

      for a, b in [(-1.61, 0), (0, 1.61)]:
        p.plate(
          at(a, u), at(b, u), at(b, v), at(a, v), 0x966B45 if i < 5 else cream, [0.81, 1, 1, 0.88]
        )
      p.rod(at(-1.61, u), at(-1.61, v), 0.031, 0.031, cream, 5)
      if i % 2:
        A = at(-1.54, v)
        light.rod((A[0], A[1] - 0.11, A[2]), A, 0.046, 0.035, 0xFFCB74, 6, 1, True)
    for x in (-1.604, 1.604):
      b = at(x, z)
      p.rod((x, -0.16, z), b, 0.031, 0.029, zinc, 6)
      p.rod(b, (x * 1.28, -0.091, z * 1.18), 0.011, 0.012, cream, 4)
    for x in (-0.411, 0.411):
      p.rod((x, -0.12, 0.38 + s * 0.78), (x, 0.782, 0.38 - s * 0.72), 0.023, 0.026, zinc, 5)
  p.cuboid((0, 0.794, 0.38), (0.935, 0.085, 1.85), chestnut)
  p.cuboid((0.37, 0.276, -1.11), (0.432, 0.574, 0.674), 0x467485)
  p.cuboid((0.37, 0.576, -1.11), (0.47, 0.065, 0.701), pale)
  p.rod((-0.25, 0.826, 0.997), (-0.25, 1.114, 0.997), 0.068, 0.065, wire, 7, 1, True)
  return p, light


def wayside(shrub):
  # Multi-stemmed scrub at an exposed woodland margin, and a clipped hedge
  # against a stone retaining wall in the residential gardens at Breidscheid.
  stem, leaf = (Part('Coppice'), Part('AhrBloom')) if shrub else (Part('Fence'), Part('AhrHedge'))
  rng = Random(227 if shrub else 4637)
  if not shrub:
    for i in range(3):
      for j in range(5):
        v = -0.16 if i % 2 and j < 4 else 0
        t = (j - 2) * 0.473 + v
        stem.cuboid(
          (0, i * 0.177 - 0.004, t),
          (0.436, 0.178, 0.465),
          [0x776A5A, 0x807C69, 0x8A8579][(i + j * 2) % 3],
        )
    stem.cuboid((0, 0.512, 0), (0.511, 0.117, 2.428), 0x9F9D91)
    for a in (-1.095, 0, 1.095):
      stem.cuboid((-0.138, 0.96, a), (0.088, 0.905, 0.095), chestnut)
    for h in (0.666, 1.244):
      stem.cuboid((-0.167, h, 0), (0.077, 0.113, 2.379), chestnut)
  for j in range(9):
    theta = j * 2.4

    def point(k, y, t=theta):
      return (cos(t) * k, y, sin(t) * k)

    if shrub:
      r = rng.uniform(0.71, 2.07)
      a, b, c = (
        point(0.23, -0.28),
        point(r * 0.396, 0.884),
        point(r, 3.576 - 0.97 * r + rng.uniform(-0.27, 0.43)),
      )
    else:
      x = 0.25 + rng.uniform(-0.07, 0.26)
      a, b, c = (
        (x, -0.13, 0.245 * (j - 4)),
        (x, 0.686, 0.245 * (j - 4)),
        (x, 1.434 + rng.uniform(-0.07, 0.168), 0.249 * (j - 4)),
      )
    stem.rod(a, b, 0.071, 0.054, chestnut, 5)
    stem.rod(b, c, 0.056, 0.024, chestnut, 5)
    for n in range(10 if shrub else 6):
      t = theta + n * 2.39
      r = rng.uniform(0.56, 1.216) if shrub else rng.uniform(0.271, 0.44)
      ratio = rng.uniform(0.024, 1)
      root = tuple(m * ratio + u * (1 - ratio) for m, u in zip(c, b))
      end = tuple(m + u for m, u in zip(root, point(r, r * rng.uniform(-0.39, 1.26), t)))
      leaf.spray(
        root,
        end,
        r * rng.uniform(1.07, 1.63),
        rng.choice([0x97AD5C, 0x7E984F, 0xA9B96C, 0x688347]),
        rng.uniform(-1.74, 1.74),
        0.94 + 0.413 * ratio,
      )
  return stem, leaf


def verge():
  p = Part('Reed')
  rng = Random(22185)
  for i in range(38):
    theta = i * 2.42
    x, z = cos(theta) * 0.44 * rng.random(), sin(theta) * 0.71 * rng.random()
    h = rng.uniform(0.176, 0.577) * (0.76 + 0.31 * cos(5 * z))
    lean = x * 0.712 + rng.uniform(-0.138, 0.024)
    width = rng.uniform(0.016, 0.041)
    p.plate(
      (x, -0.024, z),
      (x + width, -0.021, z + 0.01),
      (x + lean + 0.01, h, z + z * 0.51),
      (x + lean, h, z + z * 0.51),
      rng.choice([0x959849, 0xA3A256, 0x859047, 0xBCAD58]),
      [0.45, 0.367, 1.1, 1.15],
    )
    if i % 4 == 1:
      p.rod(
        (x + lean, h, z + z * 0.51),
        (x + lean * 1.26, h + 0.101, z + z * 0.541),
        0.015,
        0.011,
        0xC3B477,
        4,
      )
  return (p,)


def rail():
  p = Part('Handrail')
  # Repeat along a sloping visitor path. Observed round sections with
  # a separate lower rail. The far upright belongs to the next module.
  for z in (-1.555, 0):
    p.rod((0, -0.51, z), (0, 1.123, z), 0.049, 0.046, wire, 6, 1, True)
    for h in (0.521, 1.12):
      p.cuboid((-0.053, h, z), (0.113, 0.135, 0.176), dark)
      p.rod((-0.092, h, z), (-0.092, h, z + 1.557), 0.049, 0.047, 0xADABA2, 7)
  return (p,)


def components():
  yield (spectator(True),), (0, 0, 0)
  yield (spectator(False),), (0, 0, 1.45)
  yield camp(), (4, 0, -1)
  yield wayside(False), (0, 0, -5)
  yield wayside(True), (4, 0, -8)
  yield verge(), (-2, 0, -2)
  yield rail(), (-4, 0, -2)
  yield estate(), (-4, 0, -9)
  yield entrance(), (17, 0, 1)


def exhibit(place):
  place('Entry EntryGlass EntryLamp', 8.24, 0.504, -0.94, (0.47, 0.47, 0.47))
  place('Tourer TourGlass', -0.86, 0.01, -2.78)
  place('Flysheet CampLantern', 2.49, 0, 2.04)
  place('AtRail', -3.98, 0, 1.14)
  place('FieldSeat', -2.36, 0, 2.04)
  place('Handrail', -4.641, 0, 1.157)
  place('Coppice AhrBloom', 1.65, 0, -6.037)
  place('Fence AhrHedge', -3.642, 0, 4.418)
  for i in range(3):
    place('Reed', -5.024, 0, -0.1 + i * 1.2)
  return (-18, 15, 9.8), (0.63, 0.16, 1.49)
