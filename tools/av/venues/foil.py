"""Folded sun shades and wind-deflecting fascia on a curved section."""

from forms import Part
from math import sin, cos, pi


def build():
  shed = Part('Shed')
  pit = Part('Pavilion')
  stripe = Part('Screen')

  def arc(t, z):
    return (20.47 - 4.8 * t, 14.8 - 1.69 * t**2 + 0.37 * sin(pi * t), z)

  for i in range(12):
    a = i / 12
    b = (i + 1) / 12
    outer = stripe if i in [8, 9, 10] else shed
    tone = 0xD8DEE2 if i not in [4, 11] else 0x46566B
    outer.plate(arc(a, -3.22), arc(b, -3.22), arc(b, 3.22), arc(a, 3.22), tone)
  for z in [-3.1, 0, 3.1]:
    for k in range(3):
      shed.rod(arc(k / 3, z), arc((k + 1) / 3, z), 0.07, 0.07, 0x374958, 6)
    peak = (26, 19.81, z)
    if z:
      shed.rod((26, 14.36, z), peak, 0.21, 0.068, 0xA5A39F)
      shed.rod(peak, arc(0.84, z), 0.043, 0.041, 0x576171)
      shed.rod(peak, (32, 14.36, z), 0.038, 0.038, 0x635D51)
    shed.rod((15.68, 13.13, z), (21, 13.63, z), 0.14, 0.11, 0x87909B)
    pit.rod((-27.43, 6.33, z), (-27.01, 9.92, z), 0.067, 0.067, 0xF2EDD7)
    pit.rod((-27.53, 6.31, z), (-30.1, 4.46, z), 0.129, 0.127, 0x7C8492)
  shed.cuboid((15.74, 13.17, 0), (0.235, 0.27, 6.45), 0x333F4C)
  stripe.cuboid((16.25, 12.95, 0), (0.93, 0.51, 6.45), 0xFFFCF7)
  # Multi-storey bowed observation windows with overhead baffles.
  for j in range(6):
    z = j - 3

    def window(z, h):
      return (-27.72 + 0.53 * cos(z * 0.49) + 0.19 * (h - 6), h, z)

    pit.plate(
      window(z, 6.14),
      window(z + 1, 6.14),
      window(z + 1, 9.94),
      window(z, 9.94),
      0x386379 if j % 3 else 0x48778F,
    )
    pit.rod(window(z, 6.11), window(z, 10.11), 0.077, 0.067, 0x283342, 5)
    for h in [6.72, 8.84, 9.84]:
      pit.rod(window(z, h), window(z + 1, h), 0.079, 0.079, 0x93A9AF, 5)
  for side in (-1, 1):
    pit.plate(
      (-30, 6.14, side * 3), window(side * 3, 6.14), window(side * 3, 9.95), (-30, 9.95, side * 3), 0x294157
    )
  for k in range(5):
    pit.cuboid((-26.91, 5.18 + 0.18 * k, 0), (1.81 - 0.19 * k, 0.094, 6.41), 0x57656E)
  pit.cuboid((-28.86, 6.04, 0), (4.18, 0.24, 6.47), 0x272F3C)
  stripe.cuboid((-26.64, 6.06, 0), (0.44, 0.393, 6.48), 0xE8D8D4)
  pit.cuboid((-27.99, 10.18, 0), (4.81, 0.5, 6.51), 0xAABBC8)
  stripe.cuboid((-25.56, 10.35, 0), (0.17, 0.476, 6.49), 0xFFF9F8)
  return pit, shed, stripe
