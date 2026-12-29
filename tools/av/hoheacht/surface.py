"""The seam between the fenders, door shoulder and lid is the shared datum.

z grows towards the tail. u goes from outer lip (0) to the inboard rail
(1). Keep the axle locations from the game even at full bump and lock.
"""

from math import cos, pi, sin, sqrt

from meuspath.form import curve, outer, run, skin

# z, waist x and y, inner x and y, height of the crown above the inner rail.
STATIONS = [
  (-2115, 758, 527, 423, 557, 3),
  (-2015, 839, 541, 462, 617, 11),
  (-1900, 884, 550, 490, 672, 30),
  (-1750, 914, 554, 529, 723, 60),
  (-1595, 932, 560, 559, 757, 83),
  (-1410, 939, 562, 592, 786, 81),
  (-1210, 943, 558, 624, 813, 62),
  (-1020, 938, 553, 663, 837, 38),
  (-835, 921, 550, 707, 858, 18),
  (-713, 902, 551, 757, 882, 6),
  (-481, 880, 555, 775, 899, 4),
  (-218, 870, 557, 779, 913, 3),
  (165, 866, 560, 775, 924, 5),
  (482, 885, 564, 756, 938, 11),
  (684, 914, 566, 734, 944, 15),
  (865, 939, 567, 710, 950, 22),
  (1104, 949, 566, 678, 949, 31),
  (1247, 950, 566, 656, 942, 35),
  (1430, 948, 566, 623, 915, 44),
  (1610, 941, 563, 585, 891, 42),
  (1732, 933, 559, 546, 883, 32),
  (1848, 923, 553, 516, 869, 19),
  (1960, 904, 547, 489, 848, 14),
  (2064, 866, 541, 451, 820, 8),
]


def rail(z):
  return curve(STATIONS, z)[2:4]


def edge(z):
  x, y, *_ = curve(STATIONS, z)
  delta = z + 1210 if z < 0 else z - 1247
  reach = 418 if z < 0 else 410
  return x, max(y, 357 + sqrt(max(0, reach * reach - delta * delta)))


def panel(s, u, z):
  x0, y0 = edge(z)
  x1, y1, h = curve(STATIONS, z)[2:]
  a = pi * 0.5 * u
  # The headlight rises onto a separate crown on either side of the hood.
  x = x1 + (x0 - x1) * cos(a)
  y = y0 + (y1 - y0) * sin(a) + h * sin(pi * u) ** 1.25
  return s * x, y, z


def station(a, b, n):
  return sorted({*run(a, b, n), *(v for v in (-1575, -837, 895, 1598) if a < v < b)})


def band(name, s, a, b, n, mat, parent, u0=0, u1=1, width=18):
  return skin(
    name,
    [[panel(s, u, z) for u in run(u0, u1, width)] for z in station(a, b, n)],
    mat,
    parent,
    flip=s < 0,
  )


def bevel_rect(a, b, step=8):
  # A square boundary and its round counterpart, both in parameter space.
  # Keep uniform edge spacing on the outside for the adjacent panels.
  for i in range(4):
    for j in range(2 * step):
      t = -1 + j / step
      c, d = ((1, t), (-t, 1), (-1, -t), (t, -1))[i]
      theta = (i - 0.5 + j / (step * 2)) * pi / 2
      x, y = cos(theta), sin(theta)
      yield c, d, (1 if x >= 0 else -1) * abs(x) ** a, (1 if y >= 0 else -1) * abs(y) ** b


def surround(name, s, a, b, project, mat, parent, n=10):
  bounds, lip = [], []
  for u, v, x, y in bevel_rect(*project[0], step=n):
    bounds.append(((u + 1) / 2, (a + b) / 2 + (b - a) * v / 2))
    lip.append(project[1](x, y))
  rows = [
    [panel(s, *outer(p, q, t)) for p, q in zip(bounds, lip)]
    for t in [0, 0.26, 0.46, 0.68, 0.83, 0.945, 1]
  ]
  skin(name, rows, mat, parent, wrap=True, flip=s < 0)
  return rows[-1]


def sides():
  return ((-1, 'L'), (1, 'R'))
