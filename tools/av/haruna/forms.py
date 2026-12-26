"""Local metres. X points out of the roadway, Y up, Z along the next section."""

from math import sin, cos, tau
import bpy
from mathutils import Vector


def tone(rgb, k=1):
  return tuple(min(1, ((rgb >> b & 255) / 255) ** 2.2 * k) for b in (16, 8, 0)) + (1,)


class Part:
  def __init__(self, name):
    self.name = name
    self.points = []
    self.faces = []
    self.colors = []
    self.uv = []

  def face(self, p, tint, uv=None, shade=1):
    start = len(self.points)
    self.points.extend((x, -z, y) for x, y, z in p)
    self.faces.append(tuple(range(start, start + len(p))))
    for i, (x, y, z) in enumerate(p):
      self.colors.append(tone(tint, shade[i] if isinstance(shade, (tuple, list)) else shade))
      self.uv.append((z + 0.62 * x, y + 0.16 * x) if uv is None else uv[i])

  def plate(self, a, b, c, d, tint, shade=1):
    self.face([a, b, c, d], tint, shade=shade)

  def cuboid(self, center, size, color, brightness=1):
    def at(x, y, z):
      return Vector(center) + Vector((x * size[0], y * size[1], z * size[2])) * 0.5

    pts = [
      at(-1, -1, -1),
      at(-1, -1, 1),
      at(-1, 1, 1),
      at(-1, 1, -1),
      at(1, -1, -1),
      at(1, -1, 1),
      at(1, 1, 1),
      at(1, 1, -1),
    ]
    for idx, value in [
      ((0, 1, 2, 3), 1),
      ((4, 7, 6, 5), 0.85),
      ((0, 4, 5, 1), 0.53),
      ((2, 6, 7, 3), 1.14),
      ((0, 3, 7, 4), 0.82),
      ((1, 5, 6, 2), 0.88),
    ]:
      self.face([pts[i] for i in idx], color, shade=brightness * value)

  def rod(self, a, b, r, s, color, n=7, shade=1, caps=False):
    v = Vector(b) - Vector(a)
    ax = v.normalized()
    ux = ax.cross(Vector((1, 0, 0) if abs(ax.x) < 0.85 else (0, 1, 0))).normalized()
    uy = ax.cross(ux)
    ring = [cos(tau * j / n) * ux + sin(tau * j / n) * uy for j in range(n)]
    near = [Vector(a) + t * r for t in ring]
    far = [Vector(b) + t * s for t in ring]
    for j in range(n):
      i = j - 1
      k = shade * (0.8 + 0.2 * ring[j].y)
      self.plate(near[i], near[j], far[j], far[i], color, [0.83 * k, 0.83 * k, k, k])
    if caps:
      self.face(near[::-1], color, shade=shade)
      self.face(far, color, shade=shade)

  def spray(self, base, tip, width, color, angle, shade):
    # The foliage atlas grows along U. A second, tipped plane catches light
    # where the first is seen edge-on.
    a, b = Vector(base), Vector(tip)
    axis = (b - a).normalized()
    side = axis.cross(Vector((0, 1, 0))).normalized()
    up = axis.cross(side)
    cross = (side * cos(angle) + up * sin(angle)) * width / 2
    self.face(
      [a - cross, a + cross, b + cross, b - cross],
      color,
      [(0, 1), (0, 0), (1, 0), (1, 1)],
      [shade * 0.65, shade * 0.78, shade, shade * 1.1],
    )

  def finish(self, origin):
    m = bpy.data.meshes.new(self.name)
    m.from_pydata(self.points, [], self.faces)
    m.update()
    assert not m.validate(), self.name
    assert min(f.area for f in m.polygons) > 1e-10, self.name
    uv = m.uv_layers.new(name='Surface')
    uv.data.foreach_set('uv', [v for p in self.uv for v in p])
    ca = m.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    ca.data.foreach_set('color', [v for c in self.colors for v in c])
    m.color_attributes.active_color = ca
    mat = bpy.data.materials.new(self.name)
    mat.use_nodes = True
    opt = mat.node_tree
    pigment = opt.nodes.new('ShaderNodeVertexColor')
    pigment.layer_name = 'Pigment'
    pigment.location = (-445, 200)
    opt.links.new(pigment.outputs['Color'], opt.nodes.get('Principled BSDF').inputs['Base Color'])
    m.materials.append(mat)
    obj = bpy.data.objects.new(self.name, m)
    bpy.context.collection.objects.link(obj)
    obj.location = (origin[0], -origin[2], origin[1])
    obj['anchor'] = 'module origin, metres'
    return obj
