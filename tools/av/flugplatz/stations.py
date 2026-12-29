"""Section table, with separate crowns and open arch cuts.

The first coordinate is a mould station. The nose lip and transom retreat
towards the wheels at their outer edges. All other cuts are parallel to X.
"""

from itertools import pairwise
from math import cos, pi, sqrt

from meuspath.form import curve, ease, run

# station, shoulder root, crest, split line, half width, crown track
STATIONS = [
  (-2300, 360, 388, 270, 956, 853),
  (-2244, 380, 439, 277, 1001, 865),
  (-2130, 387, 520, 302, 1054, 882),
  (-1960, 405, 623, 363, 1091, 894),
  (-1799, 424, 707, 425, 1122, 908),
  (-1675, 439, 759, 425, 1143, 926),
  (-1500, 463, 802, 425, 1148, 940),
  (-1365, 476, 810, 425, 1149, 949),
  (-1188, 489, 787, 425, 1149, 945),
  (-1045, 500, 719, 425, 1145, 940),
  (-971, 504, 663, 425, 1135, 938),
  (-805, 533, 586, 464, 1118, 888),
  (-635, 551, 564, 478, 1097, 776),
  (-420, 567, 571, 489, 1070, 742),
  (-80, 573, 585, 507, 1041, 732),
  (255, 578, 600, 528, 1050, 771),
  (543, 590, 636, 536, 1082, 830),
  (760, 580, 671, 519, 1109, 876),
  (942, 546, 711, 483, 1126, 915),
  (1077, 498, 751, 441, 1146, 936),
  (1230, 464, 790, 441, 1152, 950),
  (1410, 438, 814, 441, 1155, 944),
  (1525, 417, 811, 441, 1156, 942),
  (1675, 396, 774, 441, 1154, 943),
  (1853, 385, 692, 441, 1139, 946),
  (1970, 390, 626, 448, 1108, 931),
  (2092, 413, 555, 453, 1045, 904),
  (2160, 438, 507, 449, 992, 866),
]

# Nose and rear spine camber, positive into the moving air.
SPINE = [
  (-2300, 4),
  (-2260, 9),
  (-1780, 18),
  (-1385, 27),
  (-1100, 17),
  (-765, 9),
  (-180, 8),
  (525, 10),
  (875, 39),
  (1120, 103),
  (1450, 151),
  (1740, 144),
  (1920, 99),
  (2092, 47),
  (2160, 22),
]

ARCHES = [(-1385, 414, 425, 362), (1465, 388, 441, 330)]


def world_z(x, z):
  return z + (134 * ease(-1800, -2300, z) - 79 * ease(1860, 2160, z)) * (x / 1000) ** 2


def outline(z):
  level, cap, belt, width, peak = curve(STATIONS, z)
  edge = belt
  for origin, horizontal, y, vertical in ARCHES:
    d = (z - origin) / horizontal
    if abs(d) < 1:
      edge = y + vertical * sqrt(max(0, 1 - d * d))
  return level, cap, belt, width, peak, edge


def spine(s, x, z):
  h = curve(STATIONS, z)[0]
  return s * x, h + curve(SPINE, z)[0] * (1 - (x / 570) ** 2), world_z(x, z)


def rail(s, z):
  h, c, _, w, p, e = outline(z)
  d = p - 570
  height = c - h
  # The inside rises quickly away from the front tub. The outer shoulder
  # rolls back through a small lip above the exposed tyre shoulder.
  f = ease(-2130, -1780, z) * ease(-780, -1130, z)
  g = ease(860, 1240, z) * ease(2120, 1720, z)
  # Keep the arch cut's vertical tangent local to the last few millimetres.
  # Limit crown roll smoothly as the available compression approaches zero.
  roll = ((c - e) ** -5 + 86**-5) ** (-0.2)
  return [
    (s * x, y, world_z(x, z))
    for x, y in [
      (570, h),
      (570 + d * 0.055, h + height * (0.025 + 0.059 * f)),
      (570 + d * 0.135, h + height * (0.108 + 0.174 * f)),
      (570 + d * 0.216, h + height * (0.256 + 0.182 * f)),
      (570 + d * 0.34, h + height * (0.494 + 0.124 * f + 0.022 * g)),
      (570 + d * 0.468, h + height * (0.741 + 0.060 * f + 0.043 * g)),
      (570 + d * 0.636, h + height * (0.901 + 0.018 * f + 0.027 * g)),
      (570 + d * 0.804, h + height * 0.978),
      (p, c),
      (p + 0.28 * (w - p), c - 0.020 * roll),
      (p + 0.54 * (w - p), c - 0.089 * roll),
      (p + 0.72 * (w - p), c - 0.212 * roll),
      (p + 0.867 * (w - p), c - 0.399 * roll),
      (p + 0.95 * (w - p), c - 0.629 * roll),
      (p + 0.99 * (w - p), c - 0.831 * roll - 0.045 * (c - e - roll)),
      (p + 0.999 * (w - p), c - 0.912 * roll - 0.505 * (c - e - roll)),
      (w, e),
    ]
  ]


def steps(extra=()):
  values = {z for z, *_ in STATIONS} | set(extra)
  for a, b in pairwise(STATIONS):
    values.update(run(a[0], b[0], 5))
  for z, r, _, _ in ARCHES:
    # Distribute closely around the steep returns at three and nine.
    values.update(round(z - r * cos(t), 4) for t in run(0, pi, 56))
  last = -4000
  for k in sorted(values):
    if k - last > 0.02:
      yield k
      last = k


def trace(s, x, z, dy=0):
  """Value on the transverse loft, including the rolled cap of each arch."""
  if x <= 570:
    u, h, t = spine(s, x, z)
  else:
    from meuspath.form import linear

    h, t = linear(rail(1, z), x)
    u = s * x
  return u, h + dy, t
