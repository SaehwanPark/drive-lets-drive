"""Curved sheet with real cutouts. Triangulate the parameter domain, then bend it."""

from itertools import pairwise
from math import ceil

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from metal import connect, mesh, normalized


def trace(corners, spacing):
  points = []
  for a, b in pairwise([*corners, corners[0]]):
    u, v = np.asarray(a), np.asarray(b)
    n = max(1, ceil(np.linalg.norm(v - u) / spacing))
    points.extend(np.linspace(u, v, n, endpoint=False))
  return np.asarray(points)


def softened(corners, radius, samples=6):
  """Quadratic blends at the corners of an opening. Radius is a tangent setback."""
  q = np.asarray(corners, dtype=float)
  k = np.broadcast_to(radius, len(q))[:, None]
  a = q + k * normalized(np.roll(q, 1, axis=0) - q)
  b = q + k * normalized(np.roll(q, -1, axis=0) - q)
  t = np.linspace(0, 1, samples + 1)[:, None]
  return np.concatenate(
    [(1 - t) ** 2 * l + 2 * t * (1 - t) * c + t * t * r for l, c, r in zip(a, q, b)]
  )


def ccw(poly):
  start = np.asarray(poly, dtype=float)
  stop = np.roll(start, -1, axis=0)
  area = np.sum(start[:, 0] * stop[:, 1] - start[:, 1] * stop[:, 0])
  return start if area > 0 else start[::-1].copy()


def triangulate(outline, holes, samples):
  points = []
  edges = []
  for path in [outline, *holes]:
    first = len(points)
    points.extend(ccw(path))
    edges.append(list(range(first, len(points))))
  points.extend(samples)
  verts, _, triangles, original, _, regions = delaunay_2d_cdt(
    [Vector(v) for v in points], [], edges, 1, 0.001, True
  )
  faces = [face for face, ids in zip(triangles, regions) if ids == [0]]
  keep = sorted({j for f in faces for j in f})
  remap = {j: i for i, j in enumerate(keep)}
  lookup = {src: remap[j] for j in keep for src in original[j]}
  boundary = [[lookup[j] for j in row] for row in edges]
  return np.array([verts[j] for j in keep]), [[remap[j] for j in face] for face in faces], boundary


def unit_normal(point, u, v):
  return np.cross(
    np.asarray(point(u + 0.12, v)) - point(u - 0.12, v),
    np.asarray(point(u, v + 0.12)) - point(u, v - 0.12),
  )


def panel(
  name,
  outer,
  holes,
  samples,
  point,
  toward,
  collection,
  surface="Enamel",
  *,
  hem=(1.25, 12),
  cut=(1.1, 8),
):
  uv, faces, bounds = triangulate(outer, holes, samples)
  p = np.asarray([point(u, v) for u, v in uv])
  n = normalized(np.array([unit_normal(point, u, v) for u, v in uv]))
  if np.mean(n, axis=0) @ toward < 0:
    n *= -1
    faces = [face[::-1] for face in faces]
    bounds = [row[::-1] for row in bounds]
  coords = list(p)
  normals = list(n)
  for i, row in enumerate(bounds):
    radius, depth = cut if i else hem
    if not radius:
      continue
    edge = row[::-1] if i else row
    a = p[edge]
    normal = n[edge]
    tangent = normalized(np.roll(a, -1, axis=0) - np.roll(a, 1, axis=0))
    outward = normalized(np.cross(tangent, normal))
    prev = edge
    for across, drop in ((0.5, 0.134 * radius), (0.866, 0.5 * radius), (1, radius), (0.96, depth)):
      new = list(range(len(coords), len(coords) + len(a)))
      faces.extend(connect(new, prev))
      coords.extend(a + radius * across * outward - drop * normal)
      normals.extend(
        np.sqrt(max(0, 1 - (across if across < 0.95 else 1) ** 2)) * normal + across * outward
      )
      prev = new
  ob = mesh(name, coords, faces, collection, surface)
  # A narrow reflection must cross a change in triangle density uninterrupted.
  shading = normalized(np.asarray(normals))
  shading = shading[:, [0, 2, 1]] * [1, -1, 1]
  ob.data.normals_split_custom_set_from_vertices(shading.tolist())
  return ob
