"""Hay loft and field entrances in the rural Eifel. Local metres, Y up."""

from math import cos, sin
from random import Random

from forms import Part

wood = 0x705340
grey = 0x807563
iron = 0x5F625A
tile = 0x58545A


def shed():
  # The foundation extends below the floor. A lintel spans both doors
  # under the eaves. The second leaf is slid aside, showing stored hay.
  p, t = Part('Hayloft'), Part('Ironwork')
  rng = Random(817)
  p.cuboid((0, -0.577, 0), (6.22, 1.628, 9.42), 0x7B7364)
  p.cuboid((0.21, 1.793, 0), (5.69, 3.107, 9.33), 0xDFD3B5)
  for side in (-1, 1):
    e = side * 4.682
    p.face([(-3.052, 3.32, e), (3.052, 3.32, e), (0, 5.79, e)], 0x45372D)
    for i in range(-10, 11):
      height = 2.346 - abs(i) * 0.215
      p.cuboid(
        (i * 0.276, 3.29 + 0.5 * height, e + side * 0.052),
        (0.252, height, 0.115),
        wood,
        rng.uniform(0.72, 1.16),
      )
    p.cuboid((0, 4.29, side * 4.817), (1.12, 1.07, 0.091), 0x2F2924)
    for i in range(-1, 2):
      p.cuboid((0.29 * i, 4.29, side * 4.876), (0.081, 1.132, 0.044), grey)
    p.cuboid((0, 3.691, side * 4.794), (1.284, 0.132, 0.311), grey)
    for layer in range(2):
      for index in range(8):
        along = -2.618 + index * 0.742
        p.cuboid(
          (along, 0.162 + 0.326 * layer, side * 4.682),
          (0.707, 0.309, 0.136),
          rng.choice([0x817468, 0x777265, 0x8C8171]),
        )
    p.cuboid((0, 3.05, side * 4.693), (6.156, 0.222, 0.168), wood)
    p.cuboid((side * 2.948, 1.79, 0), (0.304, 3.111, 9.34), 0xD7C7A6)
    p.cuboid((side * 3.089, 3.225, 0), (0.194, 0.239, 9.86), wood)
    for z in (-4.65, -2.23, 2.23, 4.65):
      p.cuboid((side * 3.067, 1.638, z), (0.24, 3.296, 0.218), wood)
      p.rod((side * 3.16, 2.243, z), (side * 3.417, 3.031, z), 0.062, 0.059, wood, 4)

    # Dark underside, separate slate courses, verge boards, suspended gutter.
    def roof(a, y, z, side=side):
      return (side * a, 5.883 - 0.789 * a + y, z)

    p.plate(
      roof(0, -0.08, -5.16),
      roof(3.63, -0.08, -5.16),
      roof(3.63, -0.08, 5.16),
      roof(0, -0.08, 5.16),
      0x3D342F,
    )
    for row in range(14):
      a, b = row * 0.26, (row + 1) * 0.26
      for j in range(5):
        v = -5.16 + 2.064 * j
        p.plate(
          roof(a, -0.024, v),
          roof(a, -0.024, v + 2.065),
          roof(b, 0.011, v + 2.065),
          roof(b, 0.011, v),
          tile,
          rng.uniform(0.76, 1.28),
        )
    for z in (-5.175, 5.175):
      p.rod(roof(0, -0.033, z), roof(3.684, -0.033, z), 0.107, 0.107, grey, 5, 1, True)
    t.rod(roof(3.669, -0.081, -5.18), roof(3.669, -0.081, 5.18), 0.105, 0.105, iron, 7)
    t.rod(roof(3.666, -0.098, 4.63), (side * 3.261, 2.571, 4.63), 0.063, 0.058, iron)
    t.rod((side * 3.261, 2.571, 4.63), (side * 3.261, -0.18, 4.63), 0.058, 0.057, iron)
  p.rod((0, 5.922, -5.317), (0, 5.922, 5.317), 0.13, 0.124, 0x70686A, 6, 1, True)
  p.cuboid((-3.118, 1.584, 0), (0.098, 2.743, 4.25), 0x312622)
  for row in range(3):
    for k in range(3):
      p.cuboid(
        (-3.209, 0.49 + row * 0.499, 0.572 + k * 0.573 + 0.064 * (row % 2)),
        (0.187, 0.484, 0.551),
        0xBA913E,
        rng.uniform(0.33, 0.71),
      )
      for i in (-1, 1):
        p.cuboid(
          (-3.312, 0.49 + row * 0.499, 0.572 + k * 0.573 + 0.064 * (row % 2) + i * 0.131),
          (0.021, 0.468, 0.023),
          0x6C583C,
        )
      for h in (0.42, 0.554):
        p.cuboid(
          (-3.306, h + row * 0.499, 0.572 + k * 0.573 + 0.064 * (row % 2)),
          (0.015, 0.038, 0.563),
          0xAB8D44,
          rng.uniform(0.46, 0.82),
        )
  t.cuboid((-3.307, 2.909, 1.03), (0.131, 0.086, 6.51), iron)
  for z in (-1.044, 3.207):
    for n in range(10):
      p.cuboid(
        (-3.348, 1.531, z + (n - 4.5) * 0.208), (0.089, 2.549, 0.203), wood, rng.uniform(0.77, 1.26)
      )
    for h in (0.638, 2.423):
      p.cuboid((-3.407, h, z), (0.092, 0.157, 2.048), grey)
    p.rod((-3.402, 0.723, z - 0.93), (-3.402, 2.37, z + 0.93), 0.096, 0.092, grey, 4)
    t.cuboid((-3.449, 1.577, z + 0.858), (0.066, 0.341, 0.085), iron)
  return p, t


def gate():
  p, w = Part('FiveBar'), Part('Hinges')
  for z in (0, 4):
    p.rod((0, -0.46, z), (0.024, 1.391, z), 0.138, 0.116, grey, 7, 1, True)
    for h in (0.475, 1.102):
      w.rod((-0.127, h, z), (-0.258, h, z), 0.039, 0.035, iron, 5, 1, True)
      w.cuboid((-0.255, h, z + (0.28 if z < 1 else -0.28)), (0.045, 0.064, 0.414), iron)
  for z in (0.219, 1.893, 3.792):
    p.cuboid((-0.178, 0.661, z), (0.095, 0.998, 0.134), wood)
  for i in range(5):
    p.cuboid((-0.091, 0.26 + i * 0.206, 2), (0.063, 0.107, 3.67), 0x958570, 0.93 - 0.043 * i)
  p.rod((-0.204, 0.22, 0.28), (-0.204, 1.095, 3.703), 0.085, 0.078, grey, 4)
  w.rod((-0.224, 1.226, 3.725), (-0.146, 1.296, 4.052), 0.035, 0.031, iron, 6, 1, True)
  return p, w


def strand():
  p, w = Part('SplitPost'), Part('Tension')
  p.rod((0, -0.56, 0), (0.044, 1.273, 0), 0.104, 0.073, grey, 5, 1, True)
  for j in range(3):
    y = 0.361 + j * 0.366
    for a, b in ((0, 1.74), (1.74, 3.5)):
      w.rod(
        (-0.044, y - (0.049 if a else 0), a),
        (-0.044, y - (0.049 if b < 3.5 else 0), b),
        0.013,
        0.013,
        iron,
        4,
      )
    w.cuboid((-0.051, y, 0), (0.077, 0.067, 0.035), iron)
  return p, w


def cock():
  # A loose heap raked up to dry. Rounded hay edges collapse inward, with
  # cooler, darker straw below the sunlit cap. No modern wrapped cylinders.
  p = Part('Windrow')
  rng = Random(269)
  for i in range(16):
    a = i * 0.392699
    b = a + 0.392699

    def ring(q, t):
      r, h = ((1.11, -0.233), (1.18, 0.32), (0.773, 1.069), (0.311, 1.434), (0.07, 1.509))[t]
      u = r * (1 + 0.075 * cos(q * 5) + 0.04 * cos(q * 3 + t))
      return (0.132 * h + u * cos(q), h + 0.062 * sin(2 * q + t), u * 0.861 * sin(q))

    for j in range(4):
      p.plate(
        ring(a, j),
        ring(b, j),
        ring(b, j + 1),
        ring(a, j + 1),
        rng.choice([0xB29858, 0xB39F59, 0x998549]),
        [0.44 + 0.19 * j] * 2 + [0.62 + 0.2 * j] * 2,
      )
    # Splayed straw follows the fall of the bundle. Individual fans
    # overhang one another and break the outline of the raked heap.
    for j in range(8):
      level = 4 if j % 3 == 1 else 3 if j % 2 else 2
      theta = a + rng.random() * 0.388
      wind = rng.uniform(-0.212, 0.114)
      r = rng.uniform(0.071, 0.266)

      def tuft(q, h, r=r, ring=ring):
        x, y, z = ring(q, h)
        return x + r * cos(q), y + 0.038, z + 0.843 * r * sin(q)

      low = max(0, level - 2)
      color = rng.choice([0xB5995F, 0xD1B977, 0xC9AD61, 0xA68A4E])
      p.plate(
        ring(theta - 0.153, level),
        ring(theta + 0.146, level),
        tuft(theta + wind + 0.014, level - 1),
        tuft(theta + wind - 0.136, level - 1),
        color,
        [0.97, 1.12, 0.698, 0.81],
      )
      p.face(
        [
          tuft(theta + wind + 0.014, level - 1),
          tuft(theta + wind - 0.136, level - 1),
          tuft(theta + wind - 0.062, low),
        ],
        color,
        shade=[0.78, 0.69, 0.452],
      )
  p.face([ring(i * 0.392699, 4) for i in range(16)], 0xB29858)
  return (p,)
