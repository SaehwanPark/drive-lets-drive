"""Seat squabs with a cupped front edge and a sewn-in lower back panel."""

from math import asin, cos, exp, sin

import numpy as np
from bolsters import END, SCALE, X
from formed import welting
from metal import normalized, patch
from stations import SIDES, UP, Line, intervals, span, suffix
from textiles import running_stitch, woven
from trimmed import panel, softened, trace, unit_normal

PAN = "81 Front cushions"
span_x = Line(
  (1971, 0.4),
  (1973, 61),
  (1980, 118),
  (1999, 173),
  (2027, 201),
  (2086, 223, 0),
  (2214, 225),
  (2345, 222),
  (2445, 205),
  (2498, 152),
  (2502, 7),
)
middle = Line(
  (1971, 382),
  (1980, 385),
  (2012, 395),
  (2096, 391),
  (2223, 365),
  (2336, 352),
  (2410, 353),
  (2498, 351),
  (2502, 352),
)
crown = Line(
  (1971, 0.49),
  (1974, 27),
  (1997, 60),
  (2018, 72),
  (2068, 79, 0),
  (2166, 74),
  (2262, 59),
  (2359, 44),
  (2420, 48),
  (2466, 48),
  (2498, 24),
  (2502, 0.5),
)
roll = Line(
  (1971, 0), (2014, 6), (2092, 19), (2182, 52, 0), (2290, 39), (2360, 24), (2447, 6), (2502, 0)
)


def face(side, q, s, under=False):
  a, b = sin(q / SCALE), cos(q / SCALE)
  x = a * span_x(s)
  height = middle(s)
  if under:
    height -= b * (1 + 0.331 * a * a) * crown(s)
  else:
    height += b * (1 + 0.43 * a * a) * crown(s)
    height += b * 1.43 * roll(s) * exp(-(((abs(a) - 0.766) / 0.279) ** 2))
    height += b * cos(4.29 * a + 0.077 * s) * 0.79
  return np.array([X * side + x, height, s])


def cover(side):
  edge = trace(
    softened(
      [(-117, 2420), (-109, 2223), (0, 2216), (109, 2223), (117, 2420)], [15, 22, 31, 22, 15]
    ),
    8,
  )
  uv = [(asin(x / span_x(s)) * SCALE, s) for x, s in edge]

  def cloth(q, s):
    p = face(side, q, s)
    p[1] += 1.9 + 1.75 * sin(0.069 * s + 0.008 * p[0]) + 1.38 * sin(q * 0.073 + 0.01 * s)
    return p

  pad = panel(
    "Rear pad" + suffix(side),
    uv,
    [],
    [(q, s) for q in span(-65, 65, 46) for s in span(2219, 2419, 43)],
    cloth,
    UP,
    PAN,
    "Slate cloth",
    hem=(1.8, 8),
  )
  woven(pad, (1, 0, 0), (0, 1, 0.03), 0.283)
  welting(
    "Seating cord" + suffix(side),
    [cloth(q, s) - np.array([0, 1.25, 0]) for q, s in uv],
    1.53,
    UP,
    PAN,
    "Fell",
    loop=True,
  )
  return uv


def assemble():
  for side in SIDES:
    uv = cover(side)
    samples = intervals(
      1971, (1974, 4), (1998, 5), (2038, 6), (2103, 7), (2418, 27), (2470, 7), (2498, 5), (2502, 3)
    )
    around = span(-END, END, 52)
    edge = [(q, samples[0]) for q in around[:-1]] + [(END, s) for s in samples[:-1]]
    edge += [(q, samples[-1]) for q in around[:0:-1]] + [(-END, s) for s in samples[:0:-1]]

    def point(q, s, sign=side):
      return face(sign, q, s)

    panel(
      "Seat roll" + suffix(side),
      edge,
      [uv],
      [(q, s) for q in around[1:-1] for s in samples[1:-1]],
      point,
      UP,
      PAN,
      "Marine moquette",
      hem=(0, 0),
      cut=(0, 0),
    )
    patch(
      "Lower return" + suffix(side),
      [[face(side, q, s, True) for q in around] for s in samples],
      (0, -1, 0),
      PAN,
      "Seat sides",
    )
    for direction in SIDES:
      for offset in (-2.63, 2.63):
        q = direction * 1.26 * SCALE + offset
        track = [point(q, s) for s in samples[8:-8]]
        normal = [normalized(-unit_normal(point, q, s)) for s in samples[8:-8]]
        running_stitch("Squab stitch" + suffix(side), track, normal, PAN)
