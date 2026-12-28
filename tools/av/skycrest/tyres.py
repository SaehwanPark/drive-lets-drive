"""A 225/50 R16 radial section with sidewall bands and separate shoulder lugs."""

from itertools import pairwise
from math import cos, sin, tau

import numpy as np
from fittings import turn
from metal import connect, mesh, patch
from stations import OUT, SIDES, Line, intervals, mix, span
from wheel_frame import CENTRE, RADIUS, RUBBER, polar, wheel_point

# Nominal unladen dimensions in mm. Seat diameter is distinct from the lip OD.
wall = Line(
  (223, 104.7, 0),
  (227, 103.6, 0),
  (233, 105.9, 0.37),
  (244, 109.3, 0.22),
  (255, 111.3, 0.118),
  (264, 111.97, 0),
  (271, 111.78, -0.053),
  (280, 110.9, -0.15),
  (289, 109.1, -0.264),
  (295, 107.3, -0.36),
)
crown = Line(
  (0, RADIUS, 0),
  (41, 315.33, -0.018),
  (71, 314.53, -0.041),
  (84, 313.57, -0.131),
  (94, 311.2, -0.38),
  (100, 307.73, -0.9),
  (104, 302.58, -1.79),
  (107.65, 293.15, -3.34),
  (109.5, 285.3, -4.8),
)


def casing():
  cross = [
    (203.2, 84),
    (204.1, 99),
    (205.5, 100.8),
    (216.5, 101.6),
    (220, 102.5),
    (221.7, 104.1),
    (222.4, 104.6),
  ]
  cross += [(h, wall(h)) for h in intervals(223, (227, 7), (255, 11), (264, 4), (295, 15))]
  crown_base = [
    (297.5, -106.3),
    (299.6, -104.6),
    (301.35, -101.6),
    (303.55, -96.4),
    (305.45, -89),
    (306.51, -76),
    (307.24, -51),
    (307.62, -31),
    (307.88, 0),
  ]
  path = [(r, -d) for r, d in cross] + crown_base
  path += [(r, -d) for r, d in path[-2::-1]]
  path += [
    (213, 84),
    (220, 91),
    (244, 97),
    (266, 99),
    (283, 95),
    (290, 85),
    (293, 65),
    (295, 32),
    (295, 0),
    (295, -32),
    (293, -65),
    (290, -85),
    (283, -95),
    (266, -99),
    (244, -97),
    (220, -91),
    (213, -84),
    (203.2, -84),
  ]
  turn("Carcass", CENTRE, OUT, path, RUBBER, "Sidewall", 240)
  for side in SIDES:
    for i, (h, w, rise) in enumerate(
      [
        (230, 1.8, 1.1),
        (234, 0.67, 0.75),
        (241, 0.45, 0.42),
        (281, 0.67, 0.58),
        (283, 0.21, 0.38),
        (293.4, 0.51, 0.49),
      ]
    ):
      lip = []
      for u, v in [
        (1.1, -0.48),
        (1, 0.21),
        (0.56, 0.81),
        (0.1, 1),
        (-0.41, 0.94),
        (-0.96, 0.4),
        (-1.21, -0.4),
      ]:
        r = h + w * u
        lip.append((r, side * (wall(r) + v * rise)))
      if side < 0:
        lip.reverse()
      turn(f"Side rib {side}.{i}", CENTRE, OUT, lip, RUBBER, "Seal rubber", 216)


def tread_point(x, p, cut=0):
  return wheel_point(x, *polar(crown(abs(x)) - cut, p / RADIUS))


def schedule():
  # Vary the leading-edge spacing, retaining a clean join over one revolution.
  lengths = np.array([1 + 0.076 * sin(i * 1.79) + 0.046 * cos(i * 0.846) for i in range(72)])
  return np.r_[0, np.cumsum(lengths)] * (tau * RADIUS / lengths.sum())


def blocks():
  # The four drainage channels remain open down to the carcass. The main
  # ribs and buttress blocks have different pitch phases and edge radii.
  vertices, faces = [], []
  steps = schedule()
  for side in SIDES:
    for shoulder in (True, False):
      low, high = (62.9, 107.44) if shoulder else (23.8, 55.7)
      delay = (8.1 if side < 0 else 0) + (14.6 if shoulder else 0)
      us = intervals(0, (0.062, 1), (0.63, 5), (0.92, 5), (1, 2)) if shoulder else span(0, 1, 7)
      for k, (start, end) in enumerate(pairwise(steps)):
        vs = [0, 0.075, 0.31, 0.63, 0.93, 1]
        row = []
        xy = []
        for u in us if side > 0 else us[::-1]:
          line = []
          x = side * mix(low, high, u)
          if shoulder:
            skew = -10.6 * u + 2.6 * sin(3.76 * u)
            width = 2.72 + 2.1 * u * u + 0.64 * sin(k * 1.17 + 0.3)
          else:
            skew = 5.5 * u + 2.16 * sin(4.4 * u)
            width = 1.26 + 1.66 * u
          for v in vs:
            point = (x, mix(start + width / 2, end - width / 2, v) + skew + delay)
            line.append(len(xy))
            xy.append(point)
          row.append(line)
        first = len(vertices)
        vertices.extend(tread_point(x, p) for x, p in xy)
        for a, b in pairwise(row):
          faces.extend(connect([i + first for i in a], [i + first for i in b], loop=False))
        edge = row[0] + [r[-1] for r in row[1:-1]] + row[-1][::-1] + [r[0] for r in row[-2:0:-1]]
        # Four rounded edges turn downward into the grooves. Adjacent blocks
        # leave a narrow sipe on the intermediate ribs and a wider outer gap.
        uv = np.asarray(xy)[edge]
        tangent = np.roll(uv, -1, axis=0) - uv
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        normal = np.stack([-tangent[:, 1], tangent[:, 0]], axis=1)
        outward = (normal + np.roll(normal, 1, axis=0)) / (
          1 + (normal * np.roll(normal, 1, axis=0)).sum(axis=1)
        )[:, None]
        width = 0.81 if shoulder else 0.43
        prev = [i + first for i in edge]
        for inset, drop in ((0.64, 0.20), (0.95, 0.65), (1, 1.05), (1.39, 8.65)):
          pos = uv + outward * width * inset
          new = list(range(len(vertices), len(vertices) + len(edge)))
          vertices.extend(tread_point(x, p, drop) for x, p in pos)
          faces.extend(connect(new, prev))
          prev = new
  mesh("Variable pitch tread", vertices, faces, RUBBER, "Road rubber")


def centre_rib():
  left = [(306.9, -17.48), (313.34, -16.86), (314.81, -16.56), (315.2, -16.18), (315.49, -15.5)]
  middle = [(crown(abs(x)), x) for x in span(-14, 14, 9)]
  turn(
    "Centre rib",
    CENTRE,
    OUT,
    left + middle + [(r, -x) for r, x in left[::-1]],
    RUBBER,
    "Road rubber",
    256,
  )


def wear_bars():
  # The pointers sit over six shallow bridges in each of the four main grooves.
  for i in range(6):
    a = tau * i / 6
    for lane in (-59.3, -19.8, 19.8, 59.3):
      rows = []
      for d in span(lane - 4, lane + 4, 4):
        rows.append(
          [
            tread_point(d, a * RADIUS + u, h)
            for u, h in [
              (-3, 8.4),
              (-2.84, 7.1),
              (-2.3, 6.42),
              (-1, 6.2),
              (1, 6.2),
              (2.3, 6.42),
              (2.84, 7.1),
              (3, 8.4),
            ]
          ]
        )
      patch(f"Wear bar {i}.{lane}", rows, (0, *polar(1, a)), RUBBER, "Road rubber")


def assemble():
  casing()
  wear_bars()
  centre_rib()
  blocks()
