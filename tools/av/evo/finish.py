"""Partition the swept body by pigment without duplicate surfaces or material groups."""

import bpy
from kit import mesh, block, rail
from arches import HANDS, fin
from math import sin, pi
from surface import steps


def panels(p):
  for ob in list(p.children_recursive):
    if ob.type != 'MESH' or len(ob.data.materials) == 1:
      continue
    original = ob.data
    original.calc_loop_triangles()
    name = ob.name
    ob.name = 'Cut' + name
    for idx, mat in enumerate(original.materials):
      chosen = [tri for tri in original.loop_triangles if tri.material_index == idx]
      if not chosen:
        continue
      points = {}
      faces = []
      for tri in chosen:
        faces.append(tuple(points.setdefault(n, len(points)) for n in tri.vertices))
      coords = [tuple(original.vertices[n].co) for n in points]
      xyz = [(x, z, -y) for x, y, z in coords]
      new = mesh(name if not idx else name + str(idx) + mat.name, xyz, faces, mat, ob.parent, smooth=True)
      for face, tri in zip(new.data.polygons, chosen, strict=True):
        old = original.polygons[tri.polygon_index]
        face.use_smooth = old.use_smooth
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(original)


def liner(p, m, name, s, axle, width):
  leading = axle < 0
  radius = 0.412 if leading else 0.392

  def height(a):
    return 0.393 + 0.389 * max(0, 1 - abs(a) ** 2.4) ** (1 / 2.4)

  points = [(height(sin(a)), axle + radius * sin(a)) for a in steps(87, -pi / 2, pi / 2)]
  # Stay inside even the inboard shoulder at full lock.
  inner = 0.431 if leading else 0.552
  outline = [(0.118, axle - radius - 0.022)] + points + [(0.116, axle + radius + 0.022)]
  fin(name + 'Tub', s * inner, 0.012, outline, m['carbon'], p, 0.0012)
  rail(name + 'Lip', [(s * (width(z)[1] - 0.005), y + 0.005, z) for y, z in outline], 0.0048, m['seal'], p)
  if leading:
    fin(
      name + 'Skirt',
      s * 0.423,
      0.024,
      [(0.215, -2.023), (0.536, -1.973), (0.571, -1.142), (0.213, -0.938)],
      m['graphite'],
      p,
      0.009,
    )
  else:
    fin(
      name + 'Gusset',
      s * 0.543,
      0.031,
      [(0.142, 0.982), (0.515, 0.977), (0.585, 1.761), (0.424, 2.084), (0.164, 2.069)],
      m['dark'],
      p,
      0.008,
    )


def dress(p, m, openings):
  for s, k in HANDS:
    # Carbon trailing edge, lip shadow, brake surround and sill hardware.
    for j in range(3):
      block(
        'Step' + k + str(j),
        (s * (0.864 - 0.043 * j), 0.404 + 0.036 * j, 0.721),
        (0.026, 0.085, 0.259),
        m['liner'],
        p,
        0.011,
        (-0.28, 0.094, 0),
      )
    for j in range(6):
      block(
        'Eyelet' + k + str(j),
        (s * 0.942, 0.138 + 0.113 * j, 2.135),
        (0.01, 0.009, 0.012),
        m['rim'],
        p,
        0.003,
      )
    fin(
      'Lower' + k,
      s * 0.864,
      0.104,
      [(0.053, -2.327), (0.113, -2.302), (0.132, -1.958), (0.055, -1.896)],
      m['graphite'],
      p,
      0.006,
    )
    rail(
      'Hose' + k,
      [
        (s * 0.515, 0.282, -2.289),
        (s * 0.611, 0.316, -2.377),
        (s * 0.766, 0.311, -2.369),
        (s * 0.818, 0.279, -2.312),
      ],
      0.007,
      m['gasket'],
      p,
    )
    block('Corner' + k + 'End', (s * 0.9, 0.374, 2.214), (0.057, 0.261, 0.074), m['gloss'], p, 0.021)
    block('FinEdge' + k, (s * 0.921, 0.609, 2.262), (0.025, 0.093, 0.054), m['graphite'], p, 0.012)
    if openings:
      fin(
        'Port' + k,
        s * 0.82,
        0.127,
        [(0.242, -0.651), (0.43, -0.594), (0.413, -0.341), (0.311, -0.222)],
        m['gasket'],
        p,
        0.011,
      )
      for i in range(3):
        rail(
          'Vane' + k + str(i),
          [(s * 0.867, 0.293 + i * 0.042, -0.593), (s * 0.86, 0.332 + i * 0.036, -0.431)],
          0.009,
          m['spine'],
          p,
        )
    block('Lid' + k, (s * 0.471, 0.497, 1.061), (0.129, 0.056, 0.18), m['carbon'], p, 0.013, (-0.34, 0, 0))
  block('BoxTail', (0, 0.351, 2.133), (0.437, 0.162, 0.051), m['graphite'], p, 0.024)
  block('TailDot', (0, 0.418, 2.162), (0.126, 0.037, 0.016), m['lacquer'], p, 0.007)
  for i in range(-4, 5):
    block('Rain' + str(i), (0.012 * i, 0.419, 2.17), (0.008, 0.023, 0.008), m['run'], p, 0.002)
