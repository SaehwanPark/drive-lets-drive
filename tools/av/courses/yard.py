"""Braking range. Inspection covers face up and the glazed lookout faces the course."""

from math import cos, sin, tau

from forms import Part

enamel = 0xE4E4D9
flange = 0x8B9392
web = 0x535E64
gasket = 0x262B30
safety = 0xDB4823
glass = 0x325462


def drain():
  # 1.2 m long paired cast-iron gratings in a recessed channel.
  p = Part('Flume')
  p.cuboid((0, -0.016, 0), (0.45, 0.046, 1.198), 0x88837B)
  p.cuboid((0, -0.012, 0), (0.37, 0.042, 1.19), 0x1F201F)
  for side in (-1, 1):
    p.cuboid((side * 0.171, 0, 0), (0.024, 0.032, 1.184), 0x78695A)
    for i in range(12):
      z = side * (0.032 + i * 0.048)
      p.cuboid((0, 0.003, z), (0.32, 0.028, 0.022), 0x615A4F)
    for x in (-0.126, 0.126):
      p.cuboid((x, 0.005, side * 0.559), (0.066, 0.025, 0.064), 0x71624F)
      p.rod((x, 0.017, side * 0.559), (x, 0.021, side * 0.559), 0.016, 0.013, flange, 6, caps=True)
  p.cuboid((0, 0, 0), (0.015, 0.032, 1.16), 0x615A4F)
  return (p,)


def reader():
  # Flush metal cover over a detector, with two sloped reflector faces.
  p = Part('Reader')
  optic = Part('CatsEye')
  for y, r, tint in [(0.009, 0.29, gasket), (0.014, 0.273, 0x625A50), (0.018, 0.251, flange)]:
    p.rod((0, -0.04, 0), (0, y, 0), r + 0.014, r, tint, 24, caps=True)
  for j in range(8):
    a = (j + 0.5) * tau / 8
    x, z = 0.212 * cos(a), 0.212 * sin(a)
    p.rod((x, 0.018, z), (x, 0.022, z), 0.021, 0.018, web, 6, caps=True)
  p.cuboid((0, 0.016, 0), (0.28, 0.025, 0.174), gasket)
  p.cuboid((0, 0.025, 0), (0.286, 0.022, 0.065), 0x646261)
  for s in (-1, 1):
    for k in (-1, 0, 1):
      x = k * 0.082
      optic.plate(
        (x - 0.037, 0.022, s * 0.133),
        (x + 0.037, 0.022, s * 0.133),
        (x + 0.033, 0.035, s * 0.035),
        (x - 0.033, 0.035, s * 0.035),
        0xFFA022,
        [0.57, 0.72, 1, 0.89],
      )
  return p, optic


def gallery():
  # One structurally complete teaching bay with a deep canopy, a rolling
  # door, upstairs observation windows and a roof overhang on the return.
  p = Part('Classroom')
  lit = Part('Clerestory')
  p.cuboid((0, 4.86, -7), (9.98, 9.72, 13), enamel)
  p.cuboid((0, 0.47, -0.21), (10, 0.94, 0.56), 0x787A74)
  p.cuboid((0, 2.38, 0), (7.43, 4.72, 0.33), gasket)
  for k in range(12):
    p.cuboid((0, 0.19 + k * 0.371, 0.21), (7.12, 0.34, 0.117), 0x60737F if k != 5 else glass)
  for s in (-1, 1):
    p.cuboid((4.32 * s, 2.56, 0), (0.96, 5.12, 1.43), 0xCCCECA)
    p.cuboid((3.77 * s, 2.75, 0.23), (0.18, 5.5, 0.19), flange)
    p.rod((4.32 * s, 3.79, 0.61), (4.32 * s, 5.1, 2.27), 0.082, 0.082, web)
    p.cuboid((4.32 * s, 1.2, 0.718), (0.46, 0.97, 0.21), safety)
  p.cuboid((0, 5.08, 1), (10, 0.25, 3.97), web)
  p.cuboid((0, 5.32, 2.92), (10, 0.44, 0.27), safety)
  for k in range(5):
    x = (k - 2) * 1.97
    p.cuboid((x, 7.52, -0.27), (1.91, 3.23, 0.59), glass)
    p.cuboid((x, 8.48, 0.089), (1.96, 0.11, 0.17), flange)
    lit.cuboid((x, 8.88, 0.026), (1.78, 0.53, 0.06), 0xEBD8B0)
    p.cuboid((x + 0.935, 7.6, 0.09), (0.105, 3.65, 0.26), gasket)
  p.cuboid((0, 9.46, 0.41), (10, 0.28, 2.23), web)
  p.cuboid((0, 9.86, -5.9), (10, 0.53, 15.06), enamel)
  return p, lit


def lookout():
  p = Part('Lookout')
  lit = Part('Cabin')
  # Two access flights in silhouette with landings and open railings.
  for s in (-1, 1):
    for z in (-5.5, 0):
      x = 5.41 * s
      p.cuboid((x, 8.3, z), (0.62, 16.6, 0.61), enamel)
      p.cuboid((x, 0.62, z), (1.25, 1.24, 1.22), flange)
    p.rod((5.41 * s, 0.8, -5.5), (-5.41 * s, 6.3, -5.5), 0.133, 0.133, web)
    p.rod((5.41 * s, 6.5, -5.5), (-5.41 * s, 12.4, -5.5), 0.133, 0.133, web)
    level = 3.17 if s > 0 else 9.51
    z = -3.84 if s > 0 else -1.58
    p.rod((-4.4 * s, level - 3.22, z), (4.4 * s, level + 3.12, z), 0.23, 0.23, web)
    for k in range(32):
      x = (k - 15.5) * 0.27 * s
      y = level + (k - 15.5) * 0.197
      p.cuboid((x, y, z), (0.36, 0.14, 2.24), flange)
      if k % 4 == 0:
        p.rod((x, y, z + 1), (x, y + 1.12, z + 1), 0.054, 0.054, web)
    p.rod((-4.4 * s, level - 2.08, z + 1), (4.4 * s, level + 4.3, z + 1), 0.074, 0.074, safety)
  p.cuboid((4.96, 6.21, -2.75), (1.6, 0.27, 4.97), web)
  p.cuboid((0, 12.62, -2.14), (14.76, 0.52, 10.22), web)
  p.cuboid((0, 13.44, -2.4), (12.7, 1.29, 6.8), enamel)
  p.cuboid((0, 15.71, -2.4), (12.57, 3.29, 6.81), glass)
  for i in range(-3, 4):
    x = i * 1.83
    lit.plate(
      (x - 0.86, 14.24, 1.04),
      (x + 0.86, 14.24, 1.04),
      (x + 0.88, 17.11, 1.65),
      (x - 0.88, 17.11, 1.65),
      0xE1D8C1 if i in (-2, -1, 2) else 0x6C96AB,
      [0.39, 0.43, 0.81, 0.74],
    )
    p.rod((x + 0.913, 14.08, 1.03), (x + 0.913, 17.17, 1.73), 0.09, 0.09, gasket)
  for i in range(-6, 7):
    p.cuboid((i * 1.17, 13.45, 2.81), (0.093, 1.2, 0.096), web)
  p.cuboid((0, 14.04, 2.81), (14.12, 0.097, 0.11), safety)
  p.cuboid((0, 17.3, -1.9), (15.53, 0.44, 9.94), gasket)
  p.cuboid((0, 18.05, -1.9), (16.3, 1.14, 10.93), enamel)
  p.cuboid((0, 17.88, 3.59), (16.32, 0.35, 0.12), safety)
  p.rod((-5, 18, -4), (-5, 24, -4), 0.17, 0.049, web)
  p.cuboid((-4.7, 22.5, -4), (0.9, 1.3, 0.43), flange)
  return p, lit


def flood():
  p, lit = Part('Flood'), Part('Emitter')
  p.rod((0, 0, 0), (0, 25.7, 0), 0.52, 0.208, flange, 12)
  p.rod((0, 0, 0), (0, 2.1, 0), 0.65, 0.62, web, 12, caps=True)
  for y in (23.45, 25.09):
    p.cuboid((0, y, 0), (8.82, 0.22, 0.37), web)
    for i in range(-2, 3):
      x = i * 1.81
      p.cuboid((x, y, 0.6), (1.64, 1.31, 1.18), gasket)
      for side in (-1, 1):
        p.cuboid((x + side * 0.841, y, 0.44), (0.102, 1.42, 1.13), flange)
      lit.plate(
        (x - 0.732, y - 0.69, 1.21),
        (x + 0.732, y - 0.69, 1.21),
        (x + 0.732, y + 0.49, 1.89),
        (x - 0.732, y + 0.49, 1.89),
        0xFFEDCA,
        [0.75, 0.75, 1, 1],
      )
      p.cuboid((x, y + 0.59, 1.48), (1.68, 0.19, 1.51), web)
  return p, lit


def components():
  yield drain(), (0, 0, 2)
  yield reader(), (1, 0, 2)
  yield gallery(), (-14, 0, 0)
  yield lookout(), (0, 0, -1)
  yield flood(), (14, 0, 0)


def exhibit(place):
  # Only the two pavement fittings are enlarged, by 5, for inspection.
  place('Flume', -3.9, 0, 10, (5, 5, 5))
  place('Reader CatsEye', 0.9, 0, 12, (5, 5, 5))
  place('Classroom Clerestory', -14)
  place('Lookout Cabin')
  place('Flood Emitter', 13)
  return (20, -72, 23), (-1, -3, 11.8)
