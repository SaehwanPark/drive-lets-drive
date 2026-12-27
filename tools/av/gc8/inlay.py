"""A recessed wedge reflector and a separate full-length windscreen fillet."""

from kit import rail, mesh, block
from surface import steps
from . import jewel
from .saloon import joints


def high(p, m):
  jewel.high(p, m, 0.357)
  for i in (-1, 1):
    block(
      'DeckBrace' + str(i),
      (i * 0.37, 0.954, 1.948),
      (0.523, 0.103, 0.217),
      m['coat'],
      p,
      0.039,
      (0.047, 0, 0),
    )


def roof(x, u):
  return x + 0.043 * u * (2 - u)


def pillar(p, m, name, k, screen):
  a = name + str(k)
  rail('InnerSeal' + a, [screen(0.959 * k, t) for t in steps(22)], 0.014, m['seal'], p)
  rail('Pillar' + a, [screen(0.99 * k, t) for t in steps(32, 0, 0.974)], 0.024, m['coat'], p)


def cluster(add):
  jewel.cluster(add)


def returns(p, m):
  joints(p, m)
  for s in (-1, 1):
    for i, (color, y, h) in enumerate([('lacquer', 0.68, 0.177), ('run', 0.693, 0.117)]):
      path = [(0.776, 2.014), (0.812, 1.957), (0.838, 1.855), (0.839, 1.801), (0.778, 1.808)]
      n = len(path)
      verts = [
        (s * (x + 0.004 * i), y + d * h * (1.018 - (1.983 - z) * 1.65) + (2 - z) * 0.107, z + 0.014 * i)
        for d in (-0.5, 0.5)
        for x, z in path
      ]
      faces = [list(range(n)), list(range(n, n * 2))] + [
        (k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)
      ]
      mesh('Corner' + str(s) + str(i), verts, faces, m[color], p, closed=True, bevel=0.009)
    block(
      'Lip' + str(s),
      (s * 0.689, 0.211, 1.895),
      (0.268, 0.109, 0.399),
      m['coat'],
      p,
      0.043,
      (0.094, s * 0.085, 0),
    )
    block('StoneGuard' + str(s), (s * 0.737, 0.177, 1.684), (0.172, 0.117, 0.041), m['liner'], p, 0.011)
  block('Bead', (0, 0.508, 2.169), (0.432, 0.009, 0.012), m['dark'], p, 0.004)
