"""Finishing studies for the timber observation post and nearest trees."""

from forms import Part
from math import sin, cos, tau
from random import Random
from lattice import lookout


def marshal(p, x, z, side):
  def rod(a, b, r, s, tint, n=9):
    def at(t):
      return x + t[0], t[1], z + side * t[2]

    p.rod(at(a), at(b), r, s, tint, n, caps=True)

  jacket = 0xE65916 if side > 0 else 0xF6811E
  rod((0.03, 3.49, 0), (-0.118, 3.92, 0), 0.146, 0.199, jacket)
  rod((-0.118, 3.92, 0), (-0.11, 4.005, 0), 0.199, 0.124, 0xD34411)
  rod((-0.052, 3.753, 0), (-0.075, 3.81, 0), 0.191, 0.196, 0xEAD8A6)
  rod((-0.13, 3.98, 0), (-0.203, 4.096, 0), 0.084, 0.079, 0x723F29)
  for k in [-1, 1]:
    shoulder = (-0.124, 3.932, 0.185 * k)
    elbow = (-0.264, 3.806, k * 0.261)
    hand = (-0.504, 3.814, k * 0.134)
    rod(shoulder, elbow, 0.094, 0.072, 0xE06922)
    rod(elbow, hand, 0.076, 0.055, jacket)
    rod(hand, (-0.585, 3.79, k * 0.099), 0.066, 0.052, 0xB5774E)
  rod((-0.181, 4.031, 0), (-0.18, 4.133, 0), 0.082, 0.116, 0xBD7E4E)
  rod((-0.18, 4.133, 0), (-0.167, 4.226, 0), 0.116, 0.109, 0xE4A875)
  rod((-0.18, 4.133, 0), (-0.174, 4.17, 0), 0.119, 0.124, 0x272636)
  rod((-0.169, 4.202, 0), (-0.143, 4.299, 0), 0.139, 0.082, 0xF4F3E7)
  p.cuboid((x - 0.282, 4.21, z), (0.22, 0.022, 0.212), 0xEEE7CF)


def post(method):
  p = lookout(False)
  if method == 'witness':
    for i in range(16):
      z = i * 0.226 - 1.71
      p.cuboid((1.296, 5.46 - abs(z) * 0.044, z), (0.142, 0.15, 0.107), 0x6D4B37)
    for sign in [-1, 1]:
      marshal(p, 1.56, sign * 0.74, sign)
      for i in range(9):
        x = 0.93 + i * 0.408
        p.rod((x, 6.413, 0), (x, 5.61, 1.9 * sign), 0.044, 0.036, 0x825340, 6)
    for i in range(4):
      p.cuboid((1.287, 4.72, i * 0.88 - 1.32), (0.08, 2.1, 0.085), 0x38352A)
    for k in range(8):
      p.cuboid((1.208, 2.54 + k * 0.137, 0), (0.061, 0.09, 3.12), 0x315C45, 0.78 + 0.15 * cos(3 * k))
  else:
    for i in range(4):
      p.cuboid(
        (1.275, 4.738, i * 0.761 - 1.14), (0.093, 1.416, 0.67), 0x334D55, 0.98 + 0.42 * sin(2.33 * i)
      )
      p.cuboid((1.211, 5.194, i * 0.761 - 1.14), (0.05, 0.35, 0.68), 0x607A84)
    p.cuboid((1.241, 3.812, 0), (0.291, 0.218, 3.22), 0x674535)
    p.cuboid((1.251, 5.438, 0), (0.182, 0.101, 3.42), 0xBAA575)
  return p


def orchard(method):
  p, l = Part('Bole'), Part('Leaf')
  r = Random(51)
  bark = 0x5E4936
  p.rod((0, -3, 0), (0, 3.82, 0), 0.31, 0.16, bark, 8)
  for i in range(11):
    a = i * 2.399
    h = r.uniform(2.42, 3.59)
    height = 1.83 + 0.27 * i
    reach = r.uniform(1.47, 2.61) if i < 7 else r.uniform(0.4, 1.12)
    x, z = cos(a) * reach, sin(a) * reach
    p.rod((0, h, 0), (x * 0.63, h + height * 0.49, z * 0.63), 0.117, 0.08, bark)
    p.rod((x * 0.63, h + height * 0.49, z * 0.63), (x, h + height, z), 0.08, 0.031, bark)
    for j in range(17):
      theta = j * tau / 17 + a
      dx, dz = cos(theta), sin(theta)
      v = h + height + r.uniform(-0.28, 0.55)
      if method == 'witness':
        w = r.uniform(1.86, 3.2)
        tip = (x + dx * 1.91, v + 0.15 + 0.11 * j, z + dz * 1.91)
        k = 0.74 + max(0, tip[1] - 5) * 0.26
        color = r.choice((0xE4D982, 0xE4E7A7, 0xE4E492, 0xDBECAC))
      else:
        w = r.uniform(1.3, 2.12)
        tip = (x + dx * 1.58, v + r.uniform(0.4, 1.18), z + dz * 1.58)
        color = 0xF9E296 if j > 11 else 0xCBDA92
        k = 1.18
      l.spray((x - 0.17 * dx, v - 0.91, z - 0.17 * dz), tip, w, color, r.uniform(-1.31, 1.26), k)
  return p, l
