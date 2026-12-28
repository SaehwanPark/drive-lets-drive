"""Surface nets for continuous castings and leather wraps across spoke junctions."""

from itertools import product

import numpy as np
from metal import mesh, normalized


def blend(a, b, radius):
  h = np.maximum(0, radius - np.abs(a - b)) / radius
  return np.minimum(a, b) - radius * h * h * 0.25


def casting(name, frame, field, bounds, step, group, surface):
  # A single cell point shared by the neighbouring crossing edges. Use a
  # Hermite projection for the final position and the original field gradient
  # for shading. The positive half of the field faces outward.
  start = np.array([u for u, v in bounds])
  axes = [np.arange(a, b + step, step, dtype=np.float32) for a, b in bounds]
  values = field(*np.ix_(*axes))
  negative = values < 0.0
  shape = np.array(negative.shape) - 1
  active = np.zeros(shape, bool)
  base = negative[:-1, :-1, :-1]
  corners = list(product((0, 1), repeat=3))
  for x, y, z in corners[1:]:
    active |= base != negative[x : x + shape[0], y : y + shape[1], z : z + shape[2]]
  index = np.argwhere(active)
  ids = np.full(shape, -1, dtype=np.int32)
  ids[active] = np.arange(len(index))
  totals = np.zeros((len(index), 3))
  weights = np.zeros(len(index))
  faces = []
  eye = np.eye(3, dtype=int)
  for k, unit in enumerate(eye):
    u, v = eye[(k + 1) % 3], eye[(k + 2) % 3]
    for du, dv in product((0, 1), repeat=2):
      a = index + u * du + v * dv
      b = a + unit
      f = values[tuple(a.T)]
      g = values[tuple(b.T)]
      hit = (f < 0) != (g < 0)
      alpha = f[hit] / (f[hit] - g[hit])
      totals[hit] += a[hit] + alpha[:, None] * unit
      weights[hit] += 1
      if du or dv:
        continue
      p = a[hit]
      ring = np.stack([ids[tuple((p - shift).T)] for shift in (0, u, u + v, v)], axis=1)
      assert np.all(ring >= 0), name + " does not fit in the casting volume"
      flip = f[hit] >= 0
      ring[flip] = ring[flip][:, ::-1]
      faces.extend(ring.tolist())
  pts = start + step * (totals / weights[:, None])
  eps = eye * step * 0.17

  def normal(p):
    return np.stack(
      [(field(*(p + d).T) - field(*(p - d).T)) / (2 * step * 0.17) for d in eps], axis=1
    )

  grad = normal(pts)
  pts -= grad * (field(*pts.T) / np.maximum(0.1, (grad * grad).sum(axis=1)))[:, None]
  n = normalized(normal(pts) @ frame.axes)
  if np.linalg.det(frame.axes) < 0:
    faces = [f[::-1] for f in faces]
  ob = mesh(name, frame.centre + pts @ frame.axes, faces, group, surface)
  ob.data.normals_split_custom_set_from_vertices((n[:, [0, 2, 1]] * [1, -1, 1]).tolist())
  return ob
