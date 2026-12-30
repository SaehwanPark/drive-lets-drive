"""Original Philadelphia tree wells and rain garden. Metres. X across the walk, Z along."""

from math import cos, pi, sin, sqrt, tau
from random import Random

from forms import Part


def surround(p, x, z, w, d, y, h, color, bevel):
  # Cut a narrow bevel so the lip still takes a glint above a wet kerb.
  def loop(c, level):
    return [
      (x + i * (w * 0.5 - c), level, z + j * (d * 0.5 - c))
      for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))
    ]

  bottom, shoulder, top = loop(0, y), loop(0, y + h - bevel), loop(bevel, y + h)
  for i in range(4):
    p.plate(bottom[i - 1], bottom[i], shoulder[i], shoulder[i - 1], color, 0.61)
    p.plate(shoulder[i - 1], shoulder[i], top[i], top[i - 1], color, 1.29)
  p.face(top, color)


def inlet():
  p = Part('CurbInlet')
  p.cuboid((0, 0, 0), (0.306, 0.009, 0.844), 0x201F1F)
  for side in [-1, 1]:
    surround(p, side * 0.139, 0, 0.028, 0.844, 0.003, 0.011, 0x685E50, 0.003)
    for i in range(9):
      z = (i - 4) * 0.098
      edge = i in (0, 8)
      w = 0.057 if edge else 0.022
      surround(p, side * 0.064, z, 0.123, w, 0.002, 0.011, 0x575451, 0.003)
    for s in [-1, 1]:
      p.rod(
        (side * 0.091, 0.012, s * 0.39),
        (side * 0.091, 0.015, s * 0.39),
        0.013,
        0.011,
        0x8D806C,
        6,
        caps=True,
      )
  p.cuboid((0, 0.007, 0), (0.018, 0.012, 0.83), 0x4A453E)
  return p


def root_flare(p):
  # Six shallow ridges disappear into the existing above-ground cylinder.
  def radial(i, r, y):
    a = i * tau / 30
    return cos(a) * r, y, sin(a) * r

  inner = [radial(i, 0.187, 0.128) for i in range(30)]
  mid = [radial(i, 0.293, 0.039 + 0.025 * cos(i * 1.26)) for i in range(30)]
  outer = [radial(i, 0.388 + 0.042 * cos(i * 1.29), 0.006) for i in range(30)]
  for i in range(30):
    p.plate(inner[i - 1], inner[i], mid[i], mid[i - 1], 0x604934, [0.9, 0.91, 0.68, 0.68])
    p.plate(mid[i - 1], mid[i], outer[i], outer[i - 1], 0x674733, [0.6, 0.7, 0.91, 0.94])


def brick():
  p = Part('BrickRim')
  root_flare(p)
  rng = Random(1931)
  p.cuboid((0, 0.001, 0), (1.217, 0.009, 1.57), 0x554334)
  masonry = (0x925740, 0x754731, 0xA4644A, 0x854C34, 0xA27058)
  for side in [-1, 1]:
    for i in range(8):
      surround(
        p,
        side * 0.557,
        (i - 3.5) * 0.195,
        0.098,
        0.19,
        0.004,
        rng.uniform(0.012, 0.018),
        rng.choice(masonry),
        0.005,
      )
    for i in range(5):
      surround(
        p,
        (i - 2) * 0.203,
        side * 0.731,
        0.199,
        0.098,
        0.004,
        rng.uniform(0.012, 0.018),
        rng.choice(masonry),
        0.005,
      )
  # Chips lie flat at the perimeter and rise a little around the buttresses.
  for i in range(238):
    x, z = rng.uniform(-0.47, 0.47), rng.uniform(-0.63, 0.63)
    if x * x + z * z < 0.089:
      continue
    angle, r = rng.uniform(0, tau), rng.uniform(0.009, 0.04)
    a = rng.uniform(0.008, 0.013)
    p.face(
      [
        (x + r * cos(angle + q), h, z + r * sin(angle + q))
        for q, h in [(-0.25, a), (3.47, 0.006), (2.93, 0.008), (0.28, 0.007)]
      ],
      rng.choice((0xA47946, 0x372C20, 0x715137, 0x50392B)),
    )
  return p


def grate():
  p = Part('IronWell')
  root_flare(p)
  p.cuboid((0, 0, 0), (1.25, 0.011, 1.51), 0x302C26)
  for side in [-1, 1]:
    surround(p, side * 0.604, 0, 0.044, 1.51, 0.004, 0.014, 0x645E51, 0.004)
    surround(p, 0, side * 0.733, 1.16, 0.044, 0.004, 0.014, 0x645E51, 0.004)
    for i in range(24):
      x = (i - 11.5) * 0.048
      start = sqrt(max(0, 0.488**2 - max(0, abs(x) - 0.016) ** 2))
      d = 0.703 - start
      p.cuboid(
        (x, 0.011, side * (start + d * 0.5 + 0.003)),
        (0.029, 0.012, d),
        0x575449 if i % 5 else 0x615D51,
      )
    for z in [0.548, 0.67]:
      p.cuboid((0, 0.013, side * z), (1.159, 0.011, 0.029), 0x6C675D)
    for s in [-1, 1]:
      p.rod(
        (s * 0.537, 0.018, side * 0.67),
        (s * 0.537, 0.023, side * 0.67),
        0.018,
        0.016,
        0x827969,
        6,
        caps=True,
      )
  for i in range(36):
    a, b = tau * i / 36, tau * (i + 1) / 36

    def pt(angle, r, y):
      return r * cos(angle), y, r * sin(angle)

    p.plate(
      pt(a, 0.451, 0.019), pt(b, 0.451, 0.019), pt(b, 0.505, 0.019), pt(a, 0.505, 0.019), 0x746B5D
    )
    p.plate(
      pt(a, 0.451, 0.004), pt(b, 0.451, 0.004), pt(b, 0.451, 0.019), pt(a, 0.451, 0.019), 0x474237
    )
  return p


def cobbles():
  p = Part('WaterStone')
  rng = Random(4033)
  for j in range(9):
    a = j * 2.39996 + rng.uniform(-0.13, 0.13)
    x = cos(a) * sqrt(j) * 0.102
    z = sin(a) * sqrt(j) * 0.083
    radius = rng.uniform(0.052, 0.126)
    ink = rng.choice([0x6E6152, 0x928674, 0x7A766E, 0xADA598, 0x504E49])
    shape = [rng.uniform(0.78, 1.06) for i in range(9)]

    def loop(r, y, shift, x=x, z=z, radius=radius, shape=shape):
      return [
        (
          x + radius * (r * cos(tau * i / 9) * shape[i] + shift),
          radius * y,
          z + radius * r * sin(tau * i / 9) * 0.75,
        )
        for i in range(9)
      ]

    bottom, middle, top = loop(0.83, -0.13, 0.073), loop(1, 0.19, 0), loop(0.66, 0.48, -0.014)
    for i in range(9):
      p.plate(bottom[i - 1], middle[i - 1], middle[i], bottom[i], ink, [0.42, 0.76, 0.76, 0.42])
      p.plate(middle[i - 1], top[i - 1], top[i], middle[i], ink, [0.76, 1, 1, 0.76])
      p.face([top[i - 1], (x, radius * 0.56, z), top[i]], ink, shade=1.09)
  return p


def blade(p, rng, x, z, angle, h, spread, w, ink):
  # Broad leaves bend outwards, fresh shoots stand clear of last year's tips.
  arch = rng.uniform(1.08, 1.59)
  twist = rng.uniform(-0.64, 0.64)

  def point(t, side):
    a, b = cos(angle + twist * t), sin(angle + twist * t)
    r = spread * t**1.42
    across = w * (0.43 + 0.59 * sin(t * pi)) * (1 - t**5) * side
    return (
      x + a * r - b * across,
      h * (2.06 * t - arch * t * t) - 0.011 + side * 0.14 * w,
      z + b * r + a * across,
    )

  shade = rng.uniform(0.77, 1.25)
  for i in range(5):
    a0, b0 = i / 5, (i + 1) / 5
    pts = [point(a0, -1), point(a0, 1), point(b0, 1), point(b0, -1)]
    if i == 4:
      pts.pop()
    p.face(pts, ink, shade=[shade * (0.44 + 0.138 * i)] * 2 + [shade * (0.57 + 0.15 * i)] * 2)


def clump(name, number, palette, height, radius, width):
  p = Part(name)
  rng = Random(1139 + number)
  for i in range(number):
    a = i * 2.39996 + rng.uniform(-0.19, 0.19)
    r = radius * rng.uniform(0.1, 1.0)
    blade(
      p,
      rng,
      r * cos(a),
      r * sin(a),
      a + rng.uniform(-0.45, 0.45),
      height * rng.uniform(0.72, 1.18) * (1.32 - r * 0.67 / radius),
      r * rng.uniform(0.73, 2.19),
      width * rng.uniform(0.65, 1.23),
      rng.choice(palette),
    )
  return p


def susan():
  p = clump('Coneflower', 37, [0x72833D, 0x536E32, 0x495A33], 0.28, 0.11, 0.029)
  rng = Random(1954)
  for i in range(7):
    a = i * 2.39996
    x, z = (0.16 + 0.027 * (i % 3)) * cos(a), (0.16 + 0.04 * (i % 3)) * sin(a)
    y = rng.uniform(0.47, 0.74)
    p.rod((x * 0.46, -0.012, z * 0.46), (x, y, z), 0.009, 0.004, 0x677440, 4)
    for s in [-1, 1]:
      p.face(
        [
          (x * 0.79, y * 0.54, z * 0.79),
          (x + 0.056 * s, y * 0.67, z + 0.021),
          (x + 0.11 * s, y * 0.7, z - 0.012),
          (x + 0.049 * s, y * 0.63, z - 0.033),
        ],
        0x7B8C3D,
      )
    for j in range(11):
      b = j * tau / 11

      def point(r, dy, t, x=x, y=y, z=z, b=b):
        return x + cos(b + t) * r, y + dy + 0.193 * cos(b) * r, z + sin(b + t) * r

      p.face(
        [
          point(0.008, 0, 0),
          point(0.035, 0, 0.33),
          point(0.049, -0.013, 0.18),
          point(0.049, -0.013, -0.22),
          point(0.034, 0, -0.29),
        ],
        0xEEA328 if j % 2 else 0xEBBA50,
      )
    p.rod((x, y - 0.003, z), (x, y + 0.016, z), 0.017, 0.009, 0x593626, 7, caps=True)
  return p


def components():
  return [
    [inlet()],
    [brick()],
    [grate()],
    [cobbles()],
    [clump('Sedge', 63, [0x997D3D, 0xA2A045, 0x888D45, 0x74814A], 0.49, 0.15, 0.014)],
    [clump('Liriope', 47, [0x445D36, 0x648141, 0x789242, 0x465532], 0.32, 0.115, 0.019)],
    [susan()],
    [clump('MownEdge', 34, [0x887846, 0x858044, 0x60682F], 0.105, 0.103, 0.009)],
  ]


def exhibit(place):
  place('BrickRim', -0.818)
  place('IronWell', 0.818)
  place('CurbInlet', 0, 0, 1.012)
  for i in range(5):
    place('WaterStone', (i - 2) * 0.48, 0, -1.08 + 0.057 * sin(i * 3.75))
  place('MownEdge', -1, 0, 1.013)
  place('Sedge', -0.916, 0, -1.197)
  place('Liriope', 0.95, 0, -1.189)
  place('Coneflower', 0.1, 0, -1.284)
  return (1.617, -4.459, 3.441), (0, 0.093, 0.052)
