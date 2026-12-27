"""Philadelphia row houses. Local +Z is the outward normal. Heights are
relative to street level, not the top of the awning or the first floor.
"""

from math import sin, cos, tau
from random import Random
from forms import Part

names = 'Hood Bulb Steps Basket Iron Sign Face Travel'.split()
black = 0x242326
metal = 0x393C3A
brass = 0xC79A55
cream = 0xFFDC99


def escape():
  t = Part('Steps')
  # Grated landing and dog-leg braces. Lowest exposed corner is at 4.78 m.
  for y in (5.51, 8.9):
    for z in (0.12, 1.28):
      t.cuboid((0, y, z), (3.72, 0.126, 0.086), black)
    for x in (-1.77, 1.77):
      t.rod((x, y - 0.67, 0.023), (x, y, 1.25), 0.053, 0.053, metal, 5)
      t.cuboid((x, y, 0.71), (0.14, 0.14, 1.42), black)
    for i in range(17):
      x = i * 0.223 - 1.786
      t.cuboid((x, y + 0.049, 0.69), (0.122, 0.075, 1.29), metal)
      t.cuboid((x, y + 0.61, 1.31), (0.038, 1.056, 0.036), metal)
    for h in (0.25, 1.13):
      t.cuboid((0, y + h, 1.31), (3.65, 0.05, 0.071), black)
    for x in (-1.8, 1.8):
      for j in range(4):
        t.cuboid((x, y + 0.57, j * 0.28 + 0.19), (0.04, 1.12, 0.042), black)
      t.cuboid((x, y + 1.13, 0.665), (0.061, 0.058, 1.36), black)
  for z in (0.44, 1.22):
    for h in (5.5, 6.61):
      t.rod((-1.62, h, z), (1.58, h + 3.39, z), 0.047, 0.047, metal, 6)
  for j in range(12):
    x, y = j * 0.265 - 1.51, 5.62 + 0.2825 * j
    t.cuboid((x, y, 0.84), (0.278, 0.041, 0.81), metal)
    t.cuboid((x, y + 0.55, 1.22), (0.031, 1.11, 0.035), black)
  return t


def threshold(old):
  e, f = Part('Hood'), Part('Bulb')
  if old:
    e.cuboid((0, 3.039, 0.48), (2.08, 0.112, 0.97), 0x16443B)
    e.cuboid((0, 3.116, 0.49), (2.16, 0.075, 1), 0x36625C)
    e.cuboid((0, 2.986, 0.978), (2.033, 0.038, 0.033), brass)
    for x in [-0.918, 0.918]:
      e.rod((x, 2.823, 0.029), (x, 3.003, 0.78), 0.049, 0.04, 0x15362E, 6)
      e.cuboid((x, 2.937, 0.065), (0.155, 0.244, 0.108), 0x2D5745)
    for i in range(9):
      e.cuboid(((i - 4) * 0.224, 3.185, 0.524), (0.036, 0.077, 0.931), 0x477461)
      e.cuboid(((i - 4) * 0.224, 2.969, 0.917), (0.09, 0.091, 0.131), 0x27413A)
    f.cuboid((0, 2.952, 0.664), (1.18, 0.055, 0.12), cream)
  else:
    for j, c in enumerate((0x2F3334, 0xA68453, 0x252E34)):
      e.cuboid((0, 2.936 + j * 0.063, 0.739), (2.42 + j * 0.17, 0.06, 1.463 + j * 0.047), c)
    for x in (-1, 1):
      e.rod((x * 0.97, 3.717, 0.06), (x * 1.017, 3.056, 1.491), 0.024, 0.021, metal, 6)
    for j in range(4):
      x = (j - 1.5) * 0.58
      e.cuboid((x, 2.898, 1.31), (0.37, 0.061, 0.22), black)
      f.cuboid((x, 2.856, 1.31), (0.294, 0.031, 0.134), 0xFFF0CA)
  return e, f


def sign(old):
  e, f = Part('Sign'), Part('Face')
  e.rod((0, 5.8, 0.006), (0, 5.8, 1.99), 0.055, 0.047, metal, 7, caps=True)
  e.rod((0, 6.53, 0.037), (0, 5.8, 1.32), 0.032, 0.032, black, 6)
  e.cuboid((0, 6.19, 0.062), (0.23, 0.944, 0.086), metal)
  for z in (0.59, 1.53):
    e.rod((0, 5.49, z), (0, 5.82, z), 0.02, 0.02, brass, 6)
  if old:
    e.rod((-0.083, 5.01, 1.09), (0.083, 5.01, 1.09), 0.713, 0.713, metal, 18, caps=True)
    for s in (-1, 1):
      e.rod((s * 0.088, 5.01, 1.09), (s * 0.114, 5.01, 1.09), 0.655, 0.655, brass, 18, caps=True)
      e.rod((s * 0.114, 5.01, 1.09), (s * 0.122, 5.01, 1.09), 0.601, 0.601, 0x183C42, 18, caps=True)
      for j in range(8):
        a = j * tau / 8
        p = (s * 0.129, 5.01, 1.09)
        b = (s * 0.129, 5.01 + 0.47 * cos(a), 1.09 + 0.47 * sin(a))
        c = (s * 0.129, 5.01 + 0.21 * cos(a + 0.41), 1.09 + 0.21 * sin(a + 0.41))
        d = (s * 0.129, 5.01 + 0.21 * cos(a - 0.41), 1.09 + 0.21 * sin(a - 0.41))
        f.plate(p, c, b, d, 0xFBD88E)
  else:
    e.cuboid((0, 5, 1.09), (0.237, 1.31, 1.09), 0x24343D)
    e.cuboid((0, 5, 1.09), (0.255, 1.24, 0.992), 0x9F8452)
    e.cuboid((0, 5, 1.09), (0.263, 1.16, 0.94), 0x19302E)
    for y in (-1, 0, 1):
      f.cuboid((0, 5 + y * 0.213, 1.09), (0.275, 0.082, 0.664 - abs(y) * 0.25), cream)
  return e, f


def planter(old):
  b = Part('Basket')
  r = Random(580 if old else 18)
  if old:
    b.cuboid((0, 4.716, 0.361), (1.94, 0.264, 0.65), 0x8D472B)
    b.cuboid((0, 4.884, 0.352), (2.08, 0.103, 0.691), 0x9E6543)
    for i in range(44):
      x, z = r.uniform(-0.95, 0.95), r.uniform(0.13, 0.71)
      y = 4.9 + r.uniform(-0.06, 0.37)
      c = r.choice((0x66732F, 0x48844A, 0x2E6132, 0x798F42))
      for d in (-1, 1):
        b.face(
          [(x - 0.051, 4.84, z), (x + 0.07, 4.88, z + 0.08), (x + 0.18 * d, y + 0.074, z + 0.1)],
          c,
          shade=[0.48, 0.7, 1.06],
        )
      if r.random() < 0.4:
        b.rod(
          (x, y, z),
          (x, y + 0.073, z + 0.06),
          0.052,
          0.073,
          r.choice((0xFDD68A, 0xB63141, 0xFECDAB)),
          5,
          caps=True,
        )
  else:
    for i in range(6):
      b.cuboid(((i - 2.5) * 0.293, 4.854, 0.428), (0.167, 0.354, 0.772), 0xBEB7A3)
    b.cuboid((0, 5.081, 0.421), (2.11, 0.141, 0.86), 0xE2D2AD)
  return b


def strap(old):
  p = Part('Travel')
  # Attach to the existing satchel, leaving the animated wrist clear.
  for s in (-1, 1):
    x = 0.202 + 0.103 * s
    p.cuboid((x, 0.901, 0.225), (0.012, 0.173, 0.017), 0xA77B54)
    p.cuboid((x, 0.959, 0.244), (0.017, 0.078, 0.012), 0xBF8C54)
  p.cuboid((0.202, 0.918, 0.246), (0.043, 0.044, 0.007), 0xC58E4A)
  p.cuboid((0.202, 0.918, 0.251), (0.014, 0.015, 0.007), 0x8D573A)
  for i in range(11):
    p.rod((0.112 + i * 0.017, 0.94, 0.244), (0.118 + i * 0.017, 0.94, 0.244), 0.0014, 0.0014, 0xF7DFAC, 4)
  p.rod((0.203, 1.04, 0.159), (-0.155, 1.449, 0.11), 0.016, 0.012, brass, 7)
  if old:
    for i in range(4):
      p.cuboid((0.261, 0.847 + i * 0.012, 0.222), (0.041, 0.005, 0.011), 0xECDCA3)
  else:
    p.cuboid((0.261, 0.854, 0.221), (0.052, 0.086, 0.016), 0x1D5960)
    p.cuboid((0.261, 0.859, 0.232), (0.043, 0.058, 0.009), 0xF1E1BD)
  return p


def frieze(old):
  p = Part('Iron')
  if old:
    for x in (-1.24, 1.24):
      p.rod((x, 4.67, 0.21), (x, 6.77, 0.23), 0.073, 0.069, black, 7)
      p.rod((x, 5.36, 0.2), (x, 5.36, 1.63), 0.055, 0.044, metal, 7)
      p.rod((x, 5.36, 1.55), (x, 4.71, 0.22), 0.049, 0.065, black, 6)
    for j in range(7):
      p.cuboid((0, 5.43, 0.39 + j * 0.191), (2.86, 0.124, 0.183), 0x342D27)
    for i in range(16):
      p.cuboid(((i - 7.5) * 0.17, 6.02, 1.53), (0.038, 1.13, 0.043), metal)
    for y in (5.63, 6.42, 6.58):
      p.cuboid((0, y, 1.53), (2.78, 0.046, 0.057), metal)
    for s in [-1, 1]:
      for j in range(5):
        p.cuboid((s * 1.369, 6.031, 0.239 + j * 0.265), (0.037, 1.13, 0.044), metal)
      p.cuboid((s * 1.369, 6.58, 0.806), (0.057, 0.046, 1.447), metal)
  else:
    for i in range(8):
      p.cuboid(((i - 3.5) * 0.315, 6.482, 0.34), (0.079, 3.69, 0.646), 0xACB4B4)
    for j in range(5):
      p.cuboid((0, 5.322 + 0.287 * j, 0.07), (2.56, 0.16, 0.106), 0x424442)
  return p


def parts(method):
  if method not in ('gaslight', 'gallery'):
    raise ValueError(method)
  copper = method == 'gaslight'
  for i, t in enumerate(
    (*threshold(copper), escape(), planter(copper), frieze(copper), *sign(copper), strap(copper))
  ):
    yield t, ((i % 4) * 6, 0, i // 4 * 7)
