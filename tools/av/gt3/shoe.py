"""Clamp the pillar to the vent plinth and bury the rolled arch edge."""

from kit import block, rail
from surface import arc
from .hood import edging, build, hinge, panel, continuous

__all__ = ['edging', 'build', 'hinge', 'panel', 'continuous', 'side', 'arch']


def arch(c, h, r, axle, width, mat, p, tag, depth):
  arc(c, h, r, axle, lambda y, z: width(y, z) - 0.0054, mat, p, tag, depth)


def side(p, m, x, h, k):
  a = [
    (x - h * d, y, z)
    for d, y, z in [
      (0.183, 0.151, 0.222),
      (0.164, 0.132, -0.151),
      (0.135, 0.051, -0.345),
      (0.095, -0.123, -0.597),
      (0.067, -0.286, -0.841),
      (0.029, -0.443, -1.032),
    ]
  ]
  rail('BracePost' + k, a, 0.041, m['seat'], p, steps=17)
  rail('WindowEdge' + k, [(u - 0.024 * h, y + 0.014, z - 0.026) for u, y, z in a], 0.012, m['gasket'], p)
  rail('Fillet' + k, [(u - 0.021 * h, y - 0.018, z + 0.028) for u, y, z in a], 0.005, m['trim'], p)
  block('Pedestal' + k, (x - h * 0.092, -0.338, -0.785), (0.181, 0.207, 0.409), m['seat'], p, 0.056)
  block('CornerGrille' + k, (x - h * 0.093, -0.24, -0.749), (0.104, 0.018, 0.155), m['gasket'], p, 0.008)
