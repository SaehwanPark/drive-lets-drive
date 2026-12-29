"""Third Street hardware and joinery, in metres, facing out along positive Z."""

from math import cos, pi, sin, tau

from forms import Part

blue = 0x364348
iron = 0x292E30
sun = 0x60615A
bronze = 0x9A784C
chalk = 0xDCCEB2
warm = 0xB6A78E


def landing():
  p = Part('Landing')
  grille = Part('Hatch')
  depth = 1.734
  for z in [0.053, 1.086, 1.681]:
    p.cuboid((0, -0.087, z), (4.09, 0.147, 0.083), blue)
  for i in range(26):
    x = (i - 12.5) * 0.157
    # Continuous outside walkway and a stairwell on each upper landing.
    if -0.63 < x < 1.45:
      p.cuboid((x, -0.032, 1.375), (0.107, 0.069, 0.67), sun)
      grille.cuboid((x, -0.032, 0.542), (0.107, 0.069, 0.981), sun)
    else:
      p.cuboid((x, -0.032, 0.87), (0.107, 0.069, 1.69), sun)
  for s in [-1, 1]:
    x = s * 1.947
    p.cuboid((x, -0.09, 0.867), (0.115, 0.156, depth), iron)
    p.rod((x, -1.14, 0), (x, -0.13, 1.294), 0.049, 0.046, blue, 6)
    p.cuboid((x, -0.644, 0.058), (0.19, 1.384, 0.114), iron)
    for z in [0.078, 0.306, 0.518, 0.741, 0.968, 1.19, 1.435]:
      p.rod((x, 0, z), (x, 0.968, z), 0.022, 0.019, iron, 5)
    for y in [0.469, 0.96]:
      p.rod((x, y, 0), (x, y, 1.694), 0.033, 0.032, sun, 6)
  for i in range(19):
    x = (i - 9) * 0.216
    p.rod((x, -0.05, 1.681), (x, 0.964, 1.681), 0.02, 0.017, blue, 5)
  for y in [0.081, 0.467, 0.969]:
    p.rod((-1.98, y, 1.681), (1.98, y, 1.681), 0.031, 0.031, sun, 6, caps=True)
  for x in [-1.94, -0.647, 0.647, 1.94]:
    p.rod((x, -0.126, 1.681), (x, 0.966, 1.681), 0.045, 0.039, iron, 6)
    p.rod((x, 0.968, 1.681), (x, 1.036, 1.681), 0.08, 0.045, bronze, 8, caps=True)
  return [p, grille]


def flight():
  p = Part('Flight')
  for z in [0.162, 0.924]:
    p.rod((-1.52, -0.055, z), (1.52, 3.79, z), 0.085, 0.085, blue, 5)
    p.rod((-1.52, 0.847, z), (1.52, 4.668, z), 0.034, 0.034, iron, 6)
    p.rod((-1.52, 0.881, z), (1.52, 4.704, z), 0.016, 0.016, sun, 5)
  for i in range(1, 16):
    x = (i - 8) * 0.19
    y = i * 0.2375
    p.cuboid((x, y, 0.541), (0.216, 0.044, 0.761), sun)
    p.cuboid((x - 0.089, y - 0.024, 0.541), (0.031, 0.049, 0.812), iron)
    if i % 2:
      for z in [0.162, 0.924]:
        p.rod((x, y - 0.047, z), (x, y + 0.87, z), 0.023, 0.023, iron, 5)
  return [p]


def crescent(p, x, y, z, r, outer, d, color, angle=pi, span=0, segments=18):
  def point(a, size, depth):
    return (x + cos(a) * size, y + sin(a) * size, depth)

  for i in range(segments):
    a = span + (angle * i) / segments
    b = a + angle / segments
    u, v, w, h = point(a, r, d), point(a, outer, d), point(b, outer, d), point(b, r, d)
    p.plate(u, v, w, h, color)
    p.plate(h, point(b, r, z), point(a, r, z), u, color, 0.59)
    p.plate(v, point(a, outer, z), point(b, outer, z), w, color, 0.83)


def granite():
  # Two-and-a-quarter metre pitch. Recessed crown between continuous piers.
  p = Part('Granite')
  for r, s, d, t in [
    (0.663, 1.018, 0.138, 0x847967),
    (0.704, 0.994, 0.211, warm),
    (0.731, 0.802, 0.264, chalk),
    (0.948, 1.03, 0.241, 0xCAB89B),
  ]:
    crescent(p, 0, 0, -0.01, r, s, d, t)
  for j in range(9):
    crescent(
      p,
      0,
      0,
      0.208,
      0.809,
      0.936,
      0.236,
      0xCDBC9F if j % 2 else 0xB9A78A,
      pi / 9 - 0.013,
      j * pi / 9 + 0.006,
      3,
    )
  for s in [-1, 1]:
    p.cuboid((s * 0.905, -0.088, 0.125), (0.374, 0.171, 0.269), chalk)
    p.cuboid((s * 0.936, -0.188, 0.139), (0.286, 0.052, 0.259), warm)
  p.cuboid((0, 0.96, 0.177), (0.206, 0.296, 0.285), chalk)
  return [p]


def corbel():
  p = Part('Corbel')
  p.cuboid((0, -0.453, 0.227), (0.267, 0.817, 0.461), warm)
  for y, w, d in [
    (0, 0.58, 0.907),
    (-0.135, 0.49, 0.839),
    (-0.249, 0.44, 0.764),
    (-0.768, 0.381, 0.502),
  ]:
    p.cuboid((0, y, 0.5 * d - 0.009), (w, 0.163, d), chalk if y == 0 else 0xC5B599)
  for i in range(9):
    a = i * pi / 16
    p.cuboid((0, -0.764 + 0.436 * sin(a), 0.805 - 0.43 * cos(a)), (0.366, 0.118, 0.119), warm)
  for y, z, r in [(-0.348, 0.706, 0.176), (-0.701, 0.418, 0.114)]:
    p.rod((-0.211, y, z), (0.211, y, z), r, r, chalk, 14, caps=True)
    for s in [-1, 1]:
      p.rod((s * 0.208, y, z), (s * 0.244, y, z), r * 0.682, r * 0.49, 0x947E62, 12, caps=True)
  return [p]


def blinds():
  p = Part('Shutter')
  # One painted wood leaf, tilted a few degrees off the wall.
  for side in [-1, 1]:
    p.cuboid((side * 0.178, 0, 0.114), (0.062, 2.355, 0.102), 0x345041)
    p.cuboid((side * 0.174, 0, 0.168), (0.021, 2.351, 0.012), 0x506353)
  for y in [-1.121, 0.105, 1.119]:
    p.cuboid((0, y, 0.118), (0.306, 0.109, 0.099), 0x2F473D)
  for i in range(23):
    if i == 12:
      continue
    y = -1.036 + i * 0.092
    p.plate(
      (-0.149, y - 0.045, 0.16),
      (0.149, y - 0.045, 0.16),
      (0.149, y + 0.058, 0.079),
      (-0.149, y + 0.058, 0.079),
      0x4C6855,
      [0.77, 0.77, 0.38, 0.38],
    )
  for y in [-0.84, 0.84]:
    p.cuboid((0.062, y, 0.181), (0.298, 0.058, 0.031), iron)
    p.rod((0.206, y - 0.081, 0.184), (0.206, y + 0.081, 0.184), 0.03, 0.03, bronze, 6, caps=True)
  return [p]


def lantern():
  p = Part('Lamp')
  flame = Part('Wick')
  p.cuboid((0, 0.383, 0.048), (0.191, 0.762, 0.119), iron)
  p.rod((0, 0.72, 0.08), (0, 0.72, 1.022), 0.043, 0.033, blue, 7, caps=True)
  p.rod((0, 0.21, 0.079), (0, 0.715, 0.695), 0.025, 0.035, sun, 6)
  p.rod((0, 0.49, 0.79), (0, 0.719, 0.79), 0.024, 0.024, bronze, 7)
  for a, b, r, s, t in [
    (0.328, 0.539, 0.38, 0.063, blue),
    (0.299, 0.344, 0.392, 0.405, bronze),
    (-0.314, -0.241, 0.224, 0.263, blue),
    (-0.401, -0.308, 0.033, 0.222, iron),
  ]:
    p.rod((0, a, 0.79), (0, b, 0.79), r, s, t, 6, caps=True)
  flame.rod((0, -0.24, 0.79), (0, 0.3, 0.79), 0.201, 0.288, 0xFFC27A, 6, shade=1.59, caps=True)
  for i in range(6):
    a = i * tau / 6
    p.rod(
      (cos(a) * 0.252, -0.255, 0.79 + sin(a) * 0.252),
      (cos(a) * 0.353, 0.321, 0.79 + sin(a) * 0.353),
      0.025,
      0.033,
      iron,
      6,
    )
  return [p, flame]


def components():
  return [landing(), flight(), granite(), corbel(), blinds(), lantern()]


def exhibit(place):
  place('Landing Hatch', -2.23, 1.29)
  place('Flight', -2.23, 1.29)
  place('Landing', -2.23, 5.09)
  for x in (1.45, 3.7):
    place('Granite', x, 3.81)
    place('Shutter', x - 0.851, 2.237)
    place('Shutter', x + 0.851, 2.237)
  for x in (0.325, 2.575, 4.825):
    place('Corbel', x, 5.895)
  place('Lamp Wick', -4.93, 3.27)
  place('Lamp Wick', 2.575, 0.698)
  return (8.87, -15.62, 6.86), (0, -0.633, 3.197)
