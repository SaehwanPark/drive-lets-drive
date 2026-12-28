"""One-piece front sports seats. Cut the shoulder opening right through both skins."""

from math import asin, cos, exp, pi, sin

import numpy as np
from formed import rectangle, welting
from metal import normalized, patch
from stations import AFT, FORE, SIDES, Line, intervals, mix, ramp, span, suffix
from textiles import running_stitch, woven
from trimmed import panel, softened, trace, unit_normal

BACK = "80 Front seat backs"
X = 343
HOLE = 1002
SCALE = 110
END = pi * SCALE / 2

# The clear shoulder hole in N210 locates the crown some 180 mm aft of the
# driver's eye. Y36, Y37 and Y48 supply the lumbar bulge and shoulder widths.
width = Line(
  (335, 181),
  (401, 207),
  (515, 229, 0),
  (615, 223),
  (707, 207, 0),
  (814, 216),
  (866, 222, 0),
  (913, 210),
  (965, 168),
  (1038, 132),
  (1102, 107),
  (1130, 84),
  (1143, 54),
  (1148, 21),
  (1149, 0.5),
)
spine = Line(
  (335, 2408),
  (420, 2422),
  (508, 2446),
  (636, 2482),
  (772, 2546),
  (837, 2566),
  (943, 2578),
  (1030, 2586),
  (1090, 2596),
  (1130, 2614),
  (1148, 2646),
  (1149, 2651),
)
thickness = Line(
  (335, 123),
  (501, 117),
  (664, 109),
  (812, 99),
  (934, 106),
  (1062, 109),
  (1109, 93),
  (1138, 60),
  (1148, 14),
  (1149, 0.5),
)
sides = Line(
  (335, 66),
  (424, 124),
  (541, 141, 0),
  (630, 126),
  (750, 82),
  (843, 67),
  (890, 47),
  (937, 11),
  (975, 0, 0),
  (1149, 0),
)


def face_point(side, rear, q, h):
  u = sin(q / SCALE)
  c = cos(q / SCALE) * (1 + 0.28 * u * u)
  w = width(h)
  t = thickness(h)
  # A crown rounding over into the outer roll, with a recessed central panel.
  x = u * w
  wing = sides(h)
  at = spine(h)
  round_off = 13 * abs(u) ** 5 * ramp(965, 1053, h) * ramp(1148, 1135, h)
  rim = at + t * 0.5 - wing * 0.21 + round_off
  if rear:
    s = rim + c * (t * 0.5 + wing * 0.21)
  else:
    s = rim - c * (t * 0.5 - wing * 0.21)
    s -= c * wing * 1.19 * exp(-(((abs(u) - 0.806) / 0.274) ** 2))
  return np.array([side * X + x, h, s])


def uv(x, h):
  return (SCALE * asin(x / width(h)), h)


def slot(size):
  return [(x, y + HOLE) for x, y in rectangle(127 + 2 * size, 58 + 2 * size, 23 + size, 9)]


def passage(side):
  rows = []
  for d, step in [
    (12, 0),
    (8, 0.007),
    (4, 0.022),
    (1, 0.053),
    (0, 0.098),
    (0.1, 0.167),
    (-0.6, 0.23),
    (-0.7, 0.78),
    (0, 0.87),
    (1, 0.931),
    (4, 0.976),
    (8, 0.993),
    (12, 1),
  ]:
    row = []
    for x, h in slot(d):
      q, v = uv(x, h)
      a = face_point(side, False, q, v)
      b = face_point(side, True, q, v)
      row.append(mix(a, b, step))
    rows.append(row)
  end = suffix(side)
  patch("Shoulder aperture" + end, rows[:6], (1, 0.2, -1), BACK, "Marine moquette", wrap=True)
  patch("Passage" + end, rows[5:9], (1, 0.2, 0), BACK, "Collar", wrap=True)
  patch("Rear turn" + end, rows[8:], (1, 0, 1), BACK, "Seat sides", wrap=True)


def insert(side):
  # Cloth turns over into the piping. Inset the insert rather than placing
  # a second flat rectangle in front of the seat.
  boundary = trace(
    softened([(-116, 401), (116, 401), (100, 870), (0, 881), (-100, 870)], [24, 24, 29, 43, 29], 8),
    9,
  )
  boundary = np.array([uv(x, h) for x, h in boundary])

  def cloth(q, h):
    p = face_point(side, False, q, h)
    u, hx = (p[0] - side * X) / 110, (h - 401) / 480
    fullness = max(0, 1 - u * u) * sin(pi * hx)
    fold = sin(0.091 * h + u * 3 + 1.21) + 0.44 * sin(0.185 * h + u * 9 + 2.78)
    p[2] -= 2.8 + 4.6 * fullness + 1.3 * fold * (0.15 + 0.85 * u * u)
    return p

  ob = panel(
    "Flannel" + suffix(side),
    boundary,
    [],
    [(q, h) for h in span(406, 876, 82) for q in span(-66, 66, 61)],
    cloth,
    FORE,
    BACK,
    "Slate cloth",
    hem=(2.2, 12),
  )
  woven(ob, (1, 0, 0), (0, -0.36, 0.935))
  welting(
    "Insert piping" + suffix(side),
    [cloth(q, h) + np.array([0, 0, 2]) for q, h in boundary],
    2.1,
    FORE,
    BACK,
    "Fell",
    loop=True,
  )
  return boundary


def backrest(side, rear, centre):
  def point(q, h):
    return face_point(side, rear, q, h)

  rings = intervals(
    335, (415, 7), (880, 38), (934, 7), (1072, 21), (1128, 8), (1144, 6), (1148, 4), (1149, 2)
  )
  top = span(-END, END, 52)
  edge = [(q, 335) for q in top[:-1]] + [(END, h) for h in rings[:-1]]
  edge += [(q, 1149) for q in top[:0:-1]] + [(-END, h) for h in rings[:0:-1]]
  holes = [[uv(x, h) for x, h in slot(12)]]
  if not rear:
    holes.append(centre)
  samples = [(q, h) for h in rings[1:-1] for q in top[1:-1]]
  surface = "Seat sides" if rear else "Marine moquette"
  panel(
    ("Rear skin" if rear else "Winged foam") + suffix(side),
    edge,
    holes,
    samples,
    point,
    AFT if rear else FORE,
    BACK,
    surface,
    hem=(0, 0),
    cut=(0, 0),
  )
  if rear:
    return
  for sign in SIDES:
    theta = sign * 1.34
    for offset in (-2.8, 2.8):
      q = theta * SCALE + offset
      pts = [point(q, h) for h in rings[5:-8]]
      normals = [normalized(-unit_normal(point, q, h)) for h in rings[5:-8]]
      running_stitch("Bolster seam" + suffix(side), pts, normals, BACK)


def assemble():
  for side in SIDES:
    opening = insert(side)
    backrest(side, False, opening)
    backrest(side, True, opening)
    passage(side)
