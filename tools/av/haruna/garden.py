"""Tree line on a forested cone, lantern niches and planted granite plinths."""

from random import Random
from math import sin, cos


def horizon(shape):
  rng = Random(707)
  for i, (x, nz, y) in enumerate(shape.points):
    t = max(0, min(1, y / 100))
    contour = sin(0.039 * x - 0.032 * nz) + cos(0.061 * nz + 0.026 * x)
    if y > 0:
      y = y * (0.71 - 0.12 * t) + contour * 5.6 * t
    shape.points[i] = (x, nz, y)
    r, g, b, a = shape.colors[i]
    shape.colors[i] = (r * (1.19 + 0.28 * contour), g * (1.67 + 0.25 * contour), b * 1.76, a)
  # Conifers are seated at actual vertices, not a second estimate of the rim.
  bases = shape.points[::3]
  for x, nz, y in bases:
    if y < 4 or y > 68 or rng.random() < 0.33:
      continue
    h = rng.uniform(3, 9)
    shade = rng.choice([0x456047, 0x698251, 0x58725A, 0x485948])
    shape.rod((x, y - 2, -nz), (x + 0.43, y + h, -nz), h * 0.29, 0.1, shade, 5)


def entrance(house, light, index):
  rng = Random(111 + index)
  for j, (r, g, b, a) in enumerate(house.colors):
    house.colors[j] = (min(1, r * 1.65 + 0.015), min(1, g * 1.54 + 0.013), min(1, b * 1.62 + 0.013), a)
  # A stone base returns across the end wall, with independently dressed beds.
  for s in [-1, 1]:
    for j in range(6):
      for i in range(9):
        x = -0.57 + i * 1.03
        y = 0.87 - j * 0.43
        house.cuboid(
          (x, y, 6.3 * s), (1.02, 0.42, rng.uniform(0.93, 1.09)), rng.choice([0x85775F, 0x857B69, 0x71675E])
        )
    for i in range(36):
      x = rng.uniform(-0.63, 7.69)
      z = rng.uniform(6.11, 6.54) * s
      h = 1.16 + 0.22 * sin(x * 1.9) + rng.uniform(-0.18, 0.29)
      tint = rng.choice([0x889736, 0x6F8C30, 0xB3782D, 0x6C8934, 0x798338])
      house.rod((x, 0.98, z), (x, h + 0.25, z + 0.02), 0.21, 0.41, tint, 6)
      house.rod((x, h + 0.25, z + 0.02), (x, h + 0.46, z + 0.04), 0.41, 0.1, tint, 6, caps=True)
    x = -1.46
    z = s * 5.62
    house.cuboid((x, 0.49, z), (0.59, 3.51, 0.57), 0x684339)
    house.cuboid((x, 2.05, z), (0.93, 0.265, 0.92), 0x403D39)
    light.cuboid((x, 2.78, z), (0.76, 1.24, 0.74), 0xFF9D46, 1.24)
    for n in [-1, 1]:
      for m in [-1, 1]:
        house.cuboid((x + 0.37 * n, 2.78, z + 0.37 * m), (0.066, 1.32, 0.077), 0x5F2D1B)
      house.cuboid((x, 2.78 + n * 0.27, z), (0.8, 0.075, 0.8), 0x6B3D26)
    house.cuboid((x, 3.44, z), (0.97, 0.157, 0.97), 0x423833)
    house.rod((x, 3.5, z), (x, 3.83, z), 0.69, 0.22, 0x474953, 4, caps=True)
    for k in range(2 - index):
      for n in range(8):
        xx = 0.48 + n
        y = 3.23 + 2.89 * k
        house.cuboid((xx, y, 6.22 * s), (1.043, 0.12, 0.81), 0x616067)
        house.rod((xx, y + 0.04, 5.89 * s), (xx, y - 0.06, 6.63 * s), 0.056, 0.059, 0x8A8386)
  for j in range(14):
    z = (j - 6.5) * 0.69
    house.rod((-1.47, 3.19, z), (-1.47, 3.93, z), 0.032, 0.032, 0x594033, 5)
    light.rod((-1.47, 2.87, z), (-1.47, 3.21, z), 0.172, 0.173, 0xFF6736, 9, caps=True)
    house.rod((-1.47, 2.84, z), (-1.47, 2.91, z), 0.185, 0.185, 0x51362A, 9)
