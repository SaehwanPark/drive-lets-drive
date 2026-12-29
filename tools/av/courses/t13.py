"""Industrial start line on the long circuit, plus two distinct road spans."""

from itertools import pairwise

from forms import Part

cast = 0x9E988E
zinc = 0x78868B
pale = 0xD6D2CB
dark = 0x384048
soot = 0x1A242C
red = 0xA53431
night = 0xFDDFB5
silver = 0xB3B8B4
blue = 0x22324C


def frame():
  p = Part('Pier')
  p.cuboid((4, -0.52, 0), (7.96, 1.18, 9.6), 0x737577)
  for x in (0.48, 1.28, 6.17):
    p.cuboid((x, 0.076, 0), (0.084, 0.017, 9.6), pale if x < 1 else 0x8D8C86)
  p.cuboid((7.89, 0.164, 0), (0.21, 0.32, 9.6), silver)
  p.cuboid((10.25, -1.42, 0), (4.64, 6.88, 9.6), cast)
  p.cuboid((8.03, 0.344, 0), (0.21, 0.55, 9.6), dark)
  p.cuboid((7.97, 2.4, 0), (0.37, 0.97, 9.6), pale)
  p.cuboid((7.93, 2.92, 0), (0.46, 0.14, 9.6), dark)
  p.cuboid((7.98, 1.23, 0), (0.23, 1.47, 9.47), 0x414F59)
  p.cuboid((7.845, 1.77, 0), (0.03, 0.22, 9.42), 0x5E6E72)
  for i in range(6):
    z = -4.71 + i * 1.57
    p.cuboid((7.87, 1.32, z), (0.128, 2, 0.067), silver)
    if i % 3 == 0:
      p.cuboid((7.71, 1.1, z), (0.47, 2.12, 0.274), cast)
  p.cuboid((7.67, 2.29, 0), (1.02, 0.17, 9.59), dark)
  for x, y, w in [(12.47, 4.7, 0.51), (18.59, 7.72, 0.68)]:
    p.cuboid((x, (y - 5) / 2, -4.52), (w, 5 + y, 0.53), cast)
    p.cuboid((x, y - 0.36, 0), (w + 0.17, 0.57, 9.61), 0x918B81)
  p.plate((7.89, 2.56, -4.8), (7.89, 2.56, 4.8), (18.95, 7.88, 4.8), (18.95, 7.88, -4.8), zinc)
  for z in (-4.68, 0):
    p.rod((7.97, 2.86, z), (18.85, 8.23, z), 0.119, 0.117, zinc, 6)
    p.rod((18.74, 7.67, z), (18.74, 9.04, z), 0.044, 0.04, dark, 6)
    for h in (8.49, 9.02):
      p.rod((18.74, h, z), (18.74, h, z + 4.8), 0.036, 0.034, dark, 6)
  p.cuboid((18.72, 7.89, 0), (0.51, 0.35, 9.61), silver)
  p.cuboid((18.92, 7.52, 0), (0.18, 0.37, 9.6), 0x185760)
  return (p,)


def bank(kind):
  p = Part(kind)
  count = 0
  for i in range(9):
    for j in range(6):
      if kind == 'Portal' and i < 3 and j in (2, 3):
        continue
      if kind == 'Access' and i < 6 and j == 5:
        continue
      count += 1

      def at(u, v, i=i, j=j):
        x = i * 1.185 + u
        return (8.05 + x, 2.91 + x * 0.493, -4.56 + j * 1.52 + v)

      p.plate(at(0, 0), at(0, 1.52), at(1.185, 1.52), at(1.185, 0), 0x526177)

      def face(x, z):
        a, b, c = at(x, z)
        return (a, b + (0.026 if x in (0.55, 0.562) else 0.014), c)

      p.plate(
        face(0.025, 0.019),
        face(0.025, 1.501),
        face(1.16, 1.501),
        face(1.16, 0.019),
        blue,
        0.68 + ((i + 3 * j) % 5) * 0.05,
      )
      p.plate(
        face(0.55, 0.023), face(0.55, 1.498), face(0.562, 1.498), face(0.562, 0.023), 0x475572
      )
  assert count == (54 if kind == 'Solar' else 48)
  if kind == 'Portal':
    p.cuboid((9.53, 3.92, 0), (2.78, 2.22, 2.84), dark)
    p.cuboid((8.48, 3.9, 0), (0.71, 2, 2.68), soot)
    p.cuboid((8.02, 5.01, 0), (0.73, 0.26, 3.01), red)
    p.cuboid((8, 4.81, 0), (0.7, 0.1, 3.01), pale)
    for z in (-1.461, 1.461):
      p.cuboid((9.58, 3.88, z), (3.3, 2.33, 0.13), pale)
    for y in (3.61, 4.12):
      p.cuboid((8.02, y, 0), (0.066, 0.045, 2.8), zinc)
  if kind == 'Access':
    for j in range(18):
      p.cuboid((8.12 + j * 0.395, 3.04 + j * 0.195, 3.77), (0.4, 0.218, 1.43), cast)
    p.rod((8.1, 4, 3.04), (15.21, 7.51, 3.04), 0.045, 0.04, silver)
  return (p,)


def control():
  p, g, l = Part('Timepost'), Part('TimingGlass'), Part('LineLight')
  for x in (-1.46, 1.46):
    for z in (-2.38, 2.38):
      p.cuboid((x, -2.41, z), (0.51, 4.82, 0.46), cast)
  for h, dx, dy, dz, col in [
    (-0.16, 4.62, 0.45, 6.41, dark),
    (0.54, 3.89, 1.06, 6.04, pale),
    (1.01, 4.02, 0.16, 6.08, red),
    (2.63, 4.68, 0.35, 6.82, cast),
    (2.88, 4.73, 0.21, 6.88, pale),
  ]:
    p.cuboid((0, h, 0), (dx, dy, dz), col)
  for sign in (-1, 1):
    x = sign * 1.94
    g.plate((x, 1, -3), (x, 1, 3), (x, 2.47, 3), (x, 2.47, -3), 0x455E71, [0.37, 0.48, 1, 0.72])
    for j in range(6):
      p.cuboid((x, 1.7, -3 + 1.2 * j), (0.118, 1.58, 0.092), zinc)
    g.plate(
      (-1.93, 1, 3 * sign),
      (1.93, 1, 3 * sign),
      (1.93, 2.46, 3 * sign),
      (-1.93, 2.46, 3 * sign),
      0x364A55,
      [0.4, 0.48, 0.78, 1],
    )
    for j in (-0.63, 0.63):
      p.cuboid((j, 1.7, 3 * sign), (0.092, 1.58, 0.118), silver)
    l.cuboid((-2.22, 2.441, 1.52 * sign), (0.056, 0.063, 2.44), night)
  p.rod((0.83, 2.9, 1.32), (0.83, 6.88, 1.32), 0.063, 0.034, zinc, 7)
  p.cuboid((0.83, 5.2, 1.32), (0.11, 1.7, 0.28), pale)
  return p, g, l


def charger():
  p = Part('Charger')
  p.cuboid((0, 0.084, 0), (1.26, 0.16, 1.76), cast)
  p.cuboid((0, 1.14, 0), (0.76, 2.12, 1.04), 0x49535B)
  p.cuboid((0, 2.23, 0), (0.81, 0.16, 1.09), pale)
  p.cuboid((-0.391, 1.22, 0), (0.072, 1.82, 1.046), pale)
  p.cuboid((-0.434, 1.55, 0), (0.031, 0.39, 0.34), soot)
  p.cuboid((-0.451, 1.85, 0), (0.025, 0.044, 0.77), 0x32BFA5)
  for sign in (-1, 1):
    z = sign * 0.54
    p.rod((-0.57, 0.12, 1.3 * z), (-0.57, 0.92, 1.3 * z), 0.06, 0.06, zinc, 6, caps=True)
    path = [
      (0.17, 1.91, z),
      (-0.1, 2.11, 1.37 * z),
      (-0.35, 1.88, 1.52 * z),
      (-0.41, 0.62, 1.35 * z),
      (-0.36, 0.54, 1.21 * z),
      (-0.39, 1.3, 1.1 * z),
    ]
    for a, b in pairwise(path):
      p.rod(a, b, 0.028, 0.027, soot, 6)
  return (p,)


def crossing(road):
  p = Part('Antonius' if road else 'Postweg')
  half = 6.6 if road else 3.1
  h = 6.24 if road else 5.83
  p.cuboid((0, h + 0.63, 0), (28.4, 1.21, half * 2), 0x727676)
  p.cuboid((0, h + 1.24, 0), (32.1, 0.21, half * 2 + 0.11), 0x50585C)
  for side in (-1, 1):
    x = side * 13
    p.cuboid((x, (h - 7) / 2, 0), (2.61, h + 7, half * 2), cast)
    p.cuboid((side * 12.9, h - 0.23, 0), (3.44, 0.55, half * 2 + 0.22), dark)
    for sign in (-1, 1):
      z = half * sign
      # Grade the concrete wing into the wooded bank. Expansion joints and
      # a low coping break the long flat faces seen through the windscreen.
      for panel in range(7):
        a = panel
        b = panel + 1

        def along(t, drop, lip=0, side=side, sign=sign, z=z, h=h):
          return (side * (13 + t), h + 1 - 0.53 * t - drop, z + sign * (5 * t / 7 + lip))

        p.plate(
          along(a, 11),
          along(b, 11),
          along(b, 0),
          along(a, 0),
          0x97988F,
          [0.39, 0.31, 0.82 + 0.02 * (panel % 4), 0.76 + 0.02 * (panel % 4)],
        )
        p.plate(
          along(a, 0.02, 0.012),
          along(a + 0.036, 0.02, 0.012),
          along(a + 0.036, 7, 0.012),
          along(a, 7, 0.012),
          0x555954,
        )
        p.plate(
          along(a, 0.13, 0.057),
          along(b, 0.13, 0.057),
          along(b, -0.16, 0.057),
          along(a, -0.16, 0.057),
          0xACACA1,
        )
        p.plate(
          along(a, -0.16, 0.057),
          along(b, -0.16, 0.057),
          along(b, -0.16, -0.42),
          along(a, -0.16, -0.42),
          silver,
        )
        p.plate(
          along(a, 0.23, 0.021),
          along(b, 0.23, 0.021),
          along(b, 0.13, 0.021),
          along(a, 0.13, 0.021),
          0x686963,
        )
        for seam in range(1, 6):
          y = h + 1 - a * 0.53 - seam * 1.21
          if y < 0.8:
            continue
          p.plate(
            along(a, y, 0.014),
            along(b, y - 0.53, 0.014),
            along(b, y - 0.49, 0.014),
            along(a, y + 0.04, 0.014),
            0x737670,
          )
      if side == 1:
        p.cuboid((0, h + 0.68, z), (29.4, 1.51, 0.49), pale)
        p.cuboid(
          (0, h + 0.67, z + sign * 0.266), (25.2, 1.24, 0.13), 0x344552 if road else 0x59696B
        )
      for t in (-0.27, 0.27):
        p.cuboid(
          (side * 11.35, h + 0.67 + t, z + sign * 0.338),
          (1.62, 0.13, 0.032),
          red if t < 0 else silver,
        )
    for i in range(1, 9):
      p.cuboid((x - side * 1.371, h - i * 0.63, 0), (0.17, 0.072, half * 2), 0x838078)
    for i in range(4):
      p.cuboid((0, h - 0.177, side * half * (0.121 + 0.237 * i)), (23.75, 0.42, 0.28), 0x535B61)
  for sign in (-1, 1):
    z = sign * half
    for j in range(17):
      x = (j - 8) * 1.78
      p.rod((x, h + 1.25, z), (x, h + 2.66, z), 0.045, 0.039, dark, 6)
    for y in (1.66, 2.13, 2.64):
      p.cuboid((0, h + y, z), (29.31, 0.058, 0.063), zinc)
  return (p,)
