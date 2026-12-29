"""Sections in the road frame of a 4205 mm early three-door.

The game centres the track between the axles, so the ends differ from
JAF JA-084 §209. The crown of each eyebrow still follows §204.
"""

from itertools import pairwise
from math import cos, pi, sin

from kit import material, mesh, rail, sheet

SIDES = ((-1, 'L'), (1, 'R'))
FRONT, REAR = -1.2, 1.2
CUT = -0.745
SHUT = 0.688
DECK = 1.851


def steps(n, lo=0.0, hi=1.0):
  return [lo + (hi - lo) * k / n for k in range(n + 1)]


def clamp(t):
  return min(1, max(0, t))


def curve(t):
  t = clamp(t)
  return (3 - 2 * t) * t * t


def point(a, b, t):
  return tuple(x + (y - x) * t for x, y in zip(a, b))


def section(x, points):
  for (a, u), (b, v) in pairwise(points):
    if x <= b:
      return u + (v - u) * clamp((x - a) / (b - a))
  return points[-1][1]


def smoke(name, tint, alpha, rough, metal):
  m = material(name, tint, rough, metal)
  m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = alpha
  m.diffuse_color = (*m.diffuse_color[:3], alpha)
  m.surface_render_method = 'DITHERED'
  return m


def finishes(m):
  # The car selector overrides Paint alone. The full-width mouldings,
  # bumpers, and lower doors stay dark on the red/black colour scheme.
  m['coat'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (
    0.562,
    0.026,
    0.011,
    1,
  )
  m['coat'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.282
  m.update(
    lower=material('Charcoal', 0x212223, 0.258, 0.227),
    brow=material('Brow', 0x1C1A1A, 0.358, 0.199),
    cover=material('Thermoplastic', 0x282932, 0.403, 0.075),
    cove=material('Recess', 0x101119, 0.682, 0.035),
    belt=material('Belt', 0x16161B, 0.348, 0.042),
    screen=smoke('Screen', 0x66818E, 0.157, 0.096, 0.136),
    pane=smoke('Window', 0x4F6467, 0.187, 0.103, 0.17),
    hatch=smoke('Backlight', 0x344149, 0.234, 0.125, 0.194),
    heater=material('Copper', 0x704936, 0.514, 0.30),
    milk=material('Rim face', 0xB4B4B2, 0.313, 0.72),
    iron=material('Iron casting', 0x515354, 0.494, 0.51),
    raw=material('Brushed', 0x939089, 0.365, 0.61),
    reveal=material('Edge trim', 0x716D69, 0.254, 0.58),
    boot=material('Wine', 0x502329, 0.622, 0.012),
    brick=material('Claret', 0x72242A, 0.83),
    velour=material('Cord', 0x62343A, 0.937),
    crown=material('Dash', 0x373742, 0.54),
    foam=material('Knee pad', 0x321E22, 0.519),
  )


def outline(name, polygon, delta, mat, parent, bevel=0):
  second = [tuple(a + b for a, b in zip(p, delta)) for p in polygon]
  n = len(polygon)
  faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
  for i in range(n):
    j = (i + 1) % n
    faces.append((i, i + n, j + n, j))
  return mesh(name, polygon + second, faces, mat, parent, closed=True, bevel=bevel)


def panel(name, outer, inner, mat, parent):
  # Borders around real apertures. Restore the edge returns before
  # smoothing the lip, with a face winding for the outer surface.
  n = len(outer)
  faces = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
  return mesh(name, outer + inner, faces, mat, parent)


def gasket(name, xyz, profile, mat, parent, *, flip=False):
  return sheet(
    name,
    [[xyz(x, y) for x, y in row] for row in profile],
    mat,
    parent,
    wrap=True,
    flip=flip,
  )


def softened(points, w=0.009, k=4):
  # Keep the straight sections between the tool radii.
  result = []
  for i, b in enumerate(points):
    a, c = points[i - 1], points[(i + 1) % len(points)]

    def foot(q, b=b):
      d = sum((x - y) ** 2 for x, y in zip(b, q)) ** 0.5
      return point(b, q, min(0.44, w / d))

    e, f = foot(a), foot(c)
    for t in steps(k):
      result.append(point(point(e, b, t), point(b, f, t), t))
  return result


def loop(name, positions, r, mat, parent):
  return rail(name, positions + positions[:1], r, mat, parent, steps=8)


def glass(name, project, corners, depth, mat, parent, *, flip=False):
  # Tessellate every pane to follow its own camber. Seam positions and
  # side normals are independent of the window regulator below it.
  a, b, c, d = corners
  grid = [
    [project(*point(point(a, b, u), point(d, c, u), v), depth) for u in steps(22)]
    for v in steps(13)
  ]
  mat.use_backface_culling = False
  return sheet(name, grid, mat, parent, flip=flip)


def oval(w, h, sides=48):
  return [(w * cos(t), h * sin(t)) for t in steps(sides, 0, 2 * pi)[:-1]]
