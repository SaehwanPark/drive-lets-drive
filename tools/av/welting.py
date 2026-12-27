"""Two ways of terminating the aperture on its local tangent surface."""

from math import ceil
from mathutils import Vector
from kit import sheet, rail


def bead(name, path, r, tint, parent):
  # Sample by arc length before smoothing. Bare section stations bunch up
  # at the point of the quarter light and can reverse the inside normals.
  edges = [(Vector(a), Vector(b)) for a, b in zip(path, path[1:])]
  run = [(a, b, (b - a).length) for a, b in edges if (b - a).length > 1e-6]
  length = sum(d for a, b, d in run)
  n = ceil(length / (r * 1.44))
  j = 0
  samples = []
  start = 0
  for k in range(n):
    at = length * k / n
    while start + run[j][2] < at:
      start += run[j][2]
      j += 1
    a, b, d = run[j]
    samples.append(a.lerp(b, (at - start) / d))
  for _ in range(3):
    samples = [(samples[i - 1] + v * 2 + samples[(i + 1) % n]) / 4 for i, v in enumerate(samples)]
  rail(name, samples + samples[:1], r * 0.81, tint, parent, steps=12)


def gasket(name, path, r, tint, parent):
  # A broad flat strip along the glass or intake with a convex centre seam.
  pts = [Vector(path[0])]
  for u in path[1:-1]:
    q = Vector(u)
    if (pts[-1] - q).length > r * 2.1:
      pts.append(q)
  if (pts[-1] - pts[0]).length < r * 2.1:
    pts.pop()
  h = 1 if pts[0].x > 0 else -1
  rows = []
  for i, v in enumerate(pts):
    tangent = (pts[(i + 1) % len(pts)] - pts[i - 1]).normalized()
    axis = Vector((h, 0, 0))
    normal = axis.cross(tangent).normalized()
    rows.append(
      [
        v + axis * dx + normal * dy
        for dx, dy in [(-0.002, -r), (0.004, -0.91 * r), (0.006, 0), (0.004, 0.91 * r), (-0.002, r)]
      ]
    )
  sheet(name, rows + rows[:1], tint, parent, flip=True)
