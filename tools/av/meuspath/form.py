"""Section utilities for this car's castings, tubing and air openings."""

from itertools import pairwise
from math import cos, pi, sin

from kit import mesh, rail, sheet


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


def xyz(p):
  return tuple(0.001 * c for c in p)


def curve(rows, z):
  """Cubic Hermite with zero derivative at the two fender crests."""
  if z <= rows[0][0]:
    return rows[0][1:]
  if z >= rows[-1][0]:
    return rows[-1][1:]
  i = next(j for j in range(len(rows) - 1) if rows[j + 1][0] >= z)
  a, b = rows[i], rows[i + 1]
  t = (z - a[0]) / (b[0] - a[0])

  def slope(k, j):
    left, right = rows[max(k - 1, 0)], rows[min(k + 1, len(rows) - 1)]
    v = rows[k][j]
    if (v - left[j]) * (right[j] - v) <= 0:
      return 0
    return (right[j] - left[j]) / (right[0] - left[0])

  return tuple(
    a[j]
    + (b[j] - a[j]) * t * t * (3 - 2 * t)
    + (b[0] - a[0]) * t * (1 - t) * ((1 - t) * slope(i, j) - t * slope(i + 1, j))
    for j in range(1, len(a))
  )


def ease(lo, hi, t):
  k = max(0, min(1, (t - lo) / (hi - lo)))
  return k * k * (3 - 2 * k)


def skin(name, rows, mat, parent, flip=False, wrap=False, both=False, smooth=True):
  obj = sheet(
    name, [[xyz(p) for p in row] for row in rows], mat, parent, flip=flip, wrap=wrap, smooth=smooth
  )
  if both:
    mat.use_backface_culling = False
  return obj


def seam(name, path, r, mat, parent, n=8):
  return rail(name, [xyz(p) for p in path], r * 0.001, mat, parent, steps=n)


def molded(name, rings, m, parent, e=0, smooth=True):
  return envelope(name, [[xyz(p) for p in row] for row in rings], m, parent, e * 0.001, smooth)


def outer(a, b, t):
  return tuple(x + t * (y - x) for x, y in zip(a, b))


def centre(obj):
  # Match dynamic lamp and pointer nodes to the centre of their actual mesh.
  from mathutils import Vector

  c = sum((p.co for p in obj.data.vertices), Vector()) / len(obj.data.vertices)
  obj.location += c
  for p in obj.data.vertices:
    p.co -= c
  return obj


def tint(m, opacity):
  m.diffuse_color = (*m.diffuse_color[:3], opacity)
  m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = opacity
  m.surface_render_method = 'DITHERED'
  return m
