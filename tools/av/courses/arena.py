"""A six-degree concrete sector at the outside of the first right-hander."""

from itertools import pairwise
from math import cos, radians, sin

from forms import Part

mast = 0x354B59
frame = 0x6B7B7E
cast = 0x858888
wall = 0xB9BCB9
step = 0xC7BDA9
blue = [0x1F4976, 0x214C80, 0x244F84, 0x2D598D]
edge = 0xD4D4C9
black = 0x1B2931


def at(r, y, q):
  a = radians(q)
  return (r * cos(a), y, r * sin(a))


def bend(p, r, h, s, y, color, shade=1):
  p.plate(at(r, h, -3), at(r, h, 3), at(s, y, 3), at(s, y, -3), color, shade)


def foundation():
  p = Part('Bowl')
  bend(p, 44.45, -6, 44.45, 1.96, cast, [0.31, 0.31, 0.94, 0.94])
  bend(p, 44.45, 1.96, 45.98, 1.96, wall)
  bend(p, 45.98, 1.96, 45.98, 2.7, frame)
  bend(p, 55.4, 7.61, 56.51, 7.61, black)
  bend(p, 56.51, 7.61, 56.51, 9.83, 0x284451, [0.55, 0.55, 1.2, 1.2])
  bend(p, 51.57, 9.12, 56.54, 9.74, mast)
  bend(p, 51.57, 9.12, 51.57, 10.52, black)
  bend(p, 51.51, 9.15, 51.51, 9.26, frame)
  bend(p, 51.52, 10.49, 51.52, 10.61, wall)
  bend(p, 51.57, 10.52, 51.98, 10.52, frame)
  bend(p, 61.49, 15.59, 62.33, 15.59, frame)
  bend(p, 62.33, 15.59, 62.33, -6, cast, [1, 1, 0.47, 0.47])
  bend(p, 62.33, 15.59, 62.33, 18.35, wall)
  for q in (-2.92, 0):
    p.rod(at(56.42, 7.5, q), at(56.42, 10.2, q), 0.076, 0.079, edge, 6)
    for r, h in [(44.52, 1.92), (51.72, 10.46)]:
      p.rod(at(r, h, q), at(r, h + 1.18, q), 0.037, 0.043, frame, 5)
      for dh in (0.46, 1.13):
        p.rod(at(r, h + dh, q), at(r, h + dh, q + 3), 0.041, 0.041, frame, 5)
  return (p,)


def seats(stairs):
  p = Part('Stair' if stairs else 'Banks')
  for r, h in [(46, 2.7), (52, 10.52)]:
    for k in range(12):
      radius = r + 0.8 * k
      y = h + 0.422 * k
      if stairs:
        for j in range(2):
          u = radius + 0.4 * j
          v = y + 0.211 * j
          bend(p, u, v, u + 0.401, v, step)
          bend(p, u + 0.401, v, u + 0.401, v + 0.211, cast)
          bend(p, u, v + 0.012, u + 0.09, v + 0.012, edge)
        if k % 3 == 0:
          p.rod(at(radius, y, 0), at(radius, y + 1.22, 0), 0.055, 0.055, frame, 6)
          p.rod(at(radius, y + 1.22, 0), at(radius + 2.4, y + 2.486, 0), 0.068, 0.068, frame, 6)
      else:
        bend(p, radius, y, radius + 0.8, y, cast)
        bend(p, radius + 0.8, y, radius + 0.8, y + 0.422, 0x495565)
        for i in range(9):
          q = i * 2 / 3 - 3
          left, right = q + 0.035, q + 0.632
          tone = blue[(k + i * 3) % 4]
          p.plate(
            at(radius + 0.14, y + 0.32, left),
            at(radius + 0.14, y + 0.32, right),
            at(radius + 0.61, y + 0.29, right),
            at(radius + 0.61, y + 0.29, left),
            tone,
          )
          p.plate(
            at(radius + 0.61, y + 0.29, left),
            at(radius + 0.61, y + 0.29, right),
            at(radius + 0.73, y + 0.78, right - 0.04),
            at(radius + 0.73, y + 0.78, left + 0.04),
            tone,
            [0.64, 0.64, 1, 1],
          )
  return (p,)


def roof():
  p, lit, post = Part('Visor'), Part('Downlight'), Part('Shroud')
  # A rounded lip, split skin, radial primary and two secondary members.
  profile = [
    (63, 18.36),
    (56, 19.17),
    (49, 19.59),
    (44, 19.31),
    (43.84, 19.14),
    (44, 18.98),
    (49, 19.12),
    (56, 18.53),
    (63, 17.93),
    (63, 18.36),
  ]
  for j, ((r, y), (s, h)) in enumerate(pairwise(profile)):
    bend(
      p,
      r,
      y,
      s,
      h,
      [0x98A5B5, 0xADB8C3, 0xB9C4CE, edge, frame, 0x606F7C, 0x566673, 0x495C65, frame][j],
    )
    if j in (5, 6, 7):
      p.rod(at(r, y - 0.07, -2.91), at(s, h - 0.07, -2.91), 0.118, 0.17, mast, 6)
      p.rod(at(r, y + 0.46, -2.95), at(s, h + 0.44, -2.95), 0.056, 0.049, frame, 6)
  for r, y in [(45, 18.98), (49, 19.04), (54, 18.54), (60, 18.03)]:
    p.rod(at(r, y, -3), at(r, y, 3), 0.11, 0.11, mast, 5)
    p.cuboid((r, y - 0.153, 0), (0.62, 0.178, 1.72), black)
    lit.cuboid((r, y - 0.249, 0), (0.52, 0.047, 1.61), 0xF4F4E8)
  post.rod(at(62.12, 8.1, 0), at(62.12, 21.91, 0), 0.349, 0.242, mast, 8, caps=True)
  post.rod(at(62.12, 21.82, 0), at(47, 19.43, 0), 0.091, 0.064, edge, 6)
  post.rod(at(60.75, 15.03, 0), at(49, 18.99, 0), 0.279, 0.134, mast, 8)
  post.rod(at(56.32, 12.43, 0), at(52.46, 18.74, 0), 0.207, 0.148, mast, 7)
  return p, lit, post


def endcap():
  p = Part('Cheek')
  for r, h, s, y, low in [
    (44.46, 1.96, 46, 1.96, -6),
    (46, 2.7, 55.61, 7.73, -6),
    (55.61, 7.73, 56.52, 7.73, -6),
    (56.52, 9.78, 62.32, 9.78, -6),
    (51.6, 10.6, 61.61, 15.65, 9.78),
    (61.61, 15.65, 62.32, 15.65, 9.78),
  ]:
    p.plate((r, low, 0), (r, h, 0), (s, y, 0), (s, low, 0), cast, [0.43, 1, 0.99, 0.51])
    p.rod((r, h, 0), (s, y, 0), 0.137, 0.137, wall, 6)
  for r, h, s, y in [(45.8, 1.9, 55.45, 7.42), (51.61, 10.16, 62.09, 15.32)]:
    p.rod((r, h + 1.55, 0), (s, y + 1.55, 0), 0.063, 0.063, mast, 6)
    for i in range(8):
      x = r + (s - r) * i / 7
      hi = h + (y - h) * i / 7
      p.rod((x, hi, 0), (x, hi + 1.56, 0), 0.051, 0.051, frame, 6)
  return (p,)


def components():
  yield endcap(), (-23, 0, 16)
  yield foundation(), (-23, 0, -13)
  yield seats(False), (-23, 0, -13)
  yield seats(True), (-23, 0, 0)
  yield roof(), (-23, 0, 11)


def exhibit(place):
  for j in range(-2, 3):
    place('Bowl Visor Downlight', -25, 0, 6.86 * j)
    place('Stair Shroud' if j == 0 else 'Banks', -25, 0, 6.86 * j)
