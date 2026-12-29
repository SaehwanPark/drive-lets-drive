"""Join only the boundaries that form a single pressing."""

import bmesh
import bpy
from kit import mount


def welded(tag, raw, mat, parent, relax=0):
  surface = bpy.data.meshes.new(tag)
  bm = bmesh.new()
  for obj in raw:
    data = obj.data
    bm.from_mesh(data)
    bpy.data.objects.remove(obj, do_unlink=True)
    if data.users == 0:
      bpy.data.meshes.remove(data)
  bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
  if relax:
    free = [v for v in bm.verts if not v.is_boundary]
    for _ in range(relax):
      bmesh.ops.smooth_vert(
        bm, verts=free, factor=0.53, use_axis_x=True, use_axis_y=True, use_axis_z=True
      )
  bm.normal_update()
  bm.to_mesh(surface)
  bm.free()
  surface.update()
  surface.materials.append(mat)
  return mount(tag, parent=parent, data=surface)
