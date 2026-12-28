"""Two formed front covers. The prism fields are moulded into the inner surface."""

from math import cos, hypot, pi, sin, tau

import numpy as np
from front_openings import indicator, light, perimeter
from metal import patch
from optics import plate
from stations import FORE, mix, ramp, span, suffix

COVER = "60 Headlight glass"
CORNER = "61 Corner glass"


def span_at(x):
  # Light jambs curve in opposite directions. Invert their edges to
  # run each rib vertically right to the end of the trapezoid.
  a = max(0.0, (x - 658.8) / 22) ** (1 / 1.36)
  b = min(0.986, (x - 295.4) / 54)
  for _ in range(4):
    b = min(0.982, b - (295.4 + 54 * b + 9 * b**5 - x) / (54 + 45 * b**4))
  return max(0.022, a), b


def lens(x, t):
  left = 291 + 54 * t + 9 * t**5
  right = 663 + 22 * t**1.36
  return light((x - left) / (right - left), t)


def flute(u):
  return 0.5 - 0.5 * cos(u * tau)


def glass(side):
  # From Y13. High-beam flutes change pitch across the reflector and
  # run into a short horizontal band. The projector has a clear aperture.
  widths = [(298.4, 386, 13), (386, 434, 12), (434, 484, 7), (484, 596, 28), (596, 678, 19)]
  xs = [(x, i / 6) for a, b, n in widths for i, x in enumerate(span(a, b, n * 6)[:-1])]
  xs.append((678, 0))
  a, b = [], []
  levels = [
    0,
    0.032,
    0.071,
    0.105,
    0.14,
    0.19,
    0.26,
    0.31,
    0.37,
    0.44,
    0.5,
    0.57,
    0.63,
    0.69,
    0.74,
    0.81,
    0.88,
    0.919,
    0.965,
    1,
  ]
  for x, f in xs:
    lo, hi = span_at(x)
    row = []
    inner = []
    for v in levels:
      t = mix(lo, hi, v)
      _, h, z = lens(x, t)
      edge = min(x - 298.4, 678 - x, (t - lo) * 105, (hi - t) * 105)
      plane = hypot(x - 545.5, h - 657)
      prism = flute(f) * ramp(36, 44, plane)
      prism *= ramp(2.2, 7, edge) * (0.61 if x < 484 else 0.427)
      if x < 481:
        prism += 0.27 * flute(h / 14.3) * ramp(605, 622, h) * ramp(698, 682, h)
      prism += 0.45 * flute(v * 12) * ramp(0.21, 0.087, v) * ramp(1, 6, edge) * (x < 488)
      profile = z + 1.28 - 2 * sin(pi * (x - 298.4) / 379.6) * sin(pi * v)
      row.append((side * x, h, profile + 1.22 * ramp(2.1, 0, edge)))
      inner.append((side * x, h, profile + 4.15 + prism))
    a.append(row)
    b.append(inner)
  plate("Dipped beam window" + suffix(side), a, b, FORE, COVER, "Pressed glass")


def amber(side):
  a, b = [], []
  for i, u in enumerate(span(0.023, 0.936, 49 * 5)):
    row = []
    inner = []
    # The cover narrows sharply as it turns onto the side of the wing.
    for j, v in enumerate(span(0.039, 0.962, 16)):
      x, h, z = indicator(u, v)
      p = ramp(0.03, 0.11, u) * ramp(0.93, 0.77, u)
      depth = 1.25 - 2.92 * p * sin(pi * v)
      inward = np.array([-(0.25 + 0.71 * u) * side, 0, 0.86 - 0.52 * u])
      point = np.array([side * x, h, z]) + inward * depth
      row.append(point)
      ridge = 0.665 * flute(i / 5) + 0.18 * flute(j / 3) * ramp(0.6, 0.12, v)
      inner.append(point + inward * (3.15 + p * ridge))
    a.append(row)
    b.append(inner)
  plate("Corner prisms" + suffix(side), a, b, (side, 0, -1), CORNER, "Amber")


def flange(side, corner):
  form = indicator if corner else light
  rows = []
  for growth, height, d in [
    (1, 1.019, 2),
    (0.991, 0.991, 0.8),
    (0.97, 0.949, 0.6),
    (0.963, 0.931, 1.7),
    (0.948, 0.88, 9),
    (0.965, 0.937, 14),
    (0.971, 0.97, 21),
    (0.957, 0.91, 76),
  ]:
    row = []
    for u, t in perimeter(corner):
      a = 0.5 + (u - 0.5) * growth
      b = 0.5 + (t - 0.5) * height
      x, h, z = form(a, max(0, min(1, b)))
      k = (u * 0.75 + 0.18) if corner else u * 0.085
      row.append((side * (x - k * d), h, z + (1 - k * 0.67) * d))
    rows.append(row)
  name = "Indicator" if corner else "Beam"
  patch(
    name + " glazing channel" + suffix(side),
    rows,
    FORE,
    CORNER if corner else COVER,
    "Baffle",
    wrap=True,
  )


def assemble(side):
  for corner in (True, False):
    flange(side, corner)
  glass(side)
  amber(side)
