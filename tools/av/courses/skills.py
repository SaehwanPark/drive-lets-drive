"""Observation deck, day school, service bays and flush inlaid timing strips."""

from math import cos, sin, tau

from forms import Part

ivory = 0xDFDED5
zinc = 0x91A0A6
post = 0x4B595F
carbon = 0x1F2A30
web = 0x778486
turquoise = 0x14767B
rust = 0xC35338


def wing():
  p, q = Part('Seminar'), Part('Office')
  p.cuboid((0, 4.2, -0.5), (13.98, 8.4, 11), post)
  for y, z, h, tone in [
    (0.48, 5.1, 0.96, 0x92938D),
    (3.76, 5.48, 1.08, ivory),
    (4.84, 5.39, 1.05, zinc),
    (8.14, 5.51, 1.36, ivory),
  ]:
    p.cuboid((0, y, z), (13.99, h, 1.22), tone)
  for k in range(8):
    x = (k - 3.5) * 1.75
    for floor in range(2):
      y, z = (2.07, 5.19) if floor == 0 else (6.38, 5.74)
      tone = (0x477681, 0x658C92, 0xB4966E, 0x315260)[(k // 2 + 2 * floor) % 4]
      p.cuboid((x, y, z - 0.12), (1.744, 2.42, 0.24), carbon)
      q.cuboid((x, y - 0.17, z + 0.003), (1.642, 1.76, 0.04), tone)
      q.cuboid((x, y + 0.916, z + 0.003), (1.642, 0.33, 0.04), 0x859A9C)
      p.cuboid((x - 0.817, y, z + 0.07), (0.087, 2.37, 0.24), post)
      if k % 3 == 2:
        for row in range(4):
          p.cuboid((x, y + 0.5 - row * 0.119, z + 0.054), (1.57, 0.057, 0.05), 0xAFB3AB)
    for i in range(5):
      p.cuboid((x + 0.34 * (i - 2), 8.13, 6.154), (0.103, 1.26, 0.092), 0xB6BBB4)
    if k % 2 == 0:
      p.cuboid((x - 0.742, 2.22, 6.39), (0.22, 4.44, 0.3), ivory)
      p.cuboid((x - 0.742, 6.4, 6.082), (0.136, 2.18, 0.784), ivory)
  for y, z, tone in [(4.24, 6.33, turquoise), (8.83, 5.8, post)]:
    p.cuboid((0, y, z), (13.998, 0.23, 2.19), tone)
  p.cuboid((0, 8.51, -0.44), (13.98, 0.23, 11.29), zinc)
  # Rooftop intake with separated louvers.
  p.cuboid((-2.55, 9.22, -2), (5.26, 1.16, 3.4), carbon)
  for i in range(5):
    p.cuboid((-2.55, 8.79 + 0.23 * i, -2), (5.44, 0.146, 3.6), web)
  return p, q


def gallery():
  p, q = Part('Landing'), Part('Skylight')
  p.cuboid((0, 4.45, -1.48), (11.97, 8.9, 10.2), 0x4B676F)
  for x in (-5.36, 5.36):
    p.cuboid((x, 4.53, 4.74), (1.24, 9.06, 2.34), ivory)
    p.cuboid((x, 4.39, 6), (1.24, 0.7, 0.25), turquoise)
    p.cuboid((x, 1.21, 6), (0.82, 2.42, 0.23), post)
  # Splayed upper visor, maintenance walkway and separate access run.
  for i in range(9):
    x = 1.04 * (i - 4)
    q.cuboid((x, 6.67, 5.32), (1.02, 3.57, 0.21), 0x537582 if i < 6 else 0xA88D61)
    p.cuboid((x - 0.503, 6.69, 5.51), (0.077, 3.6, 0.17), carbon)
    q.cuboid((x, 2, 3.66), (0.95, 3.62, 0.13), 0x34494B)
  for y in [4.16, 4.64, 8.56, 9.16]:
    p.cuboid((0, y, 4.91), (9.58, 0.21, 4.7), zinc if y < 8 else ivory)
  p.cuboid((0, 4.4, 7.11), (9.54, 0.35, 0.16), turquoise)
  p.cuboid((0, 8.86, 6.95), (9.54, 0.45, 0.54), rust)
  for i in range(14):
    x = (i - 6.5) * 0.677
    p.cuboid((x, 5.22, 7.13), (0.045, 0.96, 0.056), post)
    q.cuboid((x, 8.41, 6.93), (0.504, 0.077, 0.089), 0xC8C1A4)
  p.cuboid((0, 5.71, 7.13), (9.32, 0.079, 0.084), post)
  for x in [-4.56, 4.56]:
    p.cuboid((x, 2.18, 6.98), (0.22, 4.36, 0.21), zinc)
    p.cuboid((x, 0.49, 6.98), (0.34, 0.98, 0.33), carbon)
    for z in [7.89, 9.15]:
      p.cuboid((x, 2.29, z), (0.184, 4.58, 0.19), post)
  for i in range(26):
    x = -4.19 + 0.305 * i
    y = (i + 1) * 0.18
    p.cuboid((x, y, 8.53), (0.325, 0.112, 1.42), 0xBABCB4)
    if i % 5 == 0:
      for z in [7.89, 9.15]:
        p.cuboid((x, y + 0.51, z), (0.047, 1.06, 0.059), post)
  p.cuboid((4.2, 4.68, 8.11), (1.28, 0.12, 2.22), web)
  for z in [7.89, 9.15]:
    for y, r in [(-0.01, 0.147), (0.71, 0.029), (1.21, 0.052)]:
      p.rod((-4.19, y, z), (3.435, y + 4.5, z), r, r, post if y < 1 else rust, 6, caps=True)
  # Circular school emblem with a pair of chevrons.
  p.rod((0, 10, 3.6), (0, 10, 4.28), 1.4, 1.4, post, 36, caps=True)
  p.rod((0, 10, 4.29), (0, 10, 4.37), 1.24, 1.24, ivory, 36, caps=True)
  for side in (-1, 1):
    for y in (9.43, 10.11):
      p.rod((side * 0.68, y, 4.44), (0, y + 0.44, 4.44), 0.143, 0.143, turquoise, 6, caps=True)
  return p, q


def workshop():
  p, q = Part('Bay'), Part('Strip')
  p.cuboid((0, 0.16, 0), (7.97, 0.32, 13), 0x86847D)
  p.cuboid((0, 3.15, -6.19), (7.97, 6.3, 0.55), 0x3A4346)
  p.cuboid((0, 5.96, 0.76), (7.98, 0.34, 14.56), zinc)
  p.cuboid((0, 5.7, 7.814), (7.985, 1.18, 0.552), ivory)
  p.cuboid((0, 5.05, 7.817), (7.985, 0.18, 0.56), rust)
  for side in (-1, 1):
    x = 3.77 * side
    p.cuboid((x, 2.98, 0), (0.425, 5.96, 12.97), post)
    p.cuboid((x, 2.92, 6.46), (0.47, 5.84, 0.48), ivory)
    p.cuboid((x, 0.88, 6.5), (0.484, 1.76, 0.53), turquoise)
    p.rod((x, 4.18, 6.61), (x, 5.3, 7.74), 0.091, 0.091, web, 6, caps=True)
    for k in range(3):
      z = k * 3.6 - 3
      p.cuboid((x * 0.6, 5.13, z), (0.27, 0.26, 2.9), carbon)
      q.cuboid((x * 0.6, 4.99, z), (0.25, 0.095, 2.78), 0xE2E3DB)
      p.cuboid((0, 5.6, z + 1.58), (7.16, 0.3, 0.16), web)
  for i in range(6):
    p.cuboid((0, 4.81 - i * 0.205, 6.31), (7.14, 0.174, 0.16), 0x969B96)
  for x in [-2.3, 1.56]:
    p.cuboid((x, 1.34, -4.62), (2.46, 2, 1.16), 0x822E22)
    for i in range(5):
      p.cuboid((x, 1.87 - i * 0.26, -4.01), (2.06, 0.04, 0.091), zinc)
  for i in range(3):
    p.rod(
      (-2.88, 0.32 + i * 0.284, 2.32),
      (-2.88, 0.594 + i * 0.284, 2.32),
      0.47,
      0.47,
      carbon,
      18,
      caps=True,
    )
  return p, q


def timing():
  p, q = Part('DrainCap'), Part('Inlay')
  p.rod((0, 0.002, 0), (0, 0.009, 0), 0.367, 0.361, 0x3F3E37, 32, caps=True)
  p.rod((0, 0.009, 0), (0, 0.013, 0), 0.315, 0.306, 0x625E51, 32, caps=True)
  for i in range(16):
    a = tau * i / 16
    x, z = cos(a) * 0.223, sin(a) * 0.223
    p.rod((x, 0.012, z), (x, 0.016, z), 0.041, 0.038, carbon, 8, caps=True)
  q.cuboid((0, 0.008, 0), (0.283, 0.016, 0.15), 0x566266)
  for side in (-1, 1):
    q.cuboid((side * 0.059, 0.015, 0), (0.082, 0.012, 0.082), 0xDCCBA2)
  return p, q


def components():
  yield wing(), (-13, 0, 0)
  yield gallery(), (0, 0, 0)
  yield workshop(), (11, 0, 0)
  yield timing(), (18, 0, 0)


def exhibit(place):
  place('Seminar Office', -13)
  place('Landing Skylight')
  place('Bay Strip', 10)
  place('Bay Strip', 18)
  place('DrainCap', -6, 0, 15, (7, 7, 7))
  place('Inlay', 1, 0, 15, (11, 11, 11))
  return (31, -65, 22), (0, -4, 4.2)
