"""Section arithmetic for the Blender kit. Points stay in the parent's frame."""

from itertools import pairwise
from math import copysign, cos, sin, tau

from kit import material, mesh


def samples(lo, hi, count):
  return [lo + (hi - lo) * k / count for k in range(count + 1)]


def clamp(value):
  return max(0, min(value, 1))


def smooth(value):
  u = clamp(value)
  return u * u * (3 - 2 * u)


def mix(a, b, u):
  return a + (b - a) * u


def blend(a, b, u):
  return tuple(mix(x, y, u) for x, y in zip(a, b, strict=True))


def stations(rows):
  """Monotone Hermite channels with local extrema kept on authored stations."""
  slopes = []
  for a, b in pairwise(rows):
    length = b[0] - a[0]
    if length <= 0:
      raise ValueError('Unordered sections')
    slopes.append(tuple((v - u) / length for u, v in zip(a[1:], b[1:], strict=True)))
  grads = [slopes[0]]
  for a, b in pairwise(slopes):
    grads.append(tuple(2 * u * v / (u + v) if u * v > 0 else 0 for u, v in zip(a, b)))
  grads.append(slopes[-1])

  def at(q):
    if q <= rows[0][0]:
      return rows[0][1:]
    if q >= rows[-1][0]:
      return rows[-1][1:]
    i = next(j for j, r in enumerate(rows[1:]) if r[0] >= q)
    a, b = rows[i : i + 2]
    h = b[0] - a[0]
    t = (q - a[0]) / h
    m = h * t * (1 - t)
    v = smooth(t)
    return tuple(
      mix(x, y, v) + m * mix(l, -r, t) for x, y, l, r in zip(a[1:], b[1:], grads[i], grads[i + 1])
    )

  return at


def closed(name, rows, mat, parent, *, soft=True, bevel=0):
  """Loft equal, cyclic contours. The two end rings are capped."""
  n = len(rows[0])
  if n < 3 or len(rows) < 2 or any(len(row) != n for row in rows):
    raise ValueError('Incomplete section ' + name)
  end = (len(rows) - 1) * n
  faces = [tuple(reversed(range(n))), tuple(range(end, end + n))]
  for k in range(0, end, n):
    for j in range(n):
      a = k + j
      b = k + (j + 1) % n
      faces.append((a, b, b + n, a + n))
  return mesh(
    name,
    [p for row in rows for p in row],
    faces,
    mat,
    parent,
    closed=True,
    smooth=soft,
    bevel=bevel,
  )


def oval(n=24, power=1):
  """Perimeter of an ellipse or filleted rectangle, without the repeated point."""

  def value(t):
    return copysign(abs(t) ** power, t) if abs(t) > 1e-9 else 0

  return [(value(cos(j * tau / n)), value(sin(j * tau / n))) for j in range(n)]


def glaze(name, tint, opacity, rough=0.092, metal=0.29):
  layer = material(name, tint, rough, metal)
  layer.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = opacity
  layer.surface_render_method = 'BLENDED'
  return layer
