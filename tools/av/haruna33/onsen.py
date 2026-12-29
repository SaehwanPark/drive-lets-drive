"""Original hill hotel with inset galleries and a two-flight stop on the spring lane."""

from math import sin
from random import Random

from forms import Part


def gallery():
  exterior = Part('Balcony')
  panes = Part('Shoji')
  light = Part('Lamps')
  accents = Part('Rails')
  rng = Random(453)
  stucco, slate, cedar, bronze = 0xD2CCB6, 0x565661, 0x694331, 0x6C6461

  def build(x, y, z, dx, dy, dz, tint, gain=1):
    exterior.cuboid((x, y, z), (dx, dy, dz), tint, gain)

  width = 19.72
  build(5.21, -3.89, 0, 10.43, 8.2, width, 0x635B54)
  build(5.41, 7.85, 0, 9.44, 15.48, width - 0.12, stucco)
  build(4.97, 15.62, 0, 11.23, 0.42, width + 0.34, slate)
  build(5, 15.86, 0, 11.25, 0.086, width + 0.39, 0x9E9787)
  build(5.83, 17.02, 4.48, 5.36, 2.67, 5.75, 0xA29C8F)
  build(5.83, 18.31, 4.48, 5.61, 0.18, 5.91, slate)
  for k in range(7):
    build(3.124, 16.32 + 0.14 * k, 4.33, 0.083, 0.096, 1.89, bronze)
  for k in [-6, -4, -2]:
    build(6.93, 16.39, k, 2.12, 1.16, 1.84, 0x9E9C98)
    for slot in range(5):
      build(5.84, 16.08 + 0.133 * slot, k, 0.12, 0.075, 1.63, slate)
  for s in [-1, 1]:
    build(5.1, 7.8, s * 9.8, 10.65, 15.7, 0.29, 0xAEAA97)
    for x in [0.22, 3.48, 6.51, 9.89]:
      build(x, 7.8, s * 9.954, 0.18, 15.7, 0.21, stucco)
    for j in range(5):
      y = 1.91 + 3.06 * j
      build(5.02, y - 1.59, s * 9.9, 10.41, 0.175, 0.35, slate)
      for x in [2.05, 4.94, 8.13]:
        build(x, y, s * 10.01, 2.14, 1.88, 0.18, bronze)
        build(x, y, s * 10.106, 1.97, 1.73, 0.056, 0x3C4344)
        if rng.random() > 0.46:
          light.cuboid((x, y, s * 10.139), (1.9, 1.65, 0.019), 0xFFDA97, rng.uniform(0.38, 0.81))
        for dx in [-0.65, 0.03, 0.65]:
          build(x + dx, y, s * 10.16, 0.065, 1.81, 0.084, bronze)
        build(x, y - 0.94, s * 10.17, 2.31, 0.112, 0.29, stucco)
  # Pale horizontal fascia and glazed doors are recessed behind the handrail.
  for j in range(5):
    base = 0.21 + j * 3.06
    build(0.29, base, 0, 1.86, 0.216, width + 0.07, stucco)
    build(-0.622, base - 0.129, 0, 0.115, 0.103, width + 0.071, bronze)
    for k in range(6):
      z = (k - 2.5) * 3.19
      frame = cedar if j < 2 else bronze
      build(0.673, base + 1.41, z, 0.18, 2.68, 3.15, frame)
      build(0.552, base + 1.377, z, 0.104, 2.317, 2.94, 0x263233)
      if rng.random() > 0.4 or j == 0:
        warmed = rng.choice([0xFFD795, 0xFFE3BA, 0xF9C875])
        for dx in [-0.721, 0.721]:
          light.cuboid(
            (0.493, base + 1.37, z + dx), (0.016, 2.231, 1.39), warmed, rng.uniform(0.29, 0.83)
          )
      else:
        panes.cuboid(
          (0.493, base + 1.37, z), (0.019, 2.261, 2.861), 0x55676F, rng.uniform(0.71, 1.21)
        )
      for dx in [-1.43, -0.7, 0, 0.7, 1.43]:
        build(0.453, base + 1.37, z + dx, 0.074, 2.38, 0.049, frame)
      for dy in [0.4, 2.012]:
        build(0.453, base + dy, z, 0.065, 0.048, 2.98, frame)
      if j > 0:
        build(-0.023, base + 1.54, z - 1.58, 1.285, 2.95, 0.121, 0xA49F92)
        for n in range(15):
          accents.cuboid((-0.547, base + 0.692, z + (n - 7) * 0.209), (0.042, 1.16, 0.03), bronze)
        accents.cuboid((-0.547, base + 1.25, z), (0.063, 0.068, 3.22), 0x4C4240)
        accents.cuboid((-0.545, base + 0.286, z), (0.048, 0.054, 3.19), 0x746C5F)
      else:
        build(-0.423, 1.813, z - 1.57, 0.337, 3.29, 0.299, cedar)
  # Low entrance tiled canopy, tie beams, lanterns and dark blue half curtains.
  build(-1.12, 3.36, 0, 3.6, 0.23, 9.14, cedar)
  # The upper stair ends 3.184 m in front of the sliding doors.
  build(-1.599, -3.86, 0, 3.218, 8.107, 9.78, 0x655F59)
  for i in range(10):
    build(
      -1.594, 0.186, (i - 4.5) * 0.976, 3.205, 0.061, 0.967, 0x998E80, 0.89 + 0.052 * sin(i * 0.49)
    )
  for k in range(9):
    x = -2.97 + 0.39 * k
    y = 3.53 + 0.059 * k
    exterior.plate(
      (x, y, -4.57),
      (x, y, 4.57),
      (x + 0.415, y + 0.063, 4.57),
      (x + 0.415, y + 0.063, -4.57),
      0x454751,
      [0.82, 0.87, 0.99, 0.96],
    )
    build(x, y, 0, 0.043, 0.048, 9.14, 0x36373E)
  for n in range(30):
    z = (n - 14.5) * 0.31
    exterior.rod(
      (-2.97, 3.55, z), (0.54, 4.08, z), 0.065, 0.061, slate, 8, 0.93 + 0.085 * sin(n), True
    )
  for side in [-1, 1]:
    build(-2.487, 1.735, side * 4.06, 0.312, 3.4, 0.33, cedar)
    build(-2.487, 0.31, side * 4.06, 0.478, 0.53, 0.51, 0x7D766F)
    for i in range(3):
      z = side * (2.54 + i * 0.504)
      light.rod((-1.77, 2.25, z), (-1.77, 2.842, z), 0.141, 0.143, 0xFFAE59, 12, 0.95, True)
      for y in [2.198, 2.85]:
        build(-1.77, y, z, 0.25, 0.092, 0.27, cedar)
      exterior.rod((-1.77, 2.85, z), (-1.77, 3.32, z), 0.024, 0.022, bronze)
  for n in range(5):
    z = (n - 2) * 0.629
    build(-1.15, 2.38, z, 0.03, 0.62 + 0.053 * sin(n * 1.77), 0.611, 0x22385A)
    build(-1.167, 2.16, z, 0.02, 0.042, 0.611, 0xDED3B7)
  return exterior, panes, light, accents


def steps():
  stone = Part('Stairs')
  water = Part('Runlet')
  lamp = Part('StepLight')
  for j in range(20):
    width = 1.46 if j == 9 or j == 19 else 0.362
    x = j * 0.362 + (1.098 if j > 9 else 0)
    y = 0.17 * (j + 1)
    for s in [-1, 1]:
      stone.cuboid(
        (x + width / 2, y / 2 - 1.325, s * 2.76),
        (width, y + 2.65, 4.26),
        0x7E7870,
        0.98 + 0.036 * sin(j * 3.47),
      )
      for k in range(4):
        stone.cuboid(
          (x + width / 2 - 0.022, y + 0.004, s * (1.156 + k * 1.065)),
          (width, 0.041, 1.056),
          0x817E78,
          0.88 + 0.067 * sin(k * 0.84 + j * 3),
        )
      stone.cuboid((x + width / 2, y / 2 - 1.242, s * 0.532), (width, y + 2.925, 0.211), 0x989081)
      if j % 3 == 1 or j == 19:
        stone.cuboid((x + width * 0.5, y + 0.215, s * 0.53), (0.16, 0.184, 0.202), 0x574C47)
        lamp.cuboid((x + width * 0.5, y + 0.348, s * 0.53), (0.128, 0.126, 0.143), 0xFFCA78)
      if j % 2 == 0:
        stone.rod(
          (x + 0.13, y - 0.07, s * 4.73), (x + 0.13, y + 0.96, s * 4.73), 0.034, 0.034, 0x534A42, 8
        )
    stone.cuboid((x + width / 2, y / 2 - 1.386, 0), (width, y + 2.54, 0.86), 0x615745)
    water.cuboid((x + width / 2, y - 0.088, 0), (width, 0.139, 0.855), 0x958263)
  for s in [-1, 1]:
    for k in range(2):
      x = k * 4.718
      y = 1.042 + 1.7 * k
      for v in [0, -0.32]:
        stone.rod(
          (x, y + v, s * 4.73),
          (x + 3.36, y + 1.59 + v, s * 4.73),
          0.042,
          0.042,
          0x594F46,
          9,
          1,
          True,
        )
        stone.rod(
          (x + 3.36, y + 1.59 + v, s * 4.73),
          (x + 4.718, y + 1.7 + v, s * 4.73),
          0.042,
          0.042,
          0x594F46,
          9,
          1,
          True,
        )
  return stone, water, lamp
