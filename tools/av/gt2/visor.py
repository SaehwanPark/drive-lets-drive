"""Flat side seals with a stitched saddle spanning the auxiliary instruments."""

from kit import block, rail
from interior import vent
from pit import watch, dial
from arches import HANDS
from welting import gasket as edging
from .prism import build

continuous = True
__all__ = ['edging', 'build', 'panel', 'side', 'continuous']


def side(p, m, x, s, t):
  path = [
    (x - d * s, y, z)
    for d, y, z in [
      (0.177, 0.162, 0.19),
      (0.161, 0.139, -0.161),
      (0.132, 0.055, -0.363),
      (0.086, -0.139, -0.644),
      (0.043, -0.299, -0.864),
      (0.023, -0.383, -0.99),
    ]
  ]
  rail('StrutSeal' + t, path, 0.044, m['fabric'], p, steps=16)
  rail('Edging' + t, [(u - s * 0.026, y + 0.006, z - 0.028) for u, y, z in path], 0.012, m['gasket'], p)
  rail('EdgeSeam' + t, [(u - s * 0.025, y - 0.015, z + 0.033) for u, y, z in path], 0.002, m['needle'], p)
  block('VentFoot' + t, (x - s * 0.057, -0.37, -0.782), (0.121, 0.233, 0.329), m['seat'], p, 0.042)


def panel(spec, p, m, x, half):
  block('Shelf', (x, -0.415, -0.772), (half * 2, 0.261, 0.28), m['fabric'], p, 0.051)
  block('Shade', (0, -0.318, -0.699), (0.463, 0.207, 0.206), m['seat'], p, 0.075)
  rail(
    'RedEdge',
    [
      (u, y, -0.616)
      for u, y in [
        (-0.399, -0.292),
        (-0.231, -0.291),
        (-0.142, -0.249),
        (-0.06, -0.231),
        (0, -0.227),
        (0.06, -0.231),
        (0.142, -0.249),
        (0.235, -0.291),
        (0.904, -0.291),
      ]
    ],
    0.0025,
    m['needle'],
    p,
  )
  for h, k in HANDS:
    vent('Wing' + k, p, m, x + 0.68 * h, -0.362, -0.614, 0.098, 0.122)
    vent('Flank' + k, p, m, x + 0.125 * h, -0.412, -0.598, 0.066, 0.158)
    dial('Port' + k, p, m, h * 0.178, -0.322, -0.606, 0.037)
    block('Cover' + k, (x + 0.172 * h, -0.446, -0.61), (0.02, 0.238, 0.081), m['carbon'], p, 0.008)
  block('Stack', (x, -0.416, -0.607), (0.197, 0.185, 0.058), m['gloss'], p, 0.02)
  block('BucklePlate', (x + 0.378, -0.397, -0.593), (0.364, 0.036, 0.011), m['rim'], p, 0.005)
  watch(p, m, x, -0.263, -0.748)
