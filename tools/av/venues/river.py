"""Riveted spans and the driver's yard. +X along Arch St, +Z across its deck.
Posts are seated on top of existing walls. Cone origin is the Rapier centre.
"""

from math import sin, cos, tau, hypot, pi
from forms import Part

names = 'Pier Side Cross Vault Lamp Lens Cone Hall Fence Tower Stack Cap'.split()
dark = 0x243A45
edge = 0x799DA7
bronze = 0xB77843
gold = 0xE9AC5A
teal = 0x33626C
iron = 0x304453


def plate(b, a, c, w, depth, z, tint):
  x, y = a
  u, v = c
  f = w / (2 * hypot(u - x, v - y))
  dx, dy = (v - y) * f, (x - u) * f
  corners = [(x + dx, y + dy), (u + dx, v + dy), (u - dx, v - dy), (x - dx, y - dy)]
  faces = [[(px, py, z + d * depth * 0.5) for px, py in corners] for d in (-1, 1)]
  b.face(faces[0][::-1], tint, shade=0.88)
  b.face(faces[1], tint)
  for i in range(4):
    b.plate(
      faces[0][i - 1],
      faces[0][i],
      faces[1][i],
      faces[1][i - 1],
      tint,
      [0.64, 0.64, 0.82, 0.82] if i == 1 else 0.92,
    )


def stud(b, x, y, z, r=0.047):
  for d in [-1, 1]:
    b.rod((x, y, d * z), (x, y, d * (z + r * 0.5)), r, r * 0.73, 0x91A5A6, 7, 1, True)


def pier(b, shed):
  tint = teal if shed else 0x713F32
  for x in [-0.198, 0.198]:
    b.cuboid((x, 4.71, 0), (0.097, 7.04, 0.408), tint)
    for k in [-1, 1]:
      b.cuboid((x, 4.71, 0.18 * k), (0.14, 7.04, 0.048), edge if shed else bronze)
  for i in range(13):
    y = 1.53 + i * 0.483
    s = (-1) ** i
    plate(b, (-s * 0.19, y), (s * 0.19, y + 0.49), 0.075, 0.1, 0, iron)
    if i % 2 == 0:
      stud(b, s * 0.19, y + 0.46, 0.205, 0.034)
  for h, w, d, c in [
    (1.26, 0.81, 0.44, dark),
    (1.48, 0.67, 0.432, tint),
    (1.72, 0.69, 0.431, edge),
    (2.66, 0.6, 0.43, bronze),
    (6.88, 0.74, 0.441, dark),
    (7.51, 0.92, 0.47, tint),
    (8.17, 0.79, 0.44, dark),
  ]:
    b.cuboid((0, h, 0), (w, 0.154, d), c)
  for y in [1.22, 2.64, 6.87, 8.15]:
    for x in [-0.18, 0, 0.18]:
      stud(b, x, y, 0.226, 0.038)
  for k in [-1, 1]:
    b.cuboid((0, 2.18, k * 0.197), (0.42, 0.76, 0.036), 0x202A30)
    for j in range(3):
      plate(b, (-0.18, 1.86 + j * 0.212), (0.18, 2.03 + j * 0.212), 0.089, 0.036, k * 0.223, gold)


def side(b, shed):
  for y, c in [(1.42, dark), (1.56, edge), (7.92, dark), (8.33, teal if shed else bronze)]:
    b.cuboid((0, y, 0), (11.5, 0.13, 0.34), c)
  if shed:
    b.cuboid((0, 8.12, 0), (11.5, 0.37, 0.16), teal)
    for x in [-5.25, -4.05, -2.82, -1.41, 0, 1.41, 2.82, 4.05, 5.25]:
      stud(b, x, 8.13, 0.087)
      for z in [-0.132, 0.132]:
        b.cuboid((x, 8.12, z), (0.067, 0.34, 0.068), edge)
    for k in [-1, 1]:
      for z in [-0.116, 0.116]:
        plate(b, (k * 5.64, 1.6), (0, 7.97), 0.193, 0.084, z, teal)
        plate(b, (k * 5.65, 7.92), (k * 2.72, 4.87), 0.136, 0.063, z, iron)
      for i in range(1, 15):
        u = i / 15
        x = k * (1 - u) * 5.64
        y = 1.6 + 6.37 * u
        b.cuboid((x, y, 0), (0.09, 0.095, 0.25), dark)
        stud(b, x, y, 0.159, 0.032)
      b.cuboid((k * 2.79, 4.81, 0), (0.46, 0.47, 0.36), teal)
      for s in [-1, 1]:
        stud(b, k * 2.79 + s * 0.108, 4.8, 0.18, 0.051)

      # Curved haunch, with light passing through the bracing above it.
      def at(u):
        return (k * (5.69 - 3.97 * u), 5.94 + 1.97 * (1 - (1 - u) ** 3))

      for i in range(9):
        plate(b, at(i / 9), at((i + 1) / 9), 0.16, 0.115, 0, edge)
  else:

    def at(i):
      a = i / 20
      return (-5.75 + 11.5 * a, 2.93 + 4.89 * sin(pi * a) ** 0.66)

    for i in range(20):
      u, v = at(i), at(i + 1)
      plate(b, u, v, 0.385, 0.32, 0, 0x9E4930)
      for s in [-1, 1]:
        plate(b, u, v, 0.056, 0.047, s * 0.173, 0xE5AB65)
    for i in range(1, 20):
      x, h = at(i)
      b.rod((x, 1.55, 0), (x, h, 0), 0.038, 0.038, dark)
      if h < 7.52:
        b.rod((x, h, 0), (x, 7.98, 0), 0.049, 0.049, bronze)
      stud(b, x, h, 0.2, 0.044)
  for y in [1.87, 2.11]:
    b.cuboid((0, y, 0), (11.5, 0.046, 0.076), iron)
  for i in range(22):
    b.cuboid((-5.25 + i * 0.5, 1.83, 0), (0.047, 0.53, 0.064), dark)


def cross(b, shed):
  # Width is adapted to each pair of opposing walls by the placement pass.
  if shed:
    for h in [7.41, 8.23]:
      b.cuboid((0, h, 0), (0.56, 0.162, 17.45), teal)
      b.cuboid((0, h + 0.09, 0), (0.47, 0.047, 17.4), edge)
    for j in range(24):
      x = -8.55 + j * 0.7125
      y = 7.53 if j % 2 else 8.13
      for s in [-1, 1]:
        b.rod((s * 0.163, y, x), (s * 0.163, 15.66 - y, x + 0.713), 0.068, 0.068, dark, 5)
  else:
    for i in range(28):

      def at(t):
        return (0, 7.38 + 0.91 * sin(pi * t / 28), -8.63 + t * 17.26 / 28)

      b.rod(at(i), at(i + 1), 0.27, 0.27, 0xAD5136, 8)
      b.rod((0, 7.22, -8.63 + i * 17.26 / 28), at(i), 0.036, 0.036, dark, 6)
    b.cuboid((0, 7.21, 0), (0.21, 0.14, 17.34), bronze)
  for s in [-1, 1]:
    for x in [-0.192, 0.192]:
      b.rod((x, 5.55, s * 8.49), (x, 7.38, s * 6.13), 0.114, 0.114, teal if shed else bronze, 6)
    b.cuboid((0, 6.98, s * 7.87), (0.424, 0.62, 1.32), teal if shed else iron)
    for x in [-0.218, 0.218]:
      for j in range(7):
        z = (7.34 + j * 0.174) * s
        b.rod((x, 6.86, z), (x * 1.19, 6.86, z), 0.043, 0.035, edge, 6, 1, True)
  for x in [-0.303, 0.303]:
    b.rod((x * 0.8, 7.79, 0), (x, 7.79, 0), 0.426, 0.426, bronze, 12, 1, True)
    b.rod((x, 7.79, 0), (x * 1.17, 7.79, 0), 0.328, 0.29, dark, 12, 1, True)
    for j in range(8):
      a = tau * j / 8
      b.rod((x * 1.17, 7.79, 0), (x * 1.18, 7.79 + cos(a) * 0.26, sin(a) * 0.26), 0.052, 0.015, gold, 4)


def vault(b, shed):
  for s in [-1, 1]:
    for h in [8.25, 8.48] if shed else [8.22]:
      b.rod(
        (-5.75, h, s * 8.35),
        (5.75, h, -s * 8.35),
        0.11 if shed else 0.056,
        0.11 if shed else 0.056,
        iron,
        6,
      )
    if shed:
      for k in [1, 2, 3]:
        x = s * k * 1.625
        b.cuboid((x, 8.31, 0), (0.236, 0.294, 17.15), teal)
        b.cuboid((x, 8.14, 0), (0.34, 0.087, 17.15), dark)
        for z in [-8.28, 8.28]:
          b.cuboid((x, 8.1, z), (0.58, 0.55, 0.45), iron)


def lantern(b, glass):
  if glass:
    b.rod((0, 5.18, 0), (0, 5.76, 0), 0.227, 0.289, 0xFFDC91, 10, 1, True)
    b.rod((0, 5.056, 0), (0, 5.16, 0), 0.145, 0.175, 0xFFAA4E, 8, 1, True)
    return
  b.cuboid((0, 6.58, 0.391), (0.11, 0.153, 1.15), dark)
  b.rod((0, 6.56, 0), (0, 5.89, 0), 0.046, 0.046, iron, 8)
  b.rod((0, 6.09, 0), (0, 5.76, 0), 0.071, 0.38, dark, 10, 1, True)
  b.rod((0, 5.78, 0), (0, 5.73, 0), 0.383, 0.39, bronze, 10, 1, True)
  b.rod((0, 5.13, 0), (0, 5.2, 0), 0.197, 0.26, dark, 10, 1, True)
  for j in range(6):
    a = tau * j / 6
    b.rod((0.25 * cos(a), 5.15, 0.25 * sin(a)), (0.31 * cos(a), 5.75, 0.31 * sin(a)), 0.017, 0.017, iron, 5)


def cone(b, shed):
  rubber = 0x20232A
  b.rod((0, -0.36, 0), (0, -0.307, 0), 0.219, 0.218, rubber, 8, 1, True)
  b.rod((0, -0.306, 0), (0, -0.28, 0), 0.197, 0.169, 0x393537, 16, 1, True)
  for i in range(8):
    a = tau * i / 8
    x, z = cos(a) * 0.183, sin(a) * 0.183
    b.rod((x, -0.303, z), (x, -0.285, z), 0.013, 0.012, 0x57514E, 6, 1, True)
  red = 0xFF5514 if shed else 0xFF3908
  rings = [
    (-0.28, red),
    (-0.24, 0xD42E0C),
    (-0.223, red),
    (-0.104, 0xE6E0CE),
    (-0.103, 0xF6F3EC),
    (-0.011, red),
    (0.11, 0xC1BDB2),
    (0.117, 0xFFFFFF),
    (0.217, red),
    (0.311, 0xD53E11),
    (0.328, red),
    (0.36, red),
  ]
  if not shed:
    rings = [
      (-0.28, red),
      (-0.232, 0xC23308),
      (-0.201, red),
      (-0.054, 0xD2CBBA),
      (-0.049, 0xFFFDF5),
      (0.148, red),
      (0.299, 0xFFB12E),
      (0.321, red),
      (0.36, red),
    ]

  def r(h):
    return 0.161 - (h + 0.28) * 0.178

  for (a, c), (h, _) in zip(rings, rings[1:]):
    b.rod((0, a, 0), (0, h, 0), r(a), r(h), c, 28, 1.14)
  b.rod((0, 0.348, 0), (0, 0.36, 0), 0.053, 0.052, red, 28, 1, True)
  b.rod((0, 0.36, 0), (0, 0.361, 0), 0.034, 0.035, 0x342423, 24, 1, True)


def hall(b, shed):
  # Hipped freight sheds or glazed dispatch offices, 32 metres on centre.
  wall = 0xC4B9A0 if shed else 0x768D91
  b.cuboid((0, 5, -9), (31.85, 10, 18), wall)
  b.cuboid((0, 0.58, 0.031), (31.81, 1.16, 0.28), dark)
  for k in [-1, 1]:
    plate(b, (k * 16, 10), (0, 13.76 if shed else 10.51), 0.41, 20, 0.18 - 9, iron)
    if shed:
      b.face([(-16, 10, k * 9 - 9), (16, 10, k * 9 - 9), (0, 13.76, k * 9 - 9)], wall)
  for j in range(4):
    x = j * 8 - 12
    b.cuboid((x, 3.43, 0.179), (6.8, 6.86, 0.16), iron if shed else 0x445963)
    for i in range(12):
      b.cuboid((x, 0.428 + i * 0.53, 0.284), (6.81, 0.065, 0.055), 0x84929B)
    b.cuboid((x, 7.32, 0.54), (7.6, 0.23, 1.53), 0xD57826 if shed else 0x148E97)
    b.cuboid((x, 8.75, 0.113), (7.84, 1.89, 0.26), 0x2B4A5B)
    for col in range(6):
      b.cuboid((x - 3.89 + col * 1.3, 8.75, 0.31), (0.081, 1.97, 0.105), 0x98ABB4)
    if shed:
      b.cuboid((x, 11.04, 0.09), (3.15 if abs(x) > 7 else 6.27, 0.419, 0.126), iron)
  b.cuboid((0, 9.89, 0.25), (32, 0.21, 0.69), dark)
  for j in range(5):
    b.cuboid((-15.88 + 7.94 * j, 4.88, 0.32), (0.17, 9.76, 0.15), edge)


def fence(b, shed):
  b.cuboid((0, 0.19, 0), (12, 0.38, 0.3), 0x545656)
  for i in range(6):
    x = i * 2 - 5
    b.cuboid((x, 0.51, 0), (1.98, 0.49, 0.25), 0xF3EDE0 if i % 2 else (0xAC4B29 if shed else 0x1D9690))
  for i in range(4):
    x = i * 3 - 5.92
    b.cuboid((x, 1.62, 0), (0.116, 3.22, 0.122), dark)
    b.rod((x, 3.22, 0), (x, 3.61, -0.37), 0.05, 0.05, iron, 5)
  for y in [0.93, 2.94, 3.56]:
    b.cuboid((0, y, -0.32 if y > 3 else 0), (12, 0.05, 0.058), iron)
  for j in range(60):
    x = j * 0.2 - 6
    plate(b, (x, 1), (x + 0.49, 2.91), 0.017, 0.017, 0, edge)


def tower(b):
  b.rod((0, 0, 0), (0, 23, 0), 0.28, 0.163, edge, 10)
  for i in range(6):
    x = (i - 2.5) * 1.17
    for y in [21.06, 22.37]:
      b.cuboid((x, y, 0.28), (1.115, 1.145, 0.88), iron)
      b.cuboid((x, y, 0.74), (0.998, 0.998, 0.054), 0xDEE6D8)
  for y in [19.8, 21, 22.4, 23.14]:
    b.cuboid((0, y, -0.28), (7.58, 0.18, 0.33), dark)
  for x in [-3.71, 3.71]:
    b.rod((0, 16.01, 0), (x, 20, -0.24), 0.105, 0.105, iron)


def stack(b, shed):
  b.rod((0, 18, 0), (0, 27, 0), 4, 3.83, 0x9B5844 if shed else 0xB4C5C6, 24, 1, True)
  for y in [18.32, 21, 24, 26.81]:
    b.rod((0, y, 0), (0, y + 0.23, 0), 4.14, 4.14, iron, 24)
  b.rod((0, 26.98, 0), (0, 29.9, 0), 4.52, 0.21, dark, 24, 1, True)
  b.rod((0, 29.82, 0), (0, 31.9, 0), 0.13, 0.13, iron)
  for k in range(6):
    a = k * tau / 6
    x, z = cos(a) * 3.24, sin(a) * 3.24
    b.rod((x * 1.74, 0, z * 1.74), (x, 18, z), 0.32, 0.25, dark)
    b.rod((x * 1.61, 2, z * 1.61), (x * -1.08, 17, z * -1.08), 0.09, 0.09, iron)


def cap(b):
  b.rod((0, 0, 0), (0, 5, 0), 0.44, 0.22, dark, 8)
  for i in range(3):
    b.rod((0, 2.1 + i, 0), (0, 2.32 + i, 0), 0.46, 0.46, bronze, 8)
  b.rod((0, 4.99, 0), (0, 5.67, 0), 0.42, 0.42, gold, 8, 1, True)


def parts(method):
  assert method in {'canopy', 'bow'}
  shed = method == 'canopy'
  for i, (k, fn) in enumerate(
    zip(names, [pier, side, cross, vault, None, None, cone, hall, fence, tower, stack, cap], strict=True)
  ):
    b = Part(k)
    if fn in [tower, cap]:
      fn(b)
    elif fn:
      fn(b, shed)
    else:
      lantern(b, k == 'Lens')
    yield b, ((i % 4) * 38, 0, (i // 4) * 34)
