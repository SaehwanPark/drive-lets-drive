"""Local fittings and writing on the curved fairings. Coordinates in mm."""

from itertools import pairwise

from kit import block, mesh
from lettering import GLYPHS
from meuspath.form import curve, molded, run, xyz


def pair():
  return ((-1, 'L'), (1, 'R'))


def billet(name, p, size, mat, parent, e=0, angles=(0, 0, 0)):
  return block(name, xyz(p), xyz(size), mat, parent, e * 0.001, angles)


def ribs(name, s, contour, faces, mat, parent, e=0, smooth=True):
  """Laminate defined in side elevation, positive u towards each door."""
  return molded(name, [[(s * x, y, z) for z, y in contour] for x in faces], mat, parent, e, smooth)


def path(points, n=5):
  keys = [(i, *p) for i, p in enumerate(points)]
  return [curve(keys, t) for t in run(0, len(points) - 1, (len(points) - 1) * n)]


def print_on(name, text, place, h, mat, parent, slope=0, w=0.143, spacing=0.904):
  """Map the individual ink strokes to a local tangent patch. Bottom is −v."""
  verts = []
  faces = []
  for i, c in enumerate(text):
    if c == ' ':
      continue
    for stroke in GLYPHS[c]:
      x = (i - (len(text) - 1) * 0.5) * spacing
      ends = []
      for a, b in zip(stroke[::2], stroke[1::2]):
        v = 0.5 - 0.1 * int(b, 16)
        ends.append((x + 0.10 * (int(a) - 3) + slope * v, v))
      for (a, b), (c1, d) in pairwise(ends):
        dx, dy = c1 - a, d - b
        norm = (dx * dx + dy * dy) ** 0.5
        if norm < 1e-6:
          continue
        u, v = dx * w / (2 * norm), dy * w / (2 * norm)
        # Stop long diagonals from cutting through crowned surfaces.
        count = max(1, round(h * norm / 15))
        for j in range(count):
          start = len(verts)
          for p, k, q in [(j, -1, -1), (j, -1, 1), (j + 1, 1, 1), (j + 1, 1, -1)]:
            x0 = a + p * dx / count + (k * 0.62 * u if p in (0, count) else 0)
            y0 = b + p * dy / count + (k * 0.62 * v if p in (0, count) else 0)
            verts.append(xyz(place((x0 - q * v) * h, (y0 + q * u) * h)))
          faces.append((start + 3, start + 2, start + 1, start))
  mat.use_backface_culling = False
  return mesh(name, verts, faces, mat, parent)
