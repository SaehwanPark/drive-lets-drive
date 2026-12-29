"""Balusters, bridge lights and station stonework. Local X follows the cornice."""

from itertools import pairwise
from math import cos, pi, sin, tau

from forms import Part

cream = 0xD4C8B7
light = 0xE9E0CF
sand = 0xBCB3A4
soot = 0x766E62
iron = 0x2B373D
verdigris = 0x42706C
edge = 0x638F86
bronze = 0x93754F


def turned(p, profile, x=0, z=0, n=10):
  for (a, r, _), (b, s, tint) in pairwise(profile):
    p.rod((x, a, z), (x, b, z), r, s, tint, n, caps=False)


def parapet():
  p = Part('Balusters')
  # Each length scales along the rail. Never move the face of the coping.
  for a, b, w, tint in [
    (0, 0.119, 0.45, soot),
    (0.119, 0.214, 0.417, sand),
    (0.214, 0.284, 0.442, cream),
    (0.848, 0.902, 0.394, soot),
    (0.902, 0.954, 0.427, sand),
    (0.954, 1.053, 0.45, cream),
    (1.053, 1.08, 0.413, light),
  ]:
    p.cuboid((0, (a + b) * 0.5, 0), (3.75, b - a, w), tint)
  for sign in (-1, 1):
    p.cuboid((sign * 1.782, 0.57, 0), (0.186, 0.731, 0.404), cream)
    p.cuboid((sign * 1.667, 0.565, 0), (0.045, 0.571, 0.313), sand)
  # The heel swells, necks in and flares out into the coping.
  spool = [
    (0.28, 0.123, sand),
    (0.342, 0.124, cream),
    (0.39, 0.092, sand),
    (0.454, 0.125, cream),
    (0.532, 0.118, cream),
    (0.685, 0.068, sand),
    (0.764, 0.076, cream),
    (0.809, 0.113, light),
    (0.855, 0.111, sand),
  ]
  for i in range(-4, 5):
    turned(p, spool, i * 0.358, n=9)
  return [p]


def globes():
  p = Part('Standard')
  glass = Part('Globes')
  profile = [
    (0, 0.216, iron),
    (0.122, 0.22, iron),
    (0.195, 0.16, verdigris),
    (0.578, 0.138, iron),
    (0.643, 0.111, verdigris),
    (0.802, 0.075, iron),
    (2.785, 0.058, iron),
    (2.885, 0.148, verdigris),
    (2.964, 0.123, edge),
    (3.114, 0.076, iron),
    (3.751, 0.063, iron),
    (3.813, 0.111, edge),
    (3.884, 0.059, verdigris),
    (4.642, 0.034, iron),
  ]
  turned(p, profile, n=12)
  for i in range(8):
    a = i * tau / 8
    p.rod(
      (0.181 * cos(a), 0.1, 0.181 * sin(a)),
      (0.132 * cos(a), 0.583, 0.132 * sin(a)),
      0.02,
      0.014,
      iron,
    )
  for count, radius, height in [(8, 0.735, 3.582), (4, 0.46, 4.167), (1, 0, 4.776)]:
    for i in range(count):
      q = tau * (i + 0.5) / count
      x, z = cos(q) * radius, sin(q) * radius
      if radius:
        last = (0, height - 0.716, 0)
        for t in (0.25, 0.5, 0.68, 0.87, 1):
          end = (x * t, height - 0.707 + 0.461 * t + 0.28 * sin(pi * t * 0.835), z * t)
          p.rod(last, end, 0.033, 0.028, iron)
          last = end
        p.rod((0, height - 0.39, 0), (x, height - 0.293, z), 0.026, 0.02, iron)
      p.rod((x, height - 0.325, z), (x, height - 0.138, z), 0.046, 0.103, verdigris)
      p.rod((x, height - 0.146, z), (x, height - 0.107, z), 0.139, 0.139, iron)
      sphere = []
      for j in range(8):
        a = pi * (j / 7 - 0.5)
        sphere.append((height + sin(a) * 0.188, max(0.002, cos(a) * 0.169), 0xFDE8C7))
      turned(glass, sphere, x, z)
  return [p, glass]


def lantern():
  p = Part('Lantern')
  glass = Part('Opal')
  profile = [
    (0, 0.427, iron),
    (0.064, 0.427, iron),
    (0.119, 0.391, edge),
    (0.219, 0.32, verdigris),
    (0.293, 0.376, edge),
    (0.395, 0.351, iron),
  ]
  turned(p, profile, n=16)
  turned(
    p,
    [
      (1.275, 0.37, iron),
      (1.399, 0.371, iron),
      (1.428, 0.402, edge),
      (1.47, 0.395, edge),
      (1.49, 0.339, verdigris),
      (1.569, 0.084, edge),
      (1.595, 0.002, verdigris),
    ],
    n=16,
  )
  glass.rod((0, 0.365, 0), (0, 1.325, 0), 0.347, 0.347, 0xEFEFD5, 16)
  for i in range(16):
    a = tau * i / 16
    x, z = 0.365 * cos(a), 0.365 * sin(a)
    bottom = 1.268 if i % 2 else 0.346
    p.rod((x, bottom, z), (x, 1.413, z), 0.019, 0.023, verdigris)
  return [p, glass]


def capital():
  p = Part('Leaves')
  turned(
    p,
    [
      (0, 0.94, sand),
      (0.096, 1.051, sand),
      (0.161, 0.977, light),
      (0.66, 1.162, cream),
      (0.951, 1.315, sand),
      (1.059, 1.342, cream),
    ],
    n=24,
  )
  # Two overlapping rows of acanthus. A projecting tip reverses
  # below each rolled corner. Keep the underside shaded.
  for row in range(2):
    for i in range(12):
      a = tau * (i + row * 0.5) / 12

      def leaf(y, r, t, a=a, row=row):
        return (cos(a) * r - sin(a) * t, y + row * 0.349, sin(a) * r + cos(a) * t)

      leaves = [
        (0, 0.994, 0.074),
        (0.244, 1.13, 0.213),
        (0.511, 1.33, 0.167),
        (0.495, 1.475, 0.082),
        (0.416, 1.497, 0.019),
      ]
      for (y, r, w), (v, s, u) in pairwise(leaves):
        for side in (-1, 1):
          p.plate(
            leaf(y, r, w * side),
            leaf(v, s, u * side),
            leaf(v, s + 0.064, 0),
            leaf(y, r + 0.064, 0),
            light if side > 0 else sand,
            [0.66, 0.87, 1.16, 0.97],
          )
  for i in range(4):
    theta = pi * 0.25 + i * pi * 0.5
    for sign in (-1, 1):
      a = theta + sign * 0.109

      def spiral(t, a=a):
        s = 0.236 - 0.166 * t
        u = tau * t - 1.31
        r = 1.423 + cos(u) * s
        return (cos(a) * r, 0.925 + sin(u) * s, sin(a) * r)

      p.rod((1.065 * cos(a), 0.521, 1.065 * sin(a)), spiral(0), 0.113, 0.054, sand)
      for j in range(12):
        p.rod(spiral(j / 12), spiral((j + 1) / 12), 0.049, 0.052, cream)
  return [p]


def transom():
  p = Part('Transom')
  for x in (-0.845, 0.845):
    p.cuboid((x, 0, 0), (0.081, 1.54, 0.138), iron)
  for y in (-0.751, 0.751):
    p.cuboid((0, y, 0), (1.764, 0.079, 0.138), bronze)
  for k in (-1, 1):
    for j in range(4):
      x = (0.817 - j * 0.144) * k
      p.rod((x, 0.608, 0), (0, -0.331 - j * 0.127, 0), 0.03, 0.022, bronze, 5)
      p.rod((x, 0.61, 0), (x, 0.749, 0), 0.031, 0.031, iron, 5)
  p.cuboid((0, 0, 0.039), (0.072, 1.471, 0.116), bronze)
  return [p]


def components():
  return [parapet(), globes(), lantern(), capital(), transom()]


def exhibit(place):
  for k in (-1, 0, 1):
    place('Balusters', k * 3.75)
  place('Standard Globes', -1.875, 1.08)
  place('Lantern Opal', -4.396, 0, 1.012)
  place('Leaves', 1.377, 1.078, 0)
  place('Transom', 4.222, 1.859, 0)
  return (6.3, -16.667, 5.42), (0, 0, 2.491)
