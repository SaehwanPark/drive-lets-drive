"""Independent stampings. The design surface ends at a rolled edge with a return."""

from itertools import pairwise

import bpy
import numpy as np
from mathutils import Vector
from stations import world


def group(name):
  groups = bpy.data.collections
  if name not in groups:
    bpy.context.scene.collection.children.link(groups.new(name))
  return groups[name]


def finish(name, rgb, metal, rough, coat=0.0):
  mat = bpy.data.materials.new(name)
  mat.diffuse_color = (*rgb, 1)
  mat.use_nodes = True
  inputs = mat.node_tree.nodes.get("Principled BSDF").inputs
  for key, value in (
    ("Base Color", (*rgb, 1)),
    ("Metallic", metal),
    ("Roughness", rough),
    ("Coat Weight", coat),
    ("Coat Roughness", 0.18),
  ):
    inputs[key].default_value = value
  return mat


def swatches():
  finish("Enamel", (0.155, 0.16, 0.168), 0.48, 0.228, 0.48)
  finish("Fold", (0.098, 0.107, 0.115), 0.28, 0.43)
  finish("Backing", (0.016, 0.018, 0.021), 0.0, 0.68)
  finish("Moulding", (0.032, 0.034, 0.038), 0.02, 0.41)
  finish("Brushed", (0.43, 0.45, 0.47), 0.82, 0.35)


def mesh(name, coords, faces, group_name, surface, *, smooth=True, parent=None):
  data = bpy.data.meshes.new(name)
  data.from_pydata([world(p) for p in coords], [], faces)
  data.update()
  data.materials.append(bpy.data.materials[surface])
  if smooth:
    data.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
  ob = bpy.data.objects.new(name, data)
  group(group_name).objects.link(ob)
  ob.parent = parent or bpy.data.objects.get("Body")
  return ob


def connect(a, b, loop=True):
  start = 0 if loop else 1
  return [(a[i - 1], a[i], b[i], b[i - 1]) for i in range(start, len(a))]


def normalized(v):
  return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rim(coords, faces, edge, normals, radius, depth):
  """Roll from tangent to the panel boundary. Outward extent stays at the given line."""
  ids = np.asarray(edge)
  line = coords[ids]
  n = normals[ids]
  along = normalized(np.roll(line, -1, axis=0) - line)
  across = normalized(np.cross(n, along))
  miter = normalized(across + np.roll(across, 1, axis=0))
  miter /= np.maximum(0.50, (across * miter).sum(axis=1, keepdims=True))
  coords[ids] = line + radius * miter
  last = edge
  rings = []
  for inset, drop in ((0.5, 0.134), (0.134, 0.5), (0, 1), (0.14, depth / radius)):
    row = list(range(len(coords) + len(rings), len(coords) + len(rings) + len(ids)))
    # The free edge must run opposite to the outer grid's boundary.
    faces.extend(connect(row, last))
    rings.extend(line + radius * (inset * miter - drop * n))
    last = row
  return rings


def patch(
  name, rows, toward, collection, surface="Enamel", *, roll=0, depth=8, wrap=False, closed=False
):
  """A tensor patch. Winding is fixed once in the middle, even on a curled lip."""
  p = np.array(rows, dtype=float)
  h, w, _ = p.shape
  du = (np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)) if wrap else np.gradient(p, axis=1)
  dv = np.gradient(p, axis=0)
  n = normalized(np.cross(du, dv))
  if n[h // 2, w // 2] @ np.array(toward) < 0:
    p, n = p[:, ::-1].copy(), -n[:, ::-1]
  grid = np.arange(w * h).reshape(h, w).tolist()
  faces = []
  for a, b in pairwise(grid):
    faces.extend(connect(a, b, wrap))
  if closed:
    if not wrap or roll:
      raise ValueError("caps require an open-ended tube")
    if closed is True or closed == "start":
      faces.append(grid[0][::-1])
    if closed is True or closed == "end":
      faces.append(grid[-1])
  coords = p.reshape(-1, 3)
  if roll:
    if wrap:
      raise ValueError("use separate section rings for a closed perimeter")
    edge = grid[0] + [r[-1] for r in grid[1:-1]] + grid[-1][::-1] + [r[0] for r in grid[-2:0:-1]]
    extra = rim(coords, faces, edge, n.reshape(-1, 3), roll, depth)
    coords = np.vstack((coords, extra))
  return mesh(name, coords, faces, collection, surface)


def guide(name, pt, parent, size=0.07):
  ob = bpy.data.objects.new(name, None)
  group("00 Datums").objects.link(ob)
  ob.parent = parent
  ob.location = world(pt) if pt is not None else Vector()
  ob.empty_display_size = size
  return ob


def reference_frame(spec, middle, ride):
  body = guide("Body", None, None)
  body["designation"] = "Skycrest GT-32"
  body["vehicle_id"] = spec["id"]
  for wheel in spec["wheels"]:
    x, y, z = wheel["center"]
    axle = guide(
      wheel["label"], (1000 * x, ride + 1000 * y, middle + 1000 * z), None, wheel["radius"]
    )
    axle.empty_display_type = "SPHERE"
    axle.empty_display_size = 0.042
    axle["tyre_radius"] = wheel["radius"]
    axle["tyre_width"] = wheel["width"]
  x, y, z = spec["cameras"]["Eye"]
  guide("DriverEye", (1000 * x, ride + 1000 * y, middle + 1000 * z), body)
