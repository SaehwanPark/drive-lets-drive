"""Bonded aperture trim and a single floating instrument surround."""

from kit import rail, block
from interior import vent
from pit import watch
from arches import HANDS
from welting import gasket as edging
from .cuff import build, hinge

continuous = True
__all__ = ['edging', 'build', 'hinge', 'panel', 'side', 'continuous']


def side(p, m, x, s, t):
  path = [
    (x - s * d, y, z)
    for d, y, z in [
      (0.207, 0.157, 0.218),
      (0.174, 0.116, -0.181),
      (0.145, 0.047, -0.33),
      (0.096, -0.108, -0.57),
      (0.064, -0.262, -0.797),
      (0.025, -0.388, -1.01),
    ]
  ]
  rail('Edge' + t, path, 0.042, m['seat'], p)
  rail('SashTrim' + t, [(u - 0.027 * s, y - 0.012, z + 0.028) for u, y, z in path], 0.009, m['trim'], p)
  block('FootTrim' + t, (x - s * 0.054, -0.357, -0.78), (0.122, 0.19, 0.294), m['liner'], p, 0.034)


def panel(spec, p, m, x, half):
  block('Pad', (x, -0.398, -0.77), (half * 2, 0.248, 0.318), m['seat'], p, 0.056)
  block('Cover', (0, -0.301, -0.672), (0.467, 0.178, 0.164), m['liner'], p, 0.07)
  rail(
    'Piping',
    [
      (a, b, -0.615)
      for a, b in [
        (-0.385, -0.301),
        (-0.243, -0.301),
        (-0.164, -0.253),
        (-0.074, -0.234),
        (0, -0.231),
        (0.092, -0.237),
        (0.162, -0.253),
        (0.248, -0.297),
        (0.85, -0.297),
      ]
    ],
    0.003,
    m['needle'],
    p,
  )
  block('Garnish', (x, -0.428, -0.609), (1.415, 0.049, 0.028), m['rim'], p, 0.012)
  block('Screen', (x + 0.159, -0.353, -0.612), (0.585, 0.116, 0.075), m['gloss'], p, 0.017)
  for h, k in HANDS:
    vent('Wing' + k, p, m, x + h * 0.655, -0.353, -0.568, 0.124, 0.08)
    vent('Dual' + k, p, m, x + h * 0.078, -0.501, -0.59, 0.148, 0.064)
  for i in range(5):
    block(
      'Rocker' + str(i),
      (x - 0.088 + i * 0.044, -0.442, -0.582),
      (0.038, 0.021, 0.028),
      m['dark' if i != 2 else 'run'],
      p,
      0.005,
    )
  watch(p, m, x, -0.259, -0.687)
