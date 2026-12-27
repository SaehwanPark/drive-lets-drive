"""Racing precinct and anatomically jointed spectators. All landmarks are original designs."""

from forms import Part
from math import sin, cos, pi

names = 'Pavilion Shed Screen Fence Tower Coat0 Coat1 Coat2 Fan0 Fan1 Fan2'.split()


def onlooker(index):
  # Sit at the tread, facing -X. A high collar catches the chin, under
  # the brim. Each arm has a distinct elbow and shoulder line.
  body = Part('Fan' + str(index))
  coat = Part('Coat' + str(index))
  skin = (0xBB8764, 0xE4B388, 0x89583E)[index]
  denim = (0x223549, 0x433934, 0x22232F)[index]
  hair = (0x331E1A, 0x796049, 0x231E20)[index]
  head = (-0.11, 0.93, 0)
  pose = [((-0.26, 0.56), (-0.43, 0.49)), ((-0.21, 0.87), (-0.1, 1.21)), ((-0.29, 0.68), (-0.24, 0.89))][
    index
  ]
  body.rod((-0.02, 0.69, 0), head, 0.078, 0.082, skin, 7)
  for k in range(5):

    def latitude(i):
      a = -1.44 + 2.88 * i / 5
      return (-0.11, 0.927 + 0.137 * sin(a), 0), 0.108 * cos(a)

    a, w = latitude(k)
    b, v = latitude(k + 1)
    body.rod(a, b, w, v, hair if k == 4 else skin, 8, caps=k == 4)
  body.rod((-0.123, 0.954, 0), (-0.119, 0.985, 0), 0.114, 0.11, 0x212533, 9)
  if index != 1:
    coat.rod((-0.107, 1.01, 0), (-0.1, 1.097, 0), 0.133, 0.076, 0xF8FAF6, 10, caps=True)
    coat.cuboid((-0.217, 1.011, 0), (0.206, 0.019, 0.223), 0xD1DCDF)
  else:
    body.rod((-0.02, 0.99, 0), (0.008, 0.714, 0), 0.085, 0.064, hair, 6)
  coat.rod((0.031, 0.29, 0), (-0.037, 0.681, 0), 0.157, 0.188, 0xFBFCFC, 9)
  coat.rod((-0.037, 0.681, 0), (-0.04, 0.78, 0), 0.189, 0.101, 0xEBF4FF, 9, caps=True)
  coat.rod((0, 0.356, 0), (0.024, 0.332, 0), 0.177, 0.179, 0x8E979C, 9)
  for side in (-1, 1):
    shoulder = (-0.041, 0.675, 0.18 * side)
    elbow = (*pose[0], side * 0.242)
    hand = (*pose[1], side * 0.184)
    if index == 1 and side > 0:
      elbow = (-0.232, 0.47, 0.21)
      hand = (-0.389, 0.393, 0.112)
    coat.rod(shoulder, elbow, 0.09, 0.066, 0xFFFFFF, 6, caps=True)
    body.rod(elbow, hand, 0.065, 0.043, skin, 6, caps=True)
    body.rod(hand, (hand[0] - 0.041, hand[1] + 0.048, hand[2]), 0.05, 0.043, skin, 5, caps=True)
    knee = (-0.33, 0.315, 0.13 * side)
    ankle = (-0.38, 0.071, 0.14 * side)
    body.rod((0.07, 0.311, 0.091 * side), knee, 0.106, 0.082, denim, 7, caps=True)
    body.rod(knee, ankle, 0.088, 0.059, denim, 6)
    body.cuboid((-0.404, 0.057, 0.14 * side), (0.234, 0.092, 0.135), 0xE1E2D8)
  if index == 2:
    body.rod((-0.225, 0.945, 0), (-0.396, 0.945, 0), 0.082, 0.081, 0x252526, 8, caps=True)
    body.cuboid((-0.25, 0.947, 0), (0.07, 0.118, 0.251), 0x36393F)
  return body, coat


def wire(wing):
  f = Part('Fence')
  base = 0x545962 if wing else 0x768B9C
  f.cuboid((0.234, 2.83, 0), (0.114, 5.91, 0.126), base)
  f.rod((0.241, 5.3, 0), (0.83, 6.26, 0), 0.074, 0.074, base, 7)
  for h in [5.42, 5.86, 6.18]:
    f.rod(
      (0.26 + (h - 5.39) * 0.6, h, -3.21), (0.26 + (h - 5.39) * 0.6, h, 3.21), 0.021, 0.021, 0xD6DCE0, 5
    )
  for h in [1.32, 3, 4.72]:
    f.cuboid((0.187, h, 0), (0.188, 0.27, 0.236), 0xA3A7A9)
    for d in [-0.085, 0.085]:
      f.rod((0.065, h + d, 0), (0.163, h + d, 0), 0.042, 0.042, 0x565C60, 6, caps=True)
  return f


def signal(wing):
  t = Part('Tower')
  dark = 0x0F202C
  shell = 0xBBBFC1
  tint = 0xCC3728 if wing else 0x167494
  t.cuboid((-33, 17.38, 0), (5.12, 15.73, 7.32), dark)
  for sign in [-1, 1]:
    t.cuboid((-30.81, 17.28, sign * 3.76), (2.45, 15.72, 0.52), shell)
    t.cuboid((-29.52, 17.29, sign * 3.76), (0.24, 15.71, 0.245), tint)
  t.cuboid((-30.39, 18.91, 0), (0.72, 11.67, 6.82), 0x1E303B)
  # Lattice clock, rendered as four fixed, differently shaded vanes.
  for face in [-1, 1]:
    for i in range(9):
      t.cuboid((-32.81, 11.58 + i * 1.45, face * 3.79), (3.48, 0.33, 0.12), 0x697C88)
    t.rod((-33, 24, face * 3.79), (-33, 29, face * 3.79), 0.112, 0.064, shell)
  for i in range(24):
    a = i * pi / 12
    t.cuboid(
      (-29.924, 21 + 2.51 * sin(a), 2.51 * cos(a)), (0.17, 0.32 if i % 3 == 0 else 0.16, 0.17), 0xF4EAC7
    )
  t.rod((-29.72, 21, 0), (-29.72, 22.18, 1.51), 0.09, 0.091, 0xEF3C24)
  t.rod((-29.72, 21, 0), (-29.72, 20.34, -1.13), 0.139, 0.14, 0xFCF3E3)
  for k in range(6):
    t.cuboid((-29.88, 14.24 + k * 0.58, 0), (0.35, 0.33, 6.34), tint if k == 4 else shell)
  t.cuboid((-32.84, 25.26, 0), (7.34, 0.77, 10.06), dark)
  t.cuboid((-32.84, 25.7, 0), (7.49, 0.27, 10.14), shell)
  return t


def parts(method):
  import spaceframe, foil

  assert method in ('frame', 'foil')
  wing = method == 'foil'
  for item in (foil if wing else spaceframe).build():
    yield item, (0, 0, 0)
  yield signal(wing), (0, 0, 13)
  yield wire(wing), (0, 0, 9)
  for i in range(3):
    for layer in onlooker(i):
      yield layer, (i * 1.25, 0, 15)
