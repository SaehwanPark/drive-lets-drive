"""The pivot shaft stays fixed. A hollow wing rides on the two outer trunnions."""

from kit import mount, lathe, sheet, rail
from arches import HANDS, fin
from surface import steps
from .pivot import build

__all__ = ['hinge', 'build']


def hinge(p, m):
  axis = mount('FlapPivot', (0, 1.371, 2.154), p)
  axis['openRadians'] = -0.447
  rows = []
  for x in steps(48, -0.861, 0.861):
    w = x * x
    rows.append(
      [
        (x, y - 0.016 * w, z + 0.026 * w)
        for y, z in [(-0.048, -0.084), (-0.018, -0.081), (0.037, 0.106), (0.027, 0.111), (-0.032, -0.012)]
      ]
    )
  sheet('UpperPlane', rows, m['carbon'], axis, wrap=True)
  for h, k in HANDS:
    fin(
      'TipFence' + k,
      h * 0.862,
      0.015,
      [(-0.052, -0.076), (-0.028, -0.059), (0.036, 0.115), (0.011, 0.126), (-0.039, 0.013)],
      m['trim'],
      axis,
    )
    lathe(
      'Sleeve' + k,
      [(h * 0.85, 0.014), (h * 0.85, 0.027), (h * 0.899, 0.027), (h * 0.899, 0.014)],
      m['rim'],
      axis,
      axis=0,
    )
    lathe(
      'Axle' + k,
      [(h * 0.875, 0.001), (h * 0.875, 0.011), (h * 0.922, 0.011), (h * 0.922, 0.001)],
      m['gloss'],
      p,
      axis=0,
      center=(0, 1.371, 2.154),
    )
    rail(
      'Beam' + k,
      [(h * 0.419, 1.312, 1.995), (h * 0.855, 1.322, 2.001), (h * 0.906, 1.375, 2.095)],
      0.011,
      m['dark'],
      p,
    )
