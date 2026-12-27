"""Sewn round beading around a brow with exposed outboard gauges."""

from kit import block, rail
from interior import vent
from pit import watch, dial
from arches import HANDS
from welting import bead as edging
from .prism import build

continuous = True
__all__ = ['edging', 'build', 'panel', 'side', 'continuous']


def side(p, m, x, s, t):
  a = [
    (x - s * d, y, z)
    for d, y, z in [
      (0.193, 0.137, 0.251),
      (0.168, 0.119, -0.155),
      (0.151, 0.079, -0.28),
      (0.113, -0.037, -0.461),
      (0.064, -0.192, -0.68),
      (0.01, -0.396, -0.976),
    ]
  ]
  rail('Post' + t, a, 0.036, m['seat'], p, steps=20)
  rail('Cord' + t, [(u - s * 0.012, y - 0.011, z + 0.027) for u, y, z in a], 0.007, m['carbon'], p)
  block('SillTrim' + t, (x - s * 0.061, -0.332, -0.771), (0.134, 0.179, 0.296), m['fabric'], p, 0.031)


def panel(spec, p, m, x, half):
  block('Pad', (x, -0.429, -0.773), (half * 2, 0.286, 0.306), m['seat'], p, 0.059)
  block('Peak', (0, -0.315, -0.681), (0.486, 0.192, 0.176), m['fabric'], p, 0.076)
  block('Wrap', (x, -0.388, -0.668), (1.591, 0.148, 0.104), m['liner'], p, 0.031)
  for h, k in HANDS:
    dial('Gauge' + k, p, m, 0.177 * h, -0.316, -0.593, 0.042)
    for j in range(2):
      rail(
        'Arc' + k + str(j),
        [
          (h * (0.532 - 0.117 * j) * 0.48, -0.32, -0.606),
          (h * 0.222, -0.259, -0.621),
          (h * 0.146, -0.233, -0.638),
          (h * 0.058, -0.217, -0.663),
          (0, -0.217, -0.668),
        ],
        0.004 - j * 0.002,
        m['stitch' if j else 'seat'],
        p,
      )
    vent('Outer' + k, p, m, x + h * 0.662, -0.361, -0.601, 0.091, 0.141)
    vent('Center' + k, p, m, x + h * 0.126, -0.405, -0.575, 0.052, 0.159)
    block(
      'Stack' + k,
      (x + h * 0.117, -0.507, -0.516),
      (0.036, 0.193, 0.136),
      m['dark'],
      p,
      0.014,
      (-0.42, 0, 0),
    )
  block('GlassPanel', (x, -0.411, -0.585), (0.181, 0.158, 0.046), m['gloss'], p, 0.016)
  block('BrowEdge', (x + 0.341, -0.332, -0.607), (0.397, 0.035, 0.026), m['carbon'], p, 0.011)
  watch(p, m, x, -0.257, -0.725)
