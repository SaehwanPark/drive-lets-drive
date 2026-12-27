"""Press a thin rubber return into the wheel opening."""

from kit import rail, sheet
from surface import steps
from math import sin, cos, pi
from .press import lat
from .garnish import line, crown, finish, panel, side, continuous, fixed, device


def width(y, z):
  return min(0.8125, lat(y, z))


def lining(center, s, radius, axle, measure, mat, parent, label):
  points = (
    [(0.138, center - radius - 0.022)]
    + [(axle + radius * sin(a), center - radius * cos(a)) for a in steps(84, 0, pi)]
    + [(0.138, center + radius + 0.022)]
  )
  edge = [(s * measure(y, z), y, z) for y, z in points]
  sheet('Liner' + label, [[(x, y, z), (x - s * 0.279, y, z)] for x, y, z in edge], mat, parent, flip=s > 0)
  rail('Folded' + label, [(x - s * 0.001, y, z) for x, y, z in edge], 0.003, mat, parent)


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device', 'fixed', 'width', 'lining']
