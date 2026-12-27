"""Carry the inner pillar through the door cap. Return the fender into a plain wheelhouse."""

from math import cos, sin, pi
from kit import sheet, rail, block
from surface import steps
from .ledge import edging, build, hinge, panel, continuous

__all__ = ['edging', 'build', 'hinge', 'panel', 'continuous', 'side', 'arch']


def arch(c, h, r, axle, width, mat, p, tag, depth):
  points = (
    [(0.138, c - r - 0.022)]
    + [(axle + r * sin(t), c - r * cos(t)) for t in steps(68, 0, pi)]
    + [(0.138, c + r + 0.022)]
  )
  row = [(h * width(y, z), y, z) for y, z in points]
  sheet(
    'Liner' + tag,
    [[(x, y, z), (x - h * 0.009, y + 0.003, z), (x - h * depth, y, z)] for x, y, z in row],
    mat,
    p,
    flip=h > 0,
  )


def side(p, m, x, h, k):
  a = [
    (x - h * d, y, z)
    for d, y, z in [
      (0.172, 0.156, 0.218),
      (0.16, 0.135, -0.115),
      (0.156, 0.079, -0.29),
      (0.136, -0.048, -0.454),
      (0.103, -0.16, -0.592),
      (0.062, -0.267, -0.734),
      (0.023, -0.315, -0.802),
      (0.004, -0.438, -0.861),
    ]
  ]
  rail('Pillar' + k, a, 0.044, m['fabric'], p, steps=19)
  rail('Welting' + k, [(u - 0.029 * h, y - 0.017, z + 0.025) for u, y, z in a], 0.009, m['gasket'], p)
  rail(
    'DoorCap' + k,
    [(x - h * 0.048, -0.278, z) for z in (-0.839, -0.671, -0.418, -0.104, 0.186)],
    0.049,
    m['seat'],
    p,
  )
  block('Footwell' + k, (x - h * 0.056, -0.371, -0.702), (0.137, 0.218, 0.366), m['liner'], p, 0.037)
