"""Local millimetre frames for shaped trim, turned controls and rolled seams."""

from math import cos, pi, sin, tau

import numpy as np
from fittings import strip, turn
from metal import patch
from stations import AFT, OUT, UP, span


class Frame:
  """Right, up and toward the occupant, in the sheet's coordinates."""

  def __init__(self, centre, u=OUT, v=UP, w=AFT):
    self.centre = np.array(centre, float)
    self.axes = np.array((u, v, w), float)

  def direction(self, u, v, d):
    return np.array((u, v, d)) @ self.axes

  def __call__(self, u=0, v=0, d=0):
    return self.centre + self.direction(u, v, d)

  def at(self, u=0, v=0, d=0):
    return Frame(self(u, v, d), *self.axes)

  def tilted(self, angle):
    c, s = cos(angle), sin(angle)
    return Frame(self(), self.axes[0], self.direction(0, c, s), self.direction(0, -s, c))

  def rotated(self, angle):
    c, s = cos(angle), sin(angle)
    return Frame(self(), self.direction(c, s, 0), self.direction(-s, c, 0), self.axes[2])

  def turn(self, name, profile, group, surface, steps=36):
    return turn(name, self(), self.axes[2], profile, group, surface, steps)


def oval(count, e=2):
  # Very flat sides with tangent-continuous corners for moulded foam and plastic.
  for a in span(0, tau, count)[:-1]:
    x, y = cos(a), sin(a)
    k = (abs(x) ** e + abs(y) ** e) ** (-1 / e)
    yield k * x, k * y


def rectangle(width, height, r, segments=5):
  a, b = width / 2, height / 2
  r = min(a - 0.001, b - 0.001, r)
  points = []
  for i, (x, y) in enumerate(((a - r, b - r), (-a + r, b - r), (-a + r, -b + r), (a - r, -b + r))):
    for angle in span(i * pi / 2, (i + 1) * pi / 2, segments):
      points.append((x + r * cos(angle), y + r * sin(angle)))
  return points


def pad(name, frame, width, height, radius, depth, edge, group, surface, *, segments=5):
  """Crowned rectangle, its front tangent plane is d=0."""
  rim = min(edge, 0.47 * radius, 0.47 * depth)
  rings = []
  for shrink, z in [
    (rim, -depth),
    (0.29 * rim, -depth + 0.29 * rim),
    (0, -depth + rim),
    (0, -rim),
    (0.134 * rim, -0.5 * rim),
    (0.5 * rim, -0.134 * rim),
    (rim, 0),
    (1.22 * rim, 0),
  ]:
    rings.append(
      [
        frame(x, y, z)
        for x, y in rectangle(width - 2 * shrink, height - 2 * shrink, radius - shrink, segments)
      ]
    )
  return patch(name, rings, -frame.axes[0], group, surface, wrap=True, closed=True)


def welting(name, points, radius, normal, group, surface, *, loop=False, sides=8):
  contour = [(radius * sin(a), radius * cos(a)) for a in span(0, tau, sides)]
  return strip(name, points, normal, contour, group, surface, loop=loop)
