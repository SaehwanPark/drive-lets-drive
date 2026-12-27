"""Two roadside buildings, cedar shutters and a stone lane climbing behind the gallery."""

from random import Random
from math import sin
from forms import Part


def village(index, shelf):
  house = Part('Inn' + str(index))
  glow = Part('Room' + str(index))
  rng = Random(815 + index)
  timber = 0x583625 if index else 0x503327
  plaster = 0xE4C79D if index else 0xF7E5BF
  slate = 0x4C505A if index else 0x383944
  floors = 2 + index if shelf else 3 - index
  top = floors * 2.89 + 0.52
  w = 5.62

  def block(x, y, z, dx, dy, dz, tint=timber):
    house.cuboid((x, y, z), (dx, dy, dz), tint)

  block(4, -2.74, 0, 8.32, 6.58, 11.55, 0x695E53)
  block(4, top / 2, 0, 8, top, w * 2, plaster)
  for s in [-1, 1]:
    block(4, top / 2, s * (w + 0.06), 8.12, top, 0.13, 0x512E1E)
    for x in [0.04, 2.1, 4.11, 6.06, 7.92]:
      block(x, top / 2, s * (w + 0.14), 0.129, top, 0.179, 0x422822)
    for j in range(floors):
      y = 2.89 * j + 1.99
      block(4, y - 1.37, s * (w + 0.21), 8.44, 0.28, 0.5)
      for k in range(4):
        x = 1 + k * 2
        block(x, y, s * (w + 0.18), 1.61, 1.98, 0.12, plaster)
        if k == 3 and j == 0:
          continue
        block(x, y, s * (w + 0.26), 1.23, 1.42, 0.095, 0x332823)
        if rng.random() < 0.58:
          glow.plate(
            (x - 0.52, y - 0.61, s * (w + 0.32)),
            (x + 0.52, y - 0.61, s * (w + 0.32)),
            (x + 0.52, y + 0.61, s * (w + 0.32)),
            (x - 0.52, y + 0.61, s * (w + 0.32)),
            0xFFBD66,
            rng.uniform(0.48, 1.12),
          )
        block(x, y, s * (w + 0.35), 0.07, 1.32, 0.064)
        block(x, y + 0.17, s * (w + 0.35), 1.16, 0.07, 0.064)
        if not shelf:
          block(x, y - 0.67, s * (w + 0.38), 1.48, 0.115, 0.44)
          for n in range(8):
            block(x + (n - 3.5) * 0.17, y - 0.37, s * (w + 0.56), 0.038, 0.57, 0.051)
          block(x, y - 0.08, s * (w + 0.56), 1.52, 0.09, 0.09)
  for j in range(floors):
    y = 2.89 * j + 1.98
    block(-0.037, y - 0.04, 0, 0.14, 2.41, 2 * w, 0x342620)
    for k in range(6):
      z = (k - 2.5) * 1.84
      block(-0.16, y, z, 0.151, 1.91, 1.7, 0x263039)
      if rng.random() < 0.7:
        glow.plate(
          (-0.245, y - 0.92, z - 0.804),
          (-0.245, y + 0.92, z - 0.804),
          (-0.245, y + 0.92, z + 0.804),
          (-0.245, y - 0.92, z + 0.804),
          0xFFC484,
          [0.45, 0.85, 1, 0.42],
        )
      for t in range(5):
        block(-0.29, y, z + (t - 2) * 0.4, 0.053, 1.96, 0.045, 0x56392A)
      for t in range(3):
        block(-0.29, y + (t - 1) * 0.58, z, 0.053, 0.049, 1.83)
    block(-0.49, y - 1.38, 0, 1.54, 0.28, 2 * w + 0.51)
    block(-0.77, y - 1.17, 0, 1.73, 0.085, 2 * w + 0.48, slate)
    if j:
      block(-1.18, y - 0.32, 0, 0.122, 0.109, 11.49)
      for k in range(54):
        block(-1.18, y - 0.72, (k - 26.5) * 0.211, 0.053, 0.838, 0.053)
    for k in range(7):
      block(-0.94, y, (k - 3) * 1.84, 0.14, 2.94, 0.18)
  # Split curtains, lanterns and raised ceramic roof caps.
  for n in range(5):
    zz = (n - 2) * 0.563
    house.plate(
      (-1.37, 2.24, zz - 0.26),
      (-1.37, 3.01, zz - 0.269),
      (-1.37, 3.01, zz + 0.269),
      (-1.4, 2.23 + 0.1 * sin(n), zz + 0.25),
      0xB9371A if index else 0x254564,
    )
    block(-1.413, 2.56, zz, 0.023, 0.065, 0.35, 0xE8D0A1)
  for side in [-1, 1]:
    z = side * 2.12
    house.rod((-1.28, 2, z), (-1.28, 3.52, z), 0.065, 0.065, 0x291D19)
    glow.rod((-1.28, 2.12, z), (-1.28, 2.83, z), 0.237, 0.237, 0xFF6525, 12, 1.12)
    for hy in [2.1, 2.84]:
      house.rod((-1.28, hy - 0.05, z), (-1.28, hy + 0.05, z), 0.246, 0.246, 0x383030, 12, caps=True)
  block(3.69, top, 0, 10.78, 0.31, 13.45, 0x302729)
  if shelf:
    block(3.69, top + 0.24, 0, 11.18, 0.23, 13.95, slate)
    block(5.7, top + 0.7, -3, 2.63, 1.19, 3.77, 0x737079)
  else:

    def tile(s, f, z):
      return (3.74 + s * f * 5.59, top + 0.16 + 2.32 * (1 - f) ** 1.35 + 0.24 * (abs(z) / 6.94) ** 8, z)

    for s in [-1, 1]:
      for i in range(3):
        for j in range(38):
          a, b = i / 3, (i + 1) / 3
          u = 13.88 * (j / 38 - 0.5)
          v = 13.88 * ((j + 1) / 38 - 0.5)
          house.plate(
            tile(s, a, u), tile(s, a, v), tile(s, b, v), tile(s, b, u), slate, rng.uniform(0.8, 1.11)
          )
          house.rod(tile(s, a, u), tile(s, b, u), 0.066, 0.064, 0x626374, 5)
        house.rod(tile(s, a, 6.94), tile(s, b, 6.94), 0.095, 0.099, 0x545463)
      house.face([tile(-1, 1, s * 6.92), tile(1, 1, s * 6.92), tile(1, 0, s * 6.92)], plaster)
    house.rod(tile(1, 0, -7.12), tile(1, 0, 7.12), 0.21, 0.21, slate, 9, caps=True)
  if index:
    for step in range(26):
      h = step * 0.148
      block(
        -1.49 + step * 0.376,
        h / 2 - 2.12,
        8.53,
        0.38,
        h + 4.53,
        3.19,
        rng.choice([0x928881, 0x806E62, 0x94897A]),
      )
    for z in [7.05, 10]:
      for k in range(7):
        x = k * 1.51 - 1.55
        block(x, k * 0.59 + 0.485, z, 0.117, 1.16, 0.117)
      house.rod((-1.59, 1.02, z), (7.71, 4.69, z), 0.083, 0.083, 0x983F25)
  return house, glow
