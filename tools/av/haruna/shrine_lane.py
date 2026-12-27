"""Shallow overlapping ridges and a high lantern rack above the street."""

from math import sin, cos


def horizon(shape):
  for i, (x, nz, y) in enumerate(shape.points):
    if y > 0:
      rise = min(1, y / 64)
      y = 65 * (1 - (1 - min(1, y / 102)) ** 1.39) + rise * (6 * sin(0.043 * x) + 3 * cos(0.105 * nz))
    shape.points[i] = (x, nz, y)
    r, g, b, a = shape.colors[i]
    shape.colors[i] = (r * 0.88, g * 1.36, b * 1.51, a)


def entrance(house, light, index):
  top = 6.3 if index else 9.19
  for s in (-1, 1):
    z = s * 5.33
    x = -1.56
    house.cuboid((x, top * 0.51, z), (0.145, top * 1.02, 0.145), 0x802C1E)
    house.cuboid((x, top - 0.88, z - 0.5 * s), (0.54, 0.32, 1.5), 0x2F313E)
    for k in range(4 if index else 7):
      h = top - 1.46 - 0.72 * k
      light.rod(
        (x, h - 0.31, z - 0.58 * s),
        (x, h + 0.31, z - 0.58 * s),
        0.27,
        0.27,
        0xFF9738 if index else 0xFF5834,
        12,
      )
      for v in [-0.31, 0.31]:
        house.rod((x, h + v - 0.05, z - 0.58 * s), (x, h + v + 0.05, z - 0.58 * s), 0.26, 0.26, 0x3A2620, 9)
    for n in range(5):
      xx = n * 1.93 + 0.22
      house.cuboid((xx, -0.28, 6.31 * s), (0.19, 2.97, 0.21), 0x88482F)
      for j in range(3):
        house.cuboid((xx + 0.66, 0.56 + 0.24 * j, 6.31 * s), (1.96, 0.096, 0.14), 0x995439)
    house.cuboid((3.92, -1.5, 6.2 * s), (9.74, 3.8, 1.16), 0x847362)
  roof = 0x3E4157
  for j in range(3 - index):
    y = 3.33 + 2.89 * j
    for k in range(44):
      u = (k - 22) * 0.29
      house.cuboid((-1.52, y, u), (0.91, 0.067, 0.2), roof)
    for k in range(3):
      house.cuboid((-1.29, y - 1.1, (k - 1) * 3.66), (0.13, 0.8, 1.89), 0xAA3528 if index else 0x334867)
