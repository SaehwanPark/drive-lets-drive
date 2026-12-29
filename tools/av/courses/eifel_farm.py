"""Whitewashed farm, boarded barn and an interpreted log post for the Southern Loop."""

from random import Random

from forms import Part

board = 0x62452F
ridge = 0x343638
slate = 0x4A4B4E
white = 0xE4DEC9
ash = 0x817661


def roof(p, w, l, h, rise, tint, eave=0.48):
  # The ridge runs front to back. Carry the roof below the wall plate.
  a, b = w + eave, l + eave
  z0 = h + rise
  slope = rise / w
  corner = z0 - slope * a
  for side in [-1, 1]:
    for end in [-1, 1]:
      p.rod(
        (0, z0 - 0.05, end * b),
        (side * a, corner - 0.05, end * b),
        0.117,
        0.115,
        board,
        5,
        caps=True,
      )
      for n in range(4):
        span = n * a / 4
        p.rod(
          (side * span, z0 - slope * span - 0.24, end * (l - 0.11)),
          (side * span, z0 - slope * span - 0.24, end * (b - 0.05)),
          0.104,
          0.098,
          board,
          5,
          caps=True,
        )
    p.plate(
      (0, z0 - 0.115, -b),
      (side * a, corner - 0.115, -b),
      (side * a, corner - 0.115, b),
      (0, z0 - 0.115, b),
      0x40352B,
    )
    count = int(a / 0.37) + 1
    for row in range(count):
      x, y = row * a / count, (row + 1) * a / count
      p.plate(
        (side * x, z0 - slope * x, -b),
        (side * x, z0 - slope * x, b),
        (side * y, z0 - slope * y + 0.033, b),
        (side * y, z0 - slope * y + 0.033, -b),
        tint,
        [0.68, 0.82, 1.03, 1.09],
      )
      p.plate(
        (side * y, z0 - slope * y + 0.033, -b),
        (side * y, z0 - slope * y + 0.033, b),
        (side * y, z0 - slope * y - 0.01, b),
        (side * y, z0 - slope * y - 0.01, -b),
        ridge,
      )
    p.rod(
      (side * a, corner - 0.085, -b),
      (side * a, corner - 0.085, b),
      0.086,
      0.086,
      ridge,
      7,
      caps=True,
    )
    p.rod(
      (side * (w + 0.07), -0.77, side * (l - 0.29)),
      (side * (w + 0.07), corner - 0.08, side * (l - 0.29)),
      0.063,
      0.067,
      0x524942,
    )
    p.rod(
      (side * (w + 0.07), corner - 0.08, side * (l - 0.29)),
      (side * a, corner - 0.08, side * (l - 0.29)),
      0.067,
      0.055,
      0x524942,
    )
  p.rod((0, z0, -b - 0.05), (0, z0, b + 0.05), 0.124, 0.124, ridge, 8, caps=True)


def facade(p, w, l, h, rise, paint):
  p.cuboid((0, (h + 0.24) / 2, 0), (w * 2, h - 0.24, l * 2), paint)
  p.cuboid((0, -0.68, 0), (w * 2 + 0.1, 2.31, l * 2 + 0.1), 0x605A50)
  p.cuboid((0, 0.49, 0), (w * 2 + 0.16, 0.11, l * 2 + 0.16), ash)
  for d in [-1, 1]:
    p.face([(-w, h, d * l), (w, h, d * l), (0, h + rise, d * l)], paint, shade=[0.91, 0.87, 0.51])


def sash(p, glow, xyz, sign, front, lit, shutters=False):
  x, y, z = xyz

  def block(a, b, d, dx, dy, dz, t):
    center = (x + a, y + b, z + d * sign) if front else (x + d * sign, y + b, z + a)
    size = (dx, dy, dz) if front else (dz, dy, dx)
    p.cuboid(center, size, t)

  block(0, 0, 0.037, 1.34, 1.69, 0.108, 0x443F37)

  def at(a, b):
    return (x + a, y + b, z + 0.098 * sign) if front else (x + 0.098 * sign, y + b, z + a)

  pane = glow if lit else p
  pane.plate(
    at(-0.52, -0.726),
    at(0.52, -0.726),
    at(0.52, 0.726),
    at(-0.52, 0.726),
    0xE1AE72 if lit else 0x455461,
    [0.54, 0.72, 1.08, 1.12],
  )
  for u in (-0.55, 0, 0.55):
    block(u, 0, 0.134, 0.075, 1.51, 0.081, white)
  for v in (-0.75, 0.25, 0.75):
    block(0, v, 0.147, 1.16, 0.076, 0.064, white)
  block(0, -0.846, 0.139, 1.49, 0.11, 0.34, 0xADA79A)
  if shutters:
    for s in (-1, 1):
      block(s * 0.946, 0.02, 0.09, 0.53, 1.57, 0.112, 0x435D4A)
      for h in [-0.58, -0.13, 0.29, 0.59]:
        block(s * 0.946, h, 0.152, 0.54, 0.054, 0.045, 0x304B3B)


def home():
  p, lit = Part('Farm'), Part('Parlour')
  facade(p, 4.35, 5.65, 5.98, 3.31, 0xCFCAB8)
  roof(p, 4.35, 5.65, 5.98, 3.31, slate)
  p.cuboid((-0.83, 8.45, 2.23), (0.73, 3.27, 0.72), 0x8C5947)
  for y in [9.7, 10.04]:
    p.cuboid((-0.83, y, 2.23), (0.89, 0.14, 0.89), 0x594839)
  for s in [-1, 1]:
    for y in (1.76, 4.45):
      for i, z in enumerate((-3.7, -1.24, 1.24, 3.7)):
        sash(
          p, lit, (4.35 * s, y, z), s, False, (i == 2 and y < 3) or (i == 0 and y > 3), i in (0, 3)
        )
      for a in [-2.37, 2.37]:
        sash(p, lit, (a, y, 5.65 * s), s, True, a < 0 and y < 3, True)
    sash(p, lit, (0, 6.86, 5.65 * s), s, True, False)
    p.cuboid((0, 1.63, 5.72 * s), (1.36, 2.24, 0.162), 0x493F32)
    p.cuboid((0, 2.04, 5.815 * s), (0.91, 0.78, 0.032), 0x667175)
    p.cuboid((0, 2.84, 5.91 * s), (1.89, 0.12, 0.69), ash)
    for n in range(3):
      p.cuboid(
        (0, 0.08 - 0.24 * n, (6.4 - 0.19 * n) * s),
        (1.91, 0.96 - 0.19 * n, 1.46 + 0.51 * n),
        0x787164,
      )
  return p, lit


def barn():
  p = Part('Barn')
  rng = Random(411)
  facade(p, 5.6, 7.6, 4.66, 3.94, 0x463027)
  roof(p, 5.6, 7.6, 4.66, 3.94, 0x714B3F)
  for s in [-1, 1]:
    for i in range(37):
      x = (i - 18) * 0.298
      roofline = 8.38 - abs(x) * 0.704
      p.cuboid(
        (x, (roofline + 0.55) / 2, s * 7.631),
        (0.279, roofline - 0.55, 0.08),
        board,
        rng.uniform(0.75, 1.24),
      )
    for i in range(12):
      p.cuboid((s * 5.626, 2.51, (i - 5.5) * 1.28), (0.174, 4.17, 0.226), 0x382723)
    for i in range(14):
      p.cuboid((s * 5.61, 0.71 + i * 0.29, 0), (0.08, 0.274, 15.2), board, rng.uniform(0.71, 1.18))
    for d in [-1, 1]:
      p.cuboid((d * 1.3, 2.06, s * 7.705), (2.56, 4.2, 0.12), 0x4E3B32)
      for x in (0.065, 2.5):
        p.cuboid((d * x, 2.06, s * 7.802), (0.14, 4.2, 0.09), ash)
      for y in (0.49, 3.89):
        p.cuboid((d * 1.3, y, s * 7.802), (2.53, 0.16, 0.095), ash)
      p.rod((d * 0.11, 3.85, s * 7.81), (d * 2.51, 0.51, s * 7.81), 0.125, 0.114, ash, 5)
    p.cuboid((0, 4.36, s * 7.829), (6.25, 0.16, 0.61), slate)
    p.cuboid((0, 5.9, s * 7.697), (1.36, 1.46, 0.12), 0x221C18)
    for y in range(6):
      p.cuboid((0, 5.37 + y * 0.21, s * 7.786), (1.38, 0.09, 0.19), 0x6B5142)
  return (p,)


def cabin():
  p, lamp = Part('Marshal'), Part('Office')
  # A lookout with corner glazing, a raised porch and a low double pitch.
  rng = Random(1968)
  facade(p, 2.16, 1.64, 2.94, 1.5, board)
  roof(p, 2.16, 1.64, 2.94, 1.5, 0x373C3D, 0.57)
  for s in (-1, 1):
    for row in range(12):
      y = 0.55 + row * 0.193
      a = 1.78 if row % 2 == 1 else 1.73
      b = 2.28 if row % 2 == 0 else 2.23
      p.rod(
        (2.164 * s, y, -a), (2.164 * s, y, a), 0.119, 0.116, board, 8, rng.uniform(0.69, 1.4), True
      )
      p.rod(
        (-b, y, s * 1.64), (b, y, s * 1.64), 0.112, 0.121, board, 8, rng.uniform(0.64, 1.31), True
      )
    for x in [-1.442, -0.467, 0.52, 1.491]:
      p.cuboid((x, 2.069, s * 1.794), (0.967, 1.141, 0.127), 0x2D2721)
      lamp.plate(
        (x - 0.407, 1.59, s * 1.869),
        (x + 0.407, 1.59, s * 1.869),
        (x + 0.407, 2.55, s * 1.869),
        (x - 0.407, 2.55, s * 1.869),
        0xBD905D,
        [0.61, 0.73, 1, 0.92],
      )
    for x in [-1.94, -0.965, 0.01, 0.987, 1.975]:
      p.cuboid((x, 2.069, s * 1.872), (0.077, 1.188, 0.112), 0xD5C697)
    for y in [1.467, 2.668]:
      p.cuboid((0, y, s * 1.834), (4.16, 0.102, 0.285), ash)
    p.cuboid((s * 2.31, 1.56, -0.57), (0.187, 2.32, 1.13), 0x475847)
    p.cuboid((s * 2.397, 1.94, -0.57), (0.093, 0.78, 0.754), 0x192D33)
    p.cuboid((s * 2.34, 2, 0.831), (0.091, 1.155, 0.981), 0xCEC6AC)
    p.cuboid((s * 2.405, 2, 0.831), (0.062, 0.967, 0.785), 0x354249)
    p.cuboid((s * 2.827, 0.29, 0), (1.28, 0.39, 3.34), 0x534332)
    for i in (0, 1, 2):
      p.cuboid((s * (3.19 + 0.28 * i), 0.14 - 0.162 * i, -0.54), (0.51, 0.326, 1.51), 0x76604D)
    for z in (0.41, 1.59):
      p.rod((s * 3.318, 0.27, z), (s * 3.318, 1.44, z), 0.067, 0.054, white, 6, 1, True)
    p.rod((s * 3.318, 1.44, 0.38), (s * 3.318, 1.44, 1.65), 0.055, 0.055, white, 6, 1, True)
  for end in (-1, 1):
    for i in range(7):
      y = 3 + i * 0.18
      half = (4.38 - y) * 1.38
      p.cuboid((0, y, end * 1.671), (half * 2, 0.164, 0.112), board, 0.92 - i * 0.046)
  p.rod((1.36, 2.85, 0.865), (1.36, 4.735, 0.865), 0.092, 0.105, 0x464646, 9, 1, True)
  p.rod((1.36, 4.71, 0.865), (1.36, 4.822, 0.865), 0.184, 0.031, 0x443D37, 9, 1, True)
  return p, lamp
