from kit import mesh
from surface import steps, curve
from math import cos, sin, tau, copysign


def solid(name, rings, mat, parent, smooth=True, divided=False):
  n = len(rings[0])
  end = n * (len(rings) - 1)
  assert all(len(row) == n for row in rings)
  faces = [tuple(range(n)), tuple(range(end, end + n))]
  if divided:
    # Split a swept bridge at the centre and skin each end in short strips.
    faces = []
    for k in (0, end):
      faces.append((k, k + n - 1, k + n // 2, k + n // 2 - 1))
      for a, h in [(k, 1), (k + n - 1, -1)]:
        for row in [
          (0, 1, 17),
          (1, 2, 17),
          (2, 3, 17),
          (3, 16, 17),
          (3, 4, 16),
          (4, 15, 16),
          (4, 5, 15),
          (5, 6, 15),
          (6, 14, 15),
          (6, 7, 14),
          (7, 13, 14),
          (7, 8, 13),
          (8, 12, 13),
          (8, 9, 12),
          (9, 10, 12),
          (10, 11, 12),
        ]:
          faces.append(tuple(a + h * j for j in row))
  for i in range(0, end, n):
    for j in range(n):
      a = i + j
      b = i + (j + 1) % n
      faces.append((a, b, b + n, a + n))
  ob = mesh(name, [v for ring in rings for v in ring], faces, mat, parent, smooth=smooth, closed=True)
  if divided:
    for face in ob.data.polygons[:66]:
      face.use_smooth = False
    # The folded well has a steep return. A single planar projection
    # can collapse the short edge of that quad at full travel.
    uv = ob.data.uv_layers.active.data
    for face in ob.data.polygons[66:]:
      station, edge = divmod(face.index - 66, n)
      for index in face.loop_indices:
        row, v = divmod(ob.data.loops[index].vertex_index, n)
        uv[index].uv = ((edge + (v != edge)) / n, row / (len(rings) - 1))
  return ob


def pod(name, data, mat, parent, exp=0.64, count=56):
  at = curve(data)

  def power(v):
    return copysign(abs(v) ** exp, v)

  def row(z):
    x, w, y, r = at(z)
    return [(x + w * power(cos(a)), y + r * power(sin(a)), z) for a in steps(36, 0, tau)[:-1]]

  solid(name, [row(z) for z in steps(count, data[0][0], data[-1][0])], mat, parent)
  return at
