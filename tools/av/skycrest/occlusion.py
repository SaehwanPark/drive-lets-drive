"""Diffuse visibility from the assembled, opaque first-party surfaces.

Only a scalar travels with the mesh. The source colour field, light direction,
rear lamp flux, transmitted light and moving ground shadow remain independent.
"""

from math import cos, pi, sin, sqrt

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Exclude markings and emitters. In particular, no brake intensity or dial
# backing rides on data that was measured with a particular switch state.
SKIP = {
  "Stop",
  "Head",
  "Reverse",
  "Indicator",
  "Ivory",
  "Dial red",
  "Needle",
  "Filter green",
  "Filter blue",
  "Mask",
  "Instrument",
  "Ground",
  "Heater",
  "Silvering",
  "Inset lettering",
  "Red shield",
  "Leather thread",
  "Thread",
  "Emboss",
  "Road rubber",
  "Sidewall",
  "Rotating steel",
  "Seal rubber",
}


def directions(count=96):
  # The same equal-area sequence for adjacent vertices. Cosine weighting
  # suppresses near-tangent rays and avoids an arbitrary tangent seam.
  for i in range(count):
    z = (i + 0.5) * 2 / count - 1
    r = sqrt(1 - z * z)
    a = i * pi * (3 - sqrt(5))
    yield Vector((r * cos(a), r * sin(a), z))


def tree(objects):
  vertices = []
  faces = []
  for ob in objects:
    data = ob.data
    coords = np.empty(len(data.vertices) * 3, np.float32)
    data.vertices.foreach_get("co", coords)
    t = np.asarray(ob.matrix_world)
    data.calc_loop_triangles()
    index = np.empty(len(data.loop_triangles) * 3, np.int32)
    data.loop_triangles.foreach_get("vertices", index)
    faces.extend((index.reshape(-1, 3) + len(vertices)).tolist())
    vertices.extend((coords.reshape(-1, 3) @ t[:3, :3].T + t[:3, 3]).tolist())
  return BVHTree.FromPolygons(vertices, faces, all_triangles=True)


def diffuse(cast, rays, position, normal):
  n = Vector(normal).normalized()
  p = Vector(position) + n * 0.00041
  total = blocked = 0
  for d in rays:
    weight = n.dot(d)
    if weight <= 0:
      continue
    total += weight
    distance = cast(p, d, 0.62)[3]
    if distance is not None:
      contact = 1 / (1 + distance * 28)
      bounce = max(0, 1 - distance / 0.62)
      blocked += weight * (0.62 * contact + 0.38 * bounce)
  return 1 - 0.89 * blocked / total if total else 1


def soften(points, normals, triangles, value):
  # Average only over a smooth, connected surface. Narrow returns retain
  # their own values at a weld, a wheel recess or the lip of a louvre.
  a, b = triangles.ravel(), triangles[:, [1, 2, 0]].ravel()
  delta = points[a] - points[b]
  near = 1 / (1 + 2900 * np.sum(delta * delta, axis=1))
  smooth = np.clip((np.sum(normals[a] * normals[b], axis=1) - 0.87) / 0.13, 0, 1)
  w = near * smooth

  def gather(field):
    return np.bincount(a, weights=w * field[b], minlength=len(field)) + np.bincount(
      b, weights=w * field[a], minlength=len(field)
    )

  count = gather(np.ones_like(value))
  for _ in range(2):
    value = (value * 3 + gather(value)) / (3 + count)
  return value


class Visibility:
  def __init__(self, glass):
    self.exempt = set(glass) | SKIP
    self.rays = list(directions())
    self.wheels = {}
    opaque = []
    self.rotors = {}
    for ob in bpy.context.scene.objects:
      if ob.type != "MESH" or ob.active_material.name in glass:
        continue
      if ob.parent.name.startswith("Spin_"):
        self.rotors.setdefault(ob.parent.name, []).append(ob)
      else:
        opaque.append(ob)
    self.fixed = tree(opaque)

  def apply(self, ob, attrs, triangles, frame):
    if ob.active_material.name in self.exempt:
      return
    # A turning spoke cannot carry a fixed shadow from the calliper, arch
    # or ground. Use only that rotating assembly as an occluder.
    key = ob.parent.name
    if key in self.rotors and key not in self.wheels:
      self.wheels[key] = tree(self.rotors[key])
    cast = self.wheels.get(key, self.fixed).ray_cast
    points = attrs["POSITION"] @ frame[:3, :3].T + frame[:3, 3]
    normals = attrs["NORMAL"] @ frame[:3, :3].T
    v = np.array([diffuse(cast, self.rays, p, n) for p, n in zip(points, normals)])
    ambient = soften(points, normals, triangles, v)
    if not np.all((ambient >= 0) & (ambient <= 1.000001)):
      raise ValueError("Invalid visibility on " + ob.name)
    source = attrs.get("COLOR_0", np.ones(3))
    attrs["COLOR_0"] = np.rint(ambient[:, None] * source * 255) / 255
