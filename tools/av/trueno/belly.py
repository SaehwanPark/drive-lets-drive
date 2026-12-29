"""Axle tunnel and the lower rear valance behind the left outlet."""

from kit import block, lathe, mount, rail

from .sections import SIDES


def pans(fixed, m):
  f = mount('Pan', parent=fixed)
  block('Floor', (0, 0.185, 0), (1.351, 0.042, 1.608), m['liner'], f, 0.018)
  block('RearPan', (0, 0.293, 1.213), (0.998, 0.065, 0.87), m['liner'], f, 0.022)
  block('SpareWell', (0, 0.339, 1.697), (0.812, 0.232, 0.529), m['lower'], f, 0.074)
  block('TailWall', (0, 0.417, 1.81), (1.474, 0.213, 0.444), m['liner'], f, 0.033)
  block('Tank', (0.318, 0.304, 1.717), (0.724, 0.136, 0.334), m['lower'], f, 0.053)
  block('SplashShield', (0, 0.366, -1.24), (0.713, 0.344, 0.927), m['cove'], f, 0.051)
  block('BackOfValance', (0, 0.419, -1.778), (1.424, 0.24, 0.36), m['liner'], f, 0.025)
  block('Bulkhead', (0, 0.505, -0.756), (1.421, 0.557, 0.094), m['liner'], f, 0.028)
  for s, side in SIDES:
    block(
      'Channel' + side,
      (s * 0.442, 0.179, 0.016),
      (0.093, 0.058, 1.533),
      m['brow'],
      f,
      0.013,
    )
    block(
      'Seam' + side,
      (s * 0.632, 0.159, 0.016),
      (0.024, 0.049, 1.577),
      m['brow'],
      f,
      0.007,
    )
  lathe(
    'Axle',
    [
      (-0.611, 0.007),
      (-0.611, 0.031),
      (-0.145, 0.034),
      (-0.12, 0.077),
      (-0.054, 0.107),
      (0.065, 0.107),
      (0.129, 0.065),
      (0.171, 0.032),
      (0.611, 0.032),
      (0.611, 0.009),
    ],
    m['brow'],
    f,
    center=(0, 0.2946, 1.2),
    steps=36,
  )
  rail(
    'IntermediatePipe',
    [
      (-0.15, 0.203, -1.048),
      (-0.164, 0.192, -0.436),
      (-0.247, 0.172, 0.694),
      (-0.337, 0.289, 0.932),
      (-0.423, 0.433, 1.14),
      (-0.463, 0.421, 1.32),
      (-0.518, 0.275, 1.501),
    ],
    0.027,
    m['iron'],
    f,
    steps=20,
  )
  block('HeatShield', (-0.441, 0.357, 1.614), (0.233, 0.033, 0.52), m['iron'], f, 0.008)
