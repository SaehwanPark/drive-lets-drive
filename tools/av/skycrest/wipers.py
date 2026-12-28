"""Parked steel wiper frames. Dimensions estimated from Y05, Y14, Y22 and N210."""

from math import pi, sin

import numpy as np
from apertures import perp, screen
from bonnet import skin
from fittings import strip, turn
from metal import finish, normalized, patch
from stations import SIDES, UP, mix, ramp, span, suffix

PAIR = "71 Front wipers"
REAR = "72 Rear wiper"


class Wiper:
  def __init__(self, front, label, hub, start, end, levels):
    self.front = front
    self.collection = PAIR if front else REAR
    self.hub = hub
    self.label = label
    self.start, self.end = start, end
    self.lo, self.hi = levels

  def glass(self, x, t):
    q = x / screen(self.front, 1, t)[0]
    a = screen(self.front, q, t)
    n = normalized(perp(self.front, q, t))
    u = normalized(np.cross([1, 0, 0], n))
    return a, u, n

  def frame(self, v):
    x = mix(self.start, self.end, v)
    t = mix(self.lo, self.hi, v)
    return self.glass(x, t)

  def sweep(self, name, profile, material):
    path, _, normals = zip(*[self.frame(v) for v in span(0, 1, 33)])
    strip(name + self.label, path, normals, profile, self.collection, material)

  def rivet(self, v, d):
    p, u, n = self.frame(v)
    turn(
      "Link pin" + self.label,
      p + n * d,
      u,
      [(0.2, -7.1), (1.65, -7.1), (2.1, -6), (2.1, 6), (1.65, 7.1), (0.2, 7.1)],
      self.collection,
      "Zinc",
      14,
    )

  def bridge(self, start, end, foot, peak, half_width, split):
    for i in (-1, 1) if split else (0,):
      path, normals = [], []
      for t in span(0, 1, 17):
        p, u, n = self.frame(mix(start, end, t))
        path.append(p + n * mix(foot, peak, sin(t * pi)) + u * i * half_width * 0.71)
        normals.append(n)
      w = half_width * (0.29 if split else 1)
      profile = [(-w, -2), (-w, 0.95), (-w + 0.65, 1.65), (w - 0.65, 1.65), (w, 0.95), (w, -2)]
      strip("Spring bridge" + self.label, path, normals, profile, self.collection, "Wiper black")
    self.rivet((start + end) / 2, peak)

  def linkage(self):
    self.sweep(
      "Squeegee",
      [
        (-4.6, 7.4),
        (-4.4, 5.1),
        (-1.8, 3.2),
        (-0.5, -0.15),
        (0.42, -0.15),
        (1.55, 3.1),
        (4.4, 5),
        (4.6, 7.4),
      ],
      "Seal rubber",
    )
    self.sweep(
      "Runner",
      [(-5.3, 5.8), (-5.2, 8.3), (-4.9, 8.84), (4.9, 8.84), (5.2, 8.3), (5.3, 5.8)],
      "Wiper black",
    )
    for a, b in ((0.023, 0.425), (0.575, 0.977)):
      self.bridge(a, b, 8, 15.9, 5.45, False)
    self.bridge(0.221, 0.779, 15.8, 21.7, 6.2, True)
    for v in (0.019, 0.219, 0.425, 0.49, 0.51, 0.575, 0.781, 0.981):
      a, u, n = self.frame(v)
      t = normalized(np.cross(u, n))
      h = 21 if abs(v - 0.5) < 0.02 else 15.8 if v in (0.219, 0.781) else 9.2
      rows = []
      for d in span(-4.7, 4.7, 4):
        rows.append(
          [
            a + t * d + u * w + n * y
            for w, y in [(-6, 5), (-6, h), (-5, h + 1.1), (5, h + 1.1), (6, h), (6, 5)]
          ]
        )
      patch("Blade clip" + self.label, rows, n, self.collection, "Wiper black", roll=0.6, depth=1.5)

  def crank(self):
    pivot = -0.024 if self.front else 0.056
    origin, _, axis = self.glass(self.hub, pivot)
    turn(
      "Wiper boss" + self.label,
      origin,
      axis,
      [(23, -17), (22, 1), (20, 4), (18, 5), (17, 9), (0.1, 9)],
      self.collection,
      "Seal rubber",
      36,
    )
    lift = 0 if self.front else 11
    if not self.front:
      nozzle, _, out = self.glass(self.hub + 49, pivot)
      turn(
        "Rear washer",
        nozzle,
        out,
        [(10, -3), (10, 2), (6.6, 7), (6, 13), (4.1, 15), (0.1, 15)],
        self.collection,
        "Seal rubber",
      )
    turn(
      "Spline cap" + self.label,
      origin,
      axis,
      [
        (14, 4),
        (15, 7),
        (15, 17 + lift),
        (14, 20 + lift),
        (11, 21.4 + lift),
        (2, 21.8 + lift),
        (0.1, 21.8 + lift),
      ],
      self.collection,
      "Wiper black",
    )
    end, u, n = self.frame(0.5)
    target = end + n * 24 + u * 1.7
    mid = origin + axis * (13 + lift)
    rows = []
    for t in span(0, 1, 34):
      h = mix(5.1, 2.4, ramp(0.14, 0.51, t))
      w = mix(12.1, 5.2, ramp(0.1, 0.72, t))
      p = (
        mix(mid, target, t)
        + axis * (sin(t * pi) * 12.6)
        + u * (sin(t * pi) * (-18 if self.front else -6))
      )
      rows.append(
        [
          p + u * a + n * b
          for a, b in [
            (-w, -h),
            (-w, h - 1),
            (-w + 1, h),
            (w - 1, h),
            (w, h - 1),
            (w, -h),
            (w - 1, -h - 1),
            (1 - w, -h - 1),
          ]
        ]
      )
    patch("Wiper arm" + self.label, rows, n, self.collection, "Wiper black", wrap=True, closed=True)

  def build(self):
    self.linkage()
    self.crank()


def assemble():
  finish("Wiper black", (0.019, 0.021, 0.023), 0.46, 0.374)
  Wiper(True, " driver", 604, 449, -86, (0.039, 0.058)).build()
  Wiper(True, " passenger", -5, -138, -632, (0.052, 0.038)).build()
  Wiper(False, " back", 8, 90, 520, (0.087, 0.122)).build()
  for side in SIDES:
    p = np.asarray(skin(0.431 * side, 1337))
    profile = [(12, -4), (12, 0.7), (10, 3), (7, 6.1), (5, 6.9), (1, 7.1), (0.05, 7.1)]
    turn("Washer jet" + suffix(side), p, UP, profile, PAIR, "Seal rubber", 28)
    turn(
      "Nozzle" + suffix(side),
      p + [0, 3.5, 7.7],
      (0, 0.36, 1),
      [(2, 0), (2.2, 1), (1.1, 1.4), (0.4, 1.1)],
      PAIR,
      "Wiper black",
      16,
    )
