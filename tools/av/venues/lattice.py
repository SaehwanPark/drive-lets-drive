"""Study of silhouettes. Arched outriggers, a raised roof and split trusses."""

from forms import Part
from math import sin, cos, tau


def steel():
  p = Part('Stay')
  # Long upper braces and tension wires meet at the tipped crown.
  for x, h in ((0.27, 2.94), (0.36, 3.32), (0.47, 3.68)):
    p.rod((x, h, 0), (x, h, 3), 0.016, 0.016, 0x9DABB4, 5)
  p.rod((0.31, -0.22, 0.17), (0.27, 2.94, 0.17), 0.082, 0.059, 0x849397, 6)
  p.rod((0.27, 2.94, 0.17), (0.47, 3.72, 0.17), 0.062, 0.048, 0x93A6AC, 6, caps=True)
  p.rod((0.74, 0.48, 0.17), (0.27, 2.86, 0.17), 0.049, 0.045, 0x667881, 5)
  for h in [1.4, 2.35, 2.85]:
    p.cuboid((0.26, h, 0.17), (0.16, 0.091, 0.16), 0x485762)
  return p


def wood():
  p = Part('Cap')
  for x, y in [(0.13, 1.19), (0.26, 1.216)]:
    p.cuboid((x, y, 1.5), (0.126, 0.087, 3), 0xB29565)
  for z in [0.41, 2.59]:
    p.rod((0.22, 0.18, z), (0.08, 1.251, z), 0.089, 0.074, 0x836044, 7, caps=True)
    p.cuboid((0.077, 1.22, z), (0.101, 0.18, 0.091), 0x453832)
    p.rod((0.057, 1.22, z), (0.013, 1.22, z), 0.028, 0.028, 0xD4B993, 6, caps=True)
  p.rod((0.52, 0.14, 0.46), (0.25, 1.17, 2.55), 0.053, 0.041, 0x453A22, 5)
  return p


def lookout(study=True):
  p = Part('Shelter')
  for x in [1.37, 3.84]:
    for z in [-1.41, 1.41]:
      p.cuboid((x, 1.7, z), (0.17, 8.45, 0.19), 0x49382A)
      p.rod((x, 2.28, z), (x, 4.87, -z), 0.081, 0.081, 0x71604B, 5)
  p.cuboid((2.61, 2.37, 0), (2.9, 0.26, 3.43), 0x50483C)
  p.cuboid((2.61, 3.02, 0), (2.61, 1.32, 3.08), 0x294A42)
  for i in range(14):
    p.cuboid((1.278, 3.04, -1.415 + i * 0.219), (0.075, 1.29, 0.201), 0x326452, 0.82 + 0.23 * sin(i * 1.28))
  p.cuboid((2.64, 3.72, 0), (2.91, 0.14, 3.21), 0xFAE0A5)
  for sign in [-1, 1]:
    p.plate((0.87, 5.57, 1.9 * sign), (4.34, 5.57, 1.9 * sign), (4.34, 6.42, 0), (0.87, 6.42, 0), 0x6B4836)
    p.cuboid((2.6, 5.51, 1.9 * sign), (3.56, 0.22, 0.125), 0x513B2B)
    p.face([(1.28, 5.46, 0), (1.28, 5.46, 1.85 * sign), (1.28, 6.27, 0)], 0xC99961)
  if not study:
    return p
  for z in (-1.23, 0.84):
    p.cuboid((1.13, 4.145, z), (0.49, 0.863, 0.442), 0xE65618)
    p.rod((1.13, 4.57, z), (1.13, 4.89, z), 0.142, 0.14, 0xE7C89C, 8, caps=True)
    p.cuboid((1.11, 4.887, z), (0.36, 0.121, 0.373), 0xF9EDE4)
    p.cuboid((1.13, 4.21, z), (0.502, 0.1, 0.446), 0xFFE069)
  return p


def sheaf():
  p = Part('Truss')
  for i in range(42):
    a = i * tau / 42
    p.rod(
      (cos(a) * 0.73, -0.27, sin(a) * 0.73),
      (cos(a) * 0.13, 1.8 + 0.18 * sin(i), sin(a) * 0.13),
      0.14,
      0.046,
      0xCBA955,
      4,
      0.78 + 0.22 * cos(2.2 * i),
    )
  for y, r in ((1.26, 0.39), (1.51, 0.306)):
    for i in range(12):
      a = i * tau / 12
      p.rod(
        (r * cos(a), y, r * sin(a)),
        (r * cos(a + tau / 12), y, r * sin(a + tau / 12)),
        0.036,
        0.036,
        0x695431,
        5,
      )
  return p
