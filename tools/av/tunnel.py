"""Rounded closed sections, intake lips and tapered return walls."""

from math import cos, sin, pi
from surface import steps
from kit import sheet, mesh


def mouth(
  name, p, m, loc, x, y, w, h, r, border=0.014, depth=0.035, front=True, lip='coat', back='gasket', slant=0
):
  def outline(d, t):
    return [
      loc(x + u + cos(a) * (r + d) + slant * (v + sin(a) * (r + d)), y + v + sin(a) * (r + d), t)
      for s, q, f in [(1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)]
      for u, v in [(s * (w / 2 - r), q * (h / 2 - r))]
      for a in steps(7, pi * 0.5 * f, pi * 0.5 * (f + 1))
    ]

  inside = outline(0, 0.002)
  crest = outline(border * 0.5, depth + 0.003)
  sheet(name + 'Throat', [inside, outline(0.001, depth), crest], m['seal'], p, wrap=True, flip=front)
  sheet(
    name + 'Edge',
    [crest, outline(border, depth - 0.005), outline(border + 0.004, -0.018)],
    m[lip],
    p,
    wrap=True,
    flip=front,
  )
  points = inside + [loc(x, y, 0.002)]
  faces = [(len(inside), i, (i + 1) % len(inside)) for i in range(len(inside))]
  mesh(name + 'Core', points, [f[::-1] for f in faces] if front else faces, m[back], p)
  return inside
