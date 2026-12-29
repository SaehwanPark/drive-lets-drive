"""Small surface operations in the vehicle frame, in metres.

Each transverse row shares its edge points with the next row. The unit
normal supplied by the caller disambiguates the winding of mirrored parts.
"""

from itertools import pairwise
from math import cos, sin, tau

from kit import mesh, rail, sheet
from mathutils import Vector


def span(a, b, n):
  return [a + (b - a) * (i / n) for i in range(n + 1)]


def mix(a, b, t):
  return a + (b - a) * t


def profile(*keys):
  """Shape-preserving cubic for a pressed section, including flat ledges."""
  slopes = [(v - y) / (u - x) for (x, y), (u, v) in pairwise(keys)]
  tangents = [slopes[0]]
  for a, b in pairwise(slopes):
    tangents.append(2 * a * b / (a + b) if a * b > 0 else 0)
  tangents.append(slopes[-1])

  def at(x):
    if x <= keys[0][0]:
      return keys[0][1]
    for i in range(len(keys) - 1):
      x0, y0 = keys[i]
      x1, y1 = keys[i + 1]
      if x <= x1:
        w = x1 - x0
        t = (x - x0) / w
        arc = (1 - t) * tangents[i] - t * tangents[i + 1]
        return mix(y0, y1, t * t * (3 - 2 * t)) + w * t * (1 - t) * arc
    return keys[-1][1]

  return at


def patch(name, rows, mat, parent, normal, *, wrap=False, smooth=True):
  i = (len(rows) - 1) // 2
  j = (len(rows[0]) - 1) // 2
  p = Vector(rows[i][j])
  across = Vector(rows[i][j + 1]) - p
  along = Vector(rows[i + 1][j]) - p
  flip = across.cross(along).dot(normal) < 0
  return sheet(name, rows, mat, parent, flip=flip, wrap=wrap, smooth=smooth)


def grid(name, fn, u, v, mat, parent, normal, **kwargs):
  return patch(name, [[fn(x, y) for x in u] for y in v], mat, parent, normal, **kwargs)


def ellipse(name, center, radii, mat, parent, *, steps=30, rings=14):
  # Latitude rings with a single vertex at each pole.
  a, b, c = radii
  vertices, faces = [(0, -b, 0)], []
  for j in range(1, rings):
    t = (j / rings - 0.5) * tau * 0.5
    for i in range(steps):
      angle = i * tau / steps
      vertices.append((a * cos(t) * cos(angle), b * sin(t), c * cos(t) * sin(angle)))
      k, l = 1 + (j - 1) * steps + i, 1 + (j - 1) * steps + (i + 1) % steps
      if j > 1:
        faces.append((k - steps, l - steps, l, k))
      else:
        faces.append((0, l, k))
      if j == rings - 1:
        faces.append((k, l, 1 + (rings - 1) * steps))
  vertices.append((0, b, 0))
  return mesh(name, vertices, faces, mat, parent, center=center, closed=True, smooth=True)


def inset(box, margin):
  x0, x1, y0, y1 = box
  return x0 + margin, x1 - margin, y0 + margin, y1 - margin


def round_box(box, power, u, v):
  # Rays leave the middle of the box and meet a superellipse. Square outer
  # corners and rounded inner corners thus share corresponding edge samples.
  radius = max(abs(u), abs(v))
  if power and radius:
    scale = radius / (abs(u) ** power + abs(v) ** power) ** (1 / power)
    u, v = u * scale, v * scale
  x0, x1, y0, y1 = box
  return mix(x0, x1, (u + 1) / 2), mix(y0, y1, (v + 1) / 2)


def perimeter(fn, box, power, depth=0, n=16):
  sides = [lambda t: (t, -1), lambda t: (1, t), lambda t: (-t, 1), lambda t: (-1, -t)]
  return [
    fn(*round_box(box, power, *side(t)), depth) for side in sides for t in span(-1, 1, n)[:-1]
  ]


def bead(name, fn, box, power, depth, radius, mat, parent, n=16):
  loop = perimeter(fn, box, power, depth, n)
  return rail(name, loop + loop[:1], radius, mat, parent, steps=8)


def pad(name, fn, box, power, depth, mat, parent, normal, n=16):
  axis = span(-1, 1, n)
  return grid(
    name,
    lambda u, v: fn(*round_box(box, power, u, v), depth),
    axis,
    axis,
    mat,
    parent,
    normal,
  )


def stamping(name, fn, rings, mat, parent, normal, n=16):
  """Join a rectangular margin to a curved land or a recessed opening."""
  rows = []
  before = None
  for box, power, depth in rings:
    loop = perimeter(lambda u, v, d: (u, v, d), box, power, depth, n)
    if before is not None:
      distance = max(max(abs(a - b) for a, b in zip(p, q)) for p, q in zip(before, loop))
      count = min(n, max(1, int(distance * 46)))
      for t in span(0, 1, count)[1:-1]:
        rows.append([fn(*(mix(a, b, t) for a, b in zip(p, q))) for p, q in zip(before, loop)])
    rows.append([fn(*p) for p in loop])
    before = loop
  return patch(name, rows, mat, parent, normal, wrap=True)


def scallop(name, fn, outer, hole, power, depth, face, liner, parent, normal, n=16):
  # The three rolled steps give the same radius at both edges of the cut.
  stamping(
    name,
    fn,
    [
      (outer, 0, 0),
      (inset(hole, -0.006), power, 0),
      (hole, power, -0.002),
      (inset(hole, 0.003), power, -0.006),
    ],
    face,
    parent,
    normal,
    n,
  )
  inner = inset(hole, 0.009)
  stamping(
    name + 'Return',
    fn,
    [(inset(hole, 0.003), power, -0.006), (inner, power, -depth)],
    liner,
    parent,
    normal,
    n,
  )
  pad(name + 'Well', fn, inner, power, -depth, liner, parent, normal, n)
  return inner
