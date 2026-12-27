"""Carve out the wide horizontal vent below a recessed instrument hood."""

from kit import block, rail
from interior import vent
from pit import watch
from arches import HANDS
from welting import bead as edging
from .cuff import build, hinge

continuous = True
__all__ = ['edging', 'build', 'hinge', 'panel', 'side', 'continuous']


def side(p, m, x, s, t):
  a = [
    (x - s * d, y, z)
    for d, y, z in [
      (0.154, 0.153, 0.263),
      (0.148, 0.134, -0.151),
      (0.132, 0.083, -0.289),
      (0.091, -0.024, -0.468),
      (0.053, -0.209, -0.725),
      (0.016, -0.399, -0.994),
    ]
  ]
  rail('SashPost' + t, a, 0.039, m['fabric'], p, steps=20)
  rail('FrameTrim' + t, [(u - s * 0.021, y - 0.008, z + 0.026) for u, y, z in a], 0.009, m['carbon'], p)
  block('FrameFoot' + t, (x - s * 0.056, -0.349, -0.789), (0.128, 0.181, 0.326), m['seat'], p, 0.025)


def panel(spec, p, m, x, half):
  block('Ledge', (x, -0.414, -0.774), (half * 2, 0.291, 0.314), m['fabric'], p, 0.043)
  block('Shadow', (0, -0.32, -0.674), (0.513, 0.183, 0.151), m['seat'], p, 0.059)
  block('PCM', (x + 0.248, -0.336, -0.608), (0.583, 0.131, 0.053), m['gloss'], p, 0.018)
  block('Air', (x, -0.445, -0.664), (1.454, 0.099, 0.116), m['carbon'], p, 0.017)
  block('TrimRail', (x + 0.232, -0.408, -0.574), (0.705, 0.013, 0.019), m['rim'], p, 0.006)
  for h, k in HANDS:
    vent('Outer' + k, p, m, x + 0.661 * h, -0.341, -0.597, 0.113, 0.097)
    vent('Inner' + k, p, m, x + 0.077 * h, -0.475, -0.586, 0.127, 0.052)
  for i in range(7):
    block(
      'Toggle' + str(i),
      (x - 0.116 + i * 0.038, -0.435, -0.566),
      (0.031, 0.018, 0.031),
      m['dark' if i != 3 else 'run'],
      p,
      0.005,
      (-0.176, 0, 0),
    )
  rail(
    'EdgeTrim',
    [
      (u, -0.271, z)
      for u, z in [
        (-0.378, -0.761),
        (-0.138, -0.722),
        (0, -0.688),
        (0.287, -0.641),
        (0.731, -0.634),
        (0.975, -0.668),
      ]
    ],
    0.0018,
    m['stitch'],
    p,
  )
  watch(p, m, x, -0.237, -0.73)
