"""Skycrest panel dimensions. Lateral right, height above road, station aft, all in mm."""

import json
from bisect import bisect_right
from math import cos, pi
from pathlib import Path

from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SPEC = json.loads((ROOT / "assets/source/cars/r32/contract.json").read_bytes())
FRONT, BACK = 950.0, 3565.0
MID = (FRONT + BACK) / 2
RIDE = SPEC["ride"] * 1000
UP, OUT, FORE, AFT = (0, 1, 0), (1, 0, 0), (0, 0, -1), (0, 0, 1)
SIDES = (-1, 1)


def direction(point):
  x, h, s = point
  return Vector((x, -s, h))


def world(point):
  x, h, s = point
  return direction((x, h - RIDE, s - MID)) / 1000


def suffix(side):
  return ".R" if side > 0 else ".L"


def mix(a, b, t):
  return a + (b - a) * t


def ramp(lo, hi, v):
  t = min(1.0, max(0.0, (v - lo) / (hi - lo)))
  return t * t * (3 - 2 * t)


def span(a, b, count):
  return [mix(a, b, k / count) for k in range(count + 1)]


def intervals(start, *segments):
  result = [start]
  for end, count in segments:
    result.extend(span(result[-1], end, count)[1:])
  return result


def ease(count):
  return [(1 - cos(k * pi / count)) / 2 for k in range(count + 1)]


def hermite(a, b, da, db, t):
  return mix(a, b, t * t * (3 - 2 * t)) + t * (1 - t) * ((1 - t) * da - t * db)


class Line:
  """Cubic through measured stations with optional explicit end or feature slopes."""

  def __init__(self, *knots):
    self.x = [p[0] for p in knots]
    self.y = [p[1] for p in knots]
    m = []
    for i, p in enumerate(knots):
      if len(p) > 2:
        m.append(p[2])
        continue
      k = max(0, i - 1)
      j = min(i + 1, len(knots) - 1)
      m.append((self.y[j] - self.y[k]) / (self.x[j] - self.x[k]))
    self.slopes = m

  def __call__(self, x):
    i = min(len(self.x) - 2, max(0, bisect_right(self.x, x) - 1))
    j = i + 1
    length = self.x[j] - self.x[i]
    return hermite(
      self.y[i],
      self.y[j],
      self.slopes[i] * length,
      self.slopes[j] * length,
      max(0.0, min(1.0, (x - self.x[i]) / length)),
    )
