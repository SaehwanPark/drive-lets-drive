"""Tapered woody skeletons and cambered terminal shoots. Game axes, metres."""

from math import cos, sin, tau

from forms import Part
from mathutils import Vector

UP = Vector((0, 1, 0))


def vector(angle, reach, height=0):
  return Vector((reach * cos(angle), height, reach * sin(angle)))


class Branches(Part):
  def __init__(self, name):
    super().__init__(name)
    self.normals = []

  def skin(self, corners, tint):
    points, uv, shades, orient = zip(*corners, strict=True)
    self.face(points, tint, uv, shades)
    self.normals.extend((n.x, -n.z, n.y) for n in orient)

  def finish(self, origin):
    obj = super().finish(origin)
    mesh = obj.data
    assert len(self.normals) == len(mesh.vertices)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.normals_split_custom_set_from_vertices(self.normals)
    return obj

  def limb(self, path, radii, tint, n=6, value=0.88, bark=False):
    assert len(path) == len(radii)
    tangent = Vector((1, 0.16, 0.12))
    prev = None
    length = 0
    for j, (p, r) in enumerate(zip(path, radii, strict=True)):
      before = path[max(0, j - 1)]
      after = path[min(j + 1, len(path) - 1)]
      length += (p - before).length
      axis = (after - before).normalized()
      cross = axis.cross(tangent).normalized()
      tangent = cross.cross(axis).normalized()
      ring = []
      for k in range(n + 1):
        a = tau * k / n
        side = cos(a) * tangent + sin(a) * cross
        relief = 0.056 * sin(5 * a + length * 0.7) + 0.028 * sin(3 * a + 1.3 * length)
        if bark and j <= 2:
          relief += 0.23 * cos(5 * a + 0.28 * j)
        normal = (side * (0.84 + relief) + UP * 0.16).normalized()
        point = p + side * (r * (1 + relief))
        uv = (tau * radii[0] * k / n / 1.83, length / 2.92)
        fade = min(1, 0.47 + 0.41 * length) if bark else 0.85 + 0.15 * j / (len(path) - 1)
        ring.append((point, uv, value * fade * (0.92 + 0.19 * side.y + relief * 0.7), normal))
        if prev and k:
          self.skin((prev[k - 1], prev[k], ring[k], ring[k - 1]), tint)
      prev = ring

  def spray(self, start, tip, span, twist, cell, tint, light, hang, curl):
    # Foliage maps follow the branch, rooted at the centre of its short
    # edge. Two folds along each axis let a fork turn away from the sun.
    axis = (tip - start).normalized()
    side = axis.cross(UP).normalized()
    rise = side.cross(axis).normalized()
    width = side * cos(twist) + rise * sin(twist)
    crown = Vector((axis.x, 0.83 + axis.y * 0.44, axis.z)).normalized()
    previous = None
    for u in [0, 0.51, 1]:
      drift = sin(u * 3.141593) * hang
      centre = start.lerp(tip, u) + UP * drift
      edge = []
      for j in [-1, 0, 1]:
        v = j * span * (0.28 + 0.39 * u - 0.16 * u * u)
        p = centre + width * v + rise * (curl * v * u) - UP * (j * j * 0.125 * span)
        a = (cell % 4 + 0.012 + u * 0.976) / 4
        b = 1 - (cell // 4 + 0.5 + j * 0.488) / 4
        normal = (crown + width * (0.67 * j) + UP * (0.33 * u - 0.028 * j)).normalized()
        shade = light * (0.61 + 0.385 * u - 0.079 * j * j + 0.063 * j)
        edge.append((p, (a, b), shade, normal))
      if previous:
        for k in [0, 1]:
          self.skin((previous[k], edge[k], edge[k + 1], previous[k + 1]), tint)
      previous = edge
