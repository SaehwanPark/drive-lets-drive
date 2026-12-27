"""Isolate the return at a rolled edge from the face it turns away from.
Keep the exact Blender tessellation, corner UVs and winding on both sides.
"""

import bpy


def crease(p, narrow):
  for o in p.children_recursive:
    if o.name not in ('ThroatL', 'ThroatR', 'FenderLEdge', 'FenderREdge'):
      continue
    d = o.data
    d.calc_loop_triangles()
    corners = [list(x.loops) for x in d.loop_triangles]
    normals = [c.vector.copy() for c in d.corner_normals]
    points = [v.co.copy() for v in d.vertices]
    tris = [[d.loops[i].vertex_index for i in row] for row in corners]
    uv = [v.uv.copy() for v in d.uv_layers.active.data]
    m = bpy.data.meshes.new(o.name + 'Surface')
    m.from_pydata(points, [], tris)
    m.materials.append(d.materials[0])
    layer = m.uv_layers.new(name='Surface')
    shading = []
    for poly, row in zip(m.polygons, corners):
      poly.use_smooth = narrow
      for i, j in zip(poly.loop_indices, row):
        layer.data[i].uv = uv[j]
        n = normals[j]
        shading.append(n if poly.normal.dot(n) > 0.29 else poly.normal.copy())
    if narrow:
      m.normals_split_custom_set(shading)
    m.update()
    o.data = m
    bpy.data.meshes.remove(d)
