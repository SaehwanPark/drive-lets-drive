"""Diamond wire, rolled edges and clipped openings in bumper coordinates."""

from math import cos, hypot, pi

from kit import mesh

from .form import run, skin, xyz


def contour(n=32):
  path = []
  for side in range(4):
    for a in run(0, pi, n)[:-1]:
      t = -cos(a)
      path.append(((1, t), (-t, 1), (-1, -t), (t, -1))[side])
  return path


def radius(u, v, rx, ry):
  a = max(0, abs(u) - 1 + rx) / rx
  b = max(0, abs(v) - 1 + ry) / ry
  delta = 1 - 1 / max(1, hypot(a, b))
  return u - (rx * a * delta if u > 0 else -rx * a * delta), v - (
    ry * b * delta if v > 0 else -ry * b * delta
  )


def screen(name, parent, uv, mat, fill, w, h, pitch=11, wire=0.94, reverse=False):
  """Build both diagonals over the curved backing in local millimetres."""
  skin(
    'Core' + name,
    [[uv(x, y, 13) for x in run(-1, 1, 34)] for y in run(-1, 1, 18)],
    fill,
    parent,
    not reverse,
  )
  v, f = [], []
  # The grid has no alpha test, so fine strands do not cut holes at distance.
  for d in (-1, 1):
    for b in run(-(w + h) + pitch * 0.47, w + h - pitch * 0.47, int(2 * (w + h) / pitch)):
      lo = max(-w, b - h)
      hi = min(w, b + h)
      length = hi - lo
      start = len(v)
      n = 1 + int(length / 22)
      for x in run(lo, hi, n):
        y = d * (x - b)
        for e in (-0.5, 0.5):
          v.append(xyz(uv((x - e * d * wire) / w, (y + e * wire) / h, 0.415 * d)))
      for i in range(n):
        j = start + 2 * i
        face = (j, j + 1, j + 3, j + 2)
        f.append(face[::-1] if reverse else face)
  mesh('Mesh' + name, v, f, mat, parent)
