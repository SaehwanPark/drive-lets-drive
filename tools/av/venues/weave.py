"""Detail-led study. Ribbed metal, squared timber with lap plates, timber shelter."""

from forms import Part
from math import cos, sin


def steel():
  p = Part('Stay')
  for y in (1.83, 2.63):
    p.rod((0.19, y, 0), (0.19, y, 3), 0.022, 0.022, 0x96A19D, 6)
  for z in [0.13, 1.63]:
    p.cuboid((0.234, 1.48, z), (0.135, 2.96, 0.132), 0x7E8985)
    p.cuboid((0.168, 1.86, z), (0.031, 2, 0.056), 0x465354)
    p.cuboid((0.23, 2.97, z), (0.185, 0.086, 0.165), 0xE5E0D1)
    for y in (1.24, 1.86, 2.64):
      p.cuboid((0.13, y, z), (0.091, 0.114, 0.186), 0x506168)
      p.rod((0.073, y, z), (0.11, y, z), 0.042, 0.043, 0xE2D8B4, 6, caps=True)
  for z in [0.14, 2.99]:
    p.rod((0.285, 1.15, 1.63), (0.285, 2.64, z), 0.018, 0.013, 0x808D88, 5)
  return p


def wood():
  p = Part('Cap')
  p.rod((0.16, 1.233, 0), (0.16, 1.26, 3), 0.109, 0.136, 0x815434, 9, caps=True)
  for z in [0.66, 2.76]:
    p.cuboid((0.29, 0.53, z), (0.35, 1.8, 0.312), 0x684A31)
    p.cuboid((0.123, 1.244, z), (0.215, 0.257, 0.163), 0x473E3A)
    for y in [1.203, 1.293]:
      p.rod((0.016, y, z), (0.006, y, z), 0.022, 0.022, 0xBCA585, 6, caps=True)
    p.cuboid((0.29, 1.434, z), (0.35, 0.032, 0.312), 0xC19068)
  return p


def lookout():
  p = Part('Shelter')
  p.cuboid((2.31, 0.66, 0), (2.56, 6, 2.76), 0x4A4940)
  for i in range(15):
    z = -1.266 + i * 0.18
    p.cuboid((0.94, 2.191, z), (0.183, 2.84, 0.17), 0x846045, 0.7 + 0.33 * sin(i * 1.2))
  for sign in [-1, 1]:
    for x in [1.021, 3.431]:
      p.cuboid((x, 4.24, 1.32 * sign), (0.20, 1.88, 0.19), 0x533C2F)
    for i in range(4):
      p.cuboid((2.32, 2.486 + i * 0.287, 1.41 * sign), (2.82, 0.248, 0.06), 0x653E2B)
    p.cuboid((2.34, 4.11, 1.34 * sign), (2.22, 1.05, 0.181), 0x26373E)
  for i in range(3):
    p.cuboid((1.031, 4.151, (i - 1) * 0.786), (0.12, 1.014, 0.71), 0x1E3E4D)
    p.cuboid((0.956, 4.45, (i - 1) * 0.786), (0.013, 0.26, 0.71), 0x49606B)
    p.cuboid((0.841, 4.14, i * 0.8 - 1.2), (0.116, 1.144, 0.076), 0xA88961)
  p.cuboid((2.32, 3.537, 0), (2.96, 0.16, 3.09), 0xD4B481)
  p.cuboid((2.32, 4.75, 0), (3.62, 0.22, 3.57), 0x362D23)
  for i in range(8):
    z = -1.57 + i * 0.45
    p.cuboid((2.3, 4.92, z), (3.65, 0.14, 0.436), 0x5A594D, 0.8 + 0.2 * cos(i))
  return p


def sheaf():
  p = Part('Truss')
  for x, y in [(0, 0.365), (0.073, 1.04), (-0.03, 1.69)]:
    p.cuboid((x, y - 0.15, 0), (1.061, 0.72, 1.54), 0xA37732)
    for i in range(46):
      a = i * 0.033 - 0.74
      p.rod(
        (x - 0.54, y - 0.45, a),
        (x - 0.57 + 0.029 * cos(i), y + 0.21, a + 0.062 * sin(i)),
        0.034,
        0.022,
        0xE3BD68,
        4,
        0.73 + 0.21 * sin(2.21 * i),
      )
    for z in [-0.53, 0.53]:
      p.cuboid((x, y - 0.15, z), (1.178, 0.78, 0.028), 0x4D4532)
  return p
