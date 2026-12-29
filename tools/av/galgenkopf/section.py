"""Body loft. X positive to the right, Y above the road and Z aft, in mm.

A station on the nose or transom has variable setback across its width.
Keep the four sides of the louvre cut and the windscreen sill coincident.
"""

from itertools import pairwise
from math import cos, pi, sqrt

from meuspath.form import curve, ease, run

# mould Z, half beam, inner edge of shoulder, its height, crest, side cut
PROFILE = [
  (-2312, 876, 463, 402, 421, 312),
  (-2260, 904, 469, 438, 463, 306),
  (-2170, 938, 478, 489, 523, 306),
  (-2075, 961, 491, 521, 593, 313),
  (-1930, 981, 513, 556, 679, 337),
  (-1840, 988, 528, 576, 716, 352),
  (-1712, 991, 543, 588, 746, 365),
  (-1624, 994, 555, 599, 761, 365),
  (-1490, 997, 567, 612, 786, 365),
  (-1340, 998, 569, 630, 801, 365),
  (-1190, 997, 567, 657, 795, 365),
  (-1122, 995, 565, 669, 787, 365),
  (-1030, 993, 568, 687, 771, 365),
  (-908, 987, 614, 713, 751, 510),
  (-818, 979, 694, 725, 748, 509),
  (-665, 956, 744, 732, 743, 504),
  (-471, 933, 767, 719, 729, 499),
  (-272, 927, 788, 699, 715, 482),
  (-121, 927, 793, 681, 704, 469),
  (191, 941, 795, 687, 711, 426),
  (468, 962, 776, 704, 741, 399),
  (692, 978, 721, 733, 780, 383),
  (854, 991, 636, 766, 808, 366),
  (965, 996, 557, 794, 826, 356),
  (1025, 999, 535, 803, 834, 356),
  (1240, 1004, 493, 819, 853, 356),
  (1410, 1005, 483, 811, 849, 356),
  (1570, 1005, 479, 792, 832, 356),
  (1795, 1001, 488, 763, 795, 356),
  (1940, 988, 503, 732, 772, 374),
  (2020, 970, 522, 717, 759, 397),
  (2130, 941, 532, 710, 736, 471),
  (2230, 895, 534, 715, 737, 546),
  (2290, 873, 545, 736, 743, 621),
]
ARCHES = [(-1310, 402, 365, 389), (1410, 385, 356, 388)]
CUT = (-1490, -1122)
TIP = -2312
END = 2290


def station(z):
  w, u, y, crest, edge = curve(PROFILE, z)
  for origin, r, base, rise in ARCHES:
    a = (z - origin) / r
    if abs(a) < 1:
      edge = base + rise * sqrt(1 - a * a)
      if origin < 0 and z >= -944:
        edge = max(510, edge)
  return w, u, y, crest, edge


def depth(z, x):
  return z + (184 * ease(-1760, TIP, z) - 139 * ease(1890, END, z)) * (x / 1000) ** 2


def shoulders(s, z):
  w, u, y, c, e = station(z)
  d = w - u
  # The outboard fold rolls down to the wheel opening. There is a short
  # nearly flat land for the four vanes between indices 3 and 9.
  flat = ease(-1744, -1490, z) * ease(-900, -1122, z)
  width = (630 - u) * flat + d * 0.194 * (1 - flat)
  q = (907 - u) * flat + d * 0.758 * (1 - flat)
  a = c - (31 * flat + 0.113 * (c - y) * (1 - flat))
  b = c - 0.147 * (c - e)
  keys = [
    (u, y),
    (u + width * 0.34, y + 0.393 * (a - y)),
    (u + width * 0.68, y + 0.803 * (a - y)),
    (u + width, a),
    (u + width + (q - width) * 0.134, c - (c - a) * 0.386),
    (u + width + (q - width) * 0.288, c - (c - a) * 0.069),
    (u + width + (q - width) * 0.46, c),
    (u + width + (q - width) * 0.65, c - 1.24),
    (u + width + (q - width) * 0.86, c - 4.1),
    (u + q, c - 8.2),
    (u + q + (d - q) * 0.41, c - 10.7 - 0.033 * (c - e)),
    (u + q + (d - q) * 0.685, 0.5 * (c - 10.5 + b)),
    (w - (d - q) * 0.15, c - 0.245 * (c - e)),
    (w - (d - q) * 0.064, c - 0.437 * (c - e)),
    (w - (d - q) * 0.015, c - 0.71 * (c - e)),
    (w, e),
  ]
  return [(s * x, h, depth(z, x)) for x, h in keys]


def steps(*extra):
  knots = sorted(set([x[0] for x in PROFILE] + list(extra)))
  zs = set(knots)
  for a, b in pairwise(knots):
    zs.update(run(a, b, max(1, round((b - a) / 30))))
  for origin, r, *_ in ARCHES:
    zs.update(round(origin + r * cos(t), 5) for t in run(0, pi, 48))
  return sorted(zs)


def centre(s, z, t):
  _, u, h, _, _ = station(z)
  x = u * t
  camber = curve(
    [
      (TIP, -13),
      (-2170, 5),
      (-1840, 32),
      (-1540, 20),
      (-1080, 19),
      (-908, 8),
      (960, 109),
      (1528, 102),
      (1900, 61),
      (2020, 16),
      (2130, 7),
      (END, 0),
    ],
    z,
  )[0]
  return s * x, h + camber * (1 - t * t), depth(z, x)


def crown(s, z, t):
  half, h, edge = curve(
    [
      (-326, 421, 1082, 1036),
      (-216, 472, 1103, 1043),
      (-72, 494, 1111, 1044),
      (35, 501, 1112.0875, 1040),
      (168, 506, 1105, 1031),
      (342, 514, 1084, 1009),
      (559, 495, 1041, 969),
      (800, 446, 975, 920),
      (969, 385, 928, 883),
    ],
    z,
  )
  return s * t * half, h + (edge - h) * (0.45 * t**2 + 0.55 * t**5), z
