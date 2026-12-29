"""Section utilities for this car's castings, tubing and air openings."""

from itertools import pairwise
from math import cos, pi, sin

from kit import mesh, rail


def envelope(name, rings, mat, parent, fillet=0, smooth=True):
  n = len(rings[0])
  if not all(len(loop) == n for loop in rings):
    raise ValueError(name)
  faces = [[j for j in range(n - 1, -1, -1)]]
  for i in range(len(rings) - 1):
    a = i * n
    for k in range(n):
      x, y = a + k, a + (k + 1) % n
      faces.append((x, y, y + n, x + n))
  b = (len(rings) - 1) * n
  faces.append([b + j for j in range(n)])
  return mesh(
    name,
    [p for r in rings for p in r],
    faces,
    mat,
    parent,
    smooth=smooth,
    closed=True,
    bevel=fillet,
  )


def hoop(name, path, radius, mat, parent, steps=8):
  return rail(name, [*path, path[0]], radius, mat, parent, steps=steps)


def boxpath(u, v, ru, rv, a=0.004, b=None, steps=4):
  if b is None:
    b = a
  a, b = min(a, ru * 0.992), min(b, rv * 0.992)
  for i in range(4):
    t = pi * i / 2
    p = u + (ru - a) * (1 if i in (0, 3) else -1)
    q = v + (rv - b) * (1 if i < 2 else -1)
    for j in range(steps + 1):
      yield p + a * cos(t + j * pi / (2 * steps)), q + b * sin(t + j * pi / (2 * steps))


def linear(records, t):
  for prev, current in pairwise(records):
    if t <= current[0]:
      f = max(0, (t - prev[0]) / (current[0] - prev[0]))
      return tuple(a + (b - a) * f for a, b in zip(prev[1:], current[1:]))
  return tuple(records[-1][1:])


def run(a, b, n):
  return [a + (b - a) * i / n for i in range(n + 1)]
