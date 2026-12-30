"""Sloping two-digit panel on the fairing, skirt and wing tip."""

from itertools import pairwise

from flugplatz.form import print_on
from meuspath.form import run, skin


def nineteen(name, at, h, mat, parent, slope, weight):
  # A centred stem with an angled flag and a short baseline. Wrap the
  # number over each surface instead of laying a flat card on the body.
  def letter(x, y):
    return at((x - 0.396 + slope * y) * h, y * h)

  a = weight * 0.563
  base = [
    (-0.54, -0.308, 0.308),
    (-0.54 + weight, -0.308, 0.308),
    (-0.54 + weight, -a, a),
    (0.544, -a, a),
  ]
  # Coincident stations are intentional hard corners.
  rows = []
  for (y, x0, x1), (z, x2, x3) in pairwise(base):
    for u in run(0, 1, 1 if y == z else 11)[:-1]:
      rows.append(
        [letter(x0 + u * (x2 - x0), y + u * (z - y)), letter(x1 + u * (x3 - x1), y + u * (z - y))]
      )
  rows.append([letter(-a, 0.544), letter(a, 0.544)])
  skin(name + 'Stem', rows, mat, parent, both=True)
  skin(
    name + 'Flag',
    [
      [letter(-a - 0.29 * u, 0.544 - 0.216 * u), letter(-a - 0.29 * u, 0.328 - 0.216 * u)]
      for u in run(0, 1, 9)
    ],
    mat,
    parent,
    both=True,
  )
  print_on(name, '9', lambda u, v: at(u + 0.392 * h, v), h, mat, parent, slope, weight)
