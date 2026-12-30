"""Background estate car and visitor entrance beside the Döttinger Höhe straight."""

from itertools import pairwise
from math import cos, sin, tau

from forms import Part
from t13 import dark, pale, silver, soot, zinc

wire = 0x808F8A
cream = 0xE8E1C7


def estate():
  # Parked only. A single liftgate pressing, an inset black greenhouse and
  # roof rails. Silhouette and stance take precedence over trim at 50 m.
  p, g = Part('Tourer'), Part('TourGlass')
  section = [
    (-2.273, 0.762, 0.59),
    (-2.139, 0.924, 0.78),
    (-1.051, 0.936, 0.884),
    (-0.242, 0.906, 1.41),
    (1.576, 0.913, 1.45),
    (2.014, 0.87, 1.332),
    (2.18, 0.856, 0.823),
    (2.247, 0.776, 0.737),
  ]
  for s in (-1, 1):
    for j, ((a, w, h), (b, u, k)) in enumerate(pairwise(section)):
      p.plate(
        (w * s * 0.896, 0.231, a),
        (u * s * 0.896, 0.232, b),
        (u * s, min(k, 0.884), b),
        (w * s, min(h, 0.884), a),
        pale,
        [0.34, 0.36, 1, 0.92],
      )
      x = w - 0.281 * max(0, h - 0.884)
      r = u - 0.281 * max(0, k - 0.884)
      if j in (2, 3, 4, 5):
        g.plate(
          (w * s, min(h, 0.884), a),
          (u * s, min(k, 0.884), b),
          (r * s, k, b),
          (x * s, h, a),
          0x263D4A,
          [0.51, 0.52, 1.249, 1.146],
        )
        if j in (3, 4):
          p.rod((x * s, h, a), (r * s, k, b), 0.041, 0.041, pale, 5)
      if j in (2, 5):
        p.rod((x * s, h, a), (r * s, k, b), 0.057, 0.057, pale, 6)
      if s == 1:
        q = g if j in (2, 5) else p
        q.plate((-x, h, a), (-r, k, b), (r, k, b), (x, h, a), 0x334451 if q == g else pale)
    for z in (-1.408, 1.448):
      p.rod((0.678 * s, 0.327, z), (0.952 * s, 0.327, z), 0.331, 0.322, soot, 12, 1, True)
      p.rod((0.948 * s, 0.327, z), (0.966 * s, 0.327, z), 0.231, 0.223, silver, 10, 1, True)
      p.rod((0.957 * s, 0.327, z), (0.978 * s, 0.327, z), 0.179, 0.165, dark, 9, 1, True)
      for j in range(5):
        a = j * tau / 5
        p.rod(
          (0.985 * s, 0.327, z),
          (0.979 * s, 0.327 + 0.181 * cos(a), z + 0.181 * sin(a)),
          0.038,
          0.024,
          pale,
          4,
        )
    for z in (0.303, 1.356):
      p.rod((0.924 * s, 0.863, z), (0.733 * s, 1.42, z - 0.082), 0.049, 0.046, soot, 5)
    p.cuboid((s * 0.882, 0.884, -0.704), (0.366, 0.137, 0.217), dark)
    p.rod((s * 0.593, 1.436, -0.163), (s * 0.593, 1.494, 1.774), 0.037, 0.037, wire, 6)
    p.cuboid((s * 0.626, 0.718, 2.232), (0.361, 0.15, 0.117), 0x88271E)
    p.cuboid((s * 0.621, 0.561, -2.256), (0.365, 0.141, 0.102), 0xA2B9BB)
    p.cuboid((0, 0.419, s * 2.149), (1.513, 0.391, 0.145), pale)
    p.cuboid((0, 0.36, s * 2.246), (1.472, 0.12, 0.117), dark)
    p.cuboid((0, 0.563, s * 2.269), (0.521, 0.146, 0.057), cream)
    z, w, h = section[0 if s == -1 else -1]
    p.plate((-w, 0.238, z), (-w, h, z), (w, h, z), (w, 0.238, z), pale)
  p.cuboid((0, 0.46, -2.294), (0.938, 0.237, 0.058), soot)
  p.cuboid((0, 0.506, -2.336), (0.46, 0.128, 0.024), cream)
  return p, g


def entrance():
  # Angled visitor shelter with a continuous dark window strip and a
  # cantilevered red fascia. Local estimate, no signs or trademarks.
  p, g, l = Part('Entry'), Part('EntryGlass'), Part('EntryLamp')
  p.cuboid((0, 0.125, 0), (9.418, 0.357, 16.428), 0x96948B)
  p.cuboid((0, 1.65, 0), (7.72, 3.387, 14.926), 0xAAA29A)
  for s in (-1, 1):
    for i in range(6):
      z = (i - 2.5) * 2.12
      g.cuboid((s * 3.891, 1.837, z), (0.11, 2.37, 2.079), 0x2C4951 if i in (0, 3, 4) else 0x4D6673)
      p.cuboid((s * 3.966, 1.763, z - 1.023), (0.167, 3.07, 0.126), wire)
      p.rod((s * 5.04, -1.65, z), (s * 5.04, 3.818, z), 0.093, 0.096, wire, 7)
      if i % 2:
        l.cuboid((s * 4.58, 3.572, z), (0.186, 0.043, 1.572), 0xFFF1C5)
    p.cuboid((s * 4.67, 3.675, 0), (2.86, 0.211, 17.822), soot)
    p.cuboid((s * 6.105, 3.933, 0), (0.201, 0.565, 17.893), 0x963827)
    p.cuboid((s * 6.131, 4.214, 0), (0.244, 0.075, 17.887), cream)
    p.cuboid((0, 3.934, s * 8.857), (12.213, 0.544, 0.22), dark)
    p.cuboid((0, 1.806, s * 7.47), (4.734, 2.343, 0.186), 0x425967)
    p.cuboid((s * 3.891, -1.58, 0), (0.66, 3.76, 15.11), dark)
    p.cuboid((0, -1.58, s * 7.42), (8.39, 3.76, 0.526), dark)
  p.cuboid((0, 3.748, 0), (11.38, 0.586, 17.56), 0x7D827F)
  for i in range(3):
    p.cuboid((1.783, 4.446, 3.14 * i - 3.14), (1.804, 0.847, 2.12), 0x8C9595)
    p.cuboid((1.163, 4.918, 3.14 * i - 3.14), (0.626, 0.232, 0.63), zinc)
  return p, g, l
