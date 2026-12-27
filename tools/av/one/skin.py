"""Form regular rings over a curved panel, keeping each lens in the parent surface."""

from kit import sheet, rail
from surface import steps, mix


def patch(name, p, at, outline, mat, normal, edge=None, radius=0.005, rounding=0.19, height=0.005):
  corners = []
  for j, (x, y) in enumerate(outline):
    left, right = outline[j - 1], outline[(j + 1) % len(outline)]
    for t in steps(5):
      a, b = rounding * (1 - t) ** 2, rounding * t * t
      corners.append(
        (x + a * (left[0] - x) + b * (right[0] - x), y + a * (left[1] - y) + b * (right[1] - y))
      )
  a, b = [sum(col) / len(outline) for col in zip(*outline)]
  rows = [[at(mix(a, x, t), mix(b, y, t), height) for x, y in corners] for t in steps(12, 0.045, 1)]
  from mathutils import Vector

  mid = len(rows) // 2
  o = Vector(rows[mid][0])
  n = (Vector(rows[mid][1]) - o).cross(Vector(rows[mid + 1][0]) - o)
  sheet(name, rows, mat, p, wrap=True, flip=n.dot(Vector(normal)) < 0)
  if edge:
    mode = p.get('finish')
    if mode == 'bead':
      from welting import bead

      bead(name + 'Rim', rows[-1] + rows[-1][:1], radius, edge, p)
    elif mode == 'lip':
      # A moulded lip projected back into the panel rather than a tube
      # that can turn inside out around the corner of a narrow lens.
      curve = [(1.012, -0.3), (1.004, 0.2), (0.98, 0.68), (0.932, 0.61), (0.905, -0.17)]
      strip = [
        [at(mix(a, x, d), mix(b, y, d), height + offset * radius) for x, y in corners]
        for d, offset in curve
      ]
      sheet(name + 'Rim', strip, edge, p, wrap=True, flip=n.dot(Vector(normal)) >= 0)
    else:
      rail(name + 'Rim', rows[-1] + rows[-1][:1], radius, edge, p)
  return rows


def crown(top, s):
  def pick(u, z, h=0):
    x, y, d = top(u, z)
    return s * x, y + h, d

  return pick


def face(top, s, z, shift):
  # The ends bow along the same centre-to-outside curve as the body.
  def pick(x, y, d=0):
    return s * x, y, z + shift(x) + (1 if z > 0 else -1) * d

  return pick
