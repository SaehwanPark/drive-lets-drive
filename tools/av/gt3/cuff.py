"""A moving axle ends inside two hollow stationary bearings."""

from kit import mount, lathe, rail
from arches import HANDS, fin
from .pivot import build

__all__ = ['hinge', 'build']


def hinge(p, m):
  axis = mount('FlapPivot', (0, 1.334, 2.067), p)
  axis['openRadians'] = -0.52
  fin(
    'UpperPlane',
    0,
    1.771,
    [
      (-0.008, -0.013),
      (0.006, -0.014),
      (0.012, 0.011),
      (0.068, 0.206),
      (0.052, 0.213),
      (0.021, 0.114),
      (-0.009, 0.034),
    ],
    m['carbon'],
    axis,
    0.004,
  )
  for h, k in HANDS:
    lathe(
      'Bearing' + k,
      [(h * 0.892, 0.016), (h * 0.892, 0.029), (h * 0.928, 0.028), (h * 0.928, 0.016)],
      m['rim'],
      p,
      axis=0,
      center=(0, 1.334, 2.067),
    )
    lathe(
      'Journal' + k,
      [(h * 0.867, 0.002), (h * 0.867, 0.013), (h * 0.903, 0.013), (h * 0.903, 0.002)],
      m['dark'],
      axis,
      axis=0,
    )
    rail('Brace' + k, [(h * 0.413, 1.209, 1.861), (h * 0.413, 1.306, 1.979)], 0.019, m['trim'], p)
