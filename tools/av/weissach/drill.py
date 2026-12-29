"""Closed polar sectors surrounding real through holes on wheels and brake discs."""

from math import cos, pi, sin, tau

from kit import mesh


def lattice(
  name,
  parent,
  tint,
  side,
  count,
  inner,
  outer,
  phase,
  opening,
  facing,
  back,
  divisions=10,
  radius=0.004,
  *,
  join=None,
  boundary=(0, 2),
  finish=True,
):
  # A ring of panels. Each has an opening and a common seam with its
  # neighbours. Index by position to keep smooth normals across the seams.
  verts, faces, lookup = join if join is not None else ([], [], {})
  half = pi / count

  def idx(x, y, z):
    p = (side * x, y, z)
    key = tuple(round(a, 8) for a in p)
    if key not in lookup:
      lookup[key] = len(verts)
      verts.append(p)
    return lookup[key]

  for j in range(count):
    turn = phase + tau * j / count
    quads = []
    for i in range(4 * divisions):
      part = i // divisions
      t = i / divisions - part
      rim = (outer, outer - t * (outer - inner), inner, inner + t * (outer - inner))[part]
      a = half * ((2 * t - 1), 1, 1 - 2 * t, -1)[part]
      # As seen along the axle. Start at the high radius and negative
      # tangent. Run around the cutout and roll the back of the lip inward.
      b = tau * (i / (4 * divisions) - 0.125)
      h, v = opening(b)
      edge = (rim * cos(a), rim * sin(a))
      length = ((edge[0] - h) ** 2 + (edge[1] - v) ** 2) ** 0.5
      edge_cut = min(0.41, radius / length)

      def point(u, top, offset=0, *, h=h, v=v, edge=edge, turn=turn):
        y, z = h + u * (edge[0] - h), v + u * (edge[1] - v)
        x = facing((y * y + z * z) ** 0.5) if top else back
        return idx(x + offset, y * cos(turn) - z * sin(turn), z * cos(turn) + y * sin(turn))

      if divisions > 5:
        q = [
          point(1, True),
          point(0.76, True),
          point(0.52, True),
          point(edge_cut, True, -0.0004),
          point(0.26 * edge_cut, True, -radius * 0.36),
          point(0, True, -radius),
          point(0, False, 0.004),
          point(0.14 * edge_cut, False),
          point(1, False),
        ]
      else:
        q = [point(1, True), point(0, True), point(0, False), point(1, False)]
      quads.append(q)
    for i, p in enumerate(quads):
      q = quads[(i + 1) % len(quads)]
      for a in range(len(p) - 1):
        faces.append((p[a], p[a + 1], q[a + 1], q[a]))
      if i // divisions in boundary:
        faces.append((p[-1], p[0], q[0], q[-1]))
  if not finish:
    return verts, faces, lookup
  return mesh(name, verts, faces, tint, parent, smooth=divisions > 5, closed=True)
