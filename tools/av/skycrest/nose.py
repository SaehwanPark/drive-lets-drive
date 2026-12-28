"""Wrapped bumper fascia and separate lower spoiler. u continues around each cheek."""

from math import asin, cos, exp, sin, sqrt

from flank import arch_clearance, outer
from metal import patch
from stations import FORE, SIDES, Line, intervals, mix, ramp, span
from trimmed import panel, softened, trace

COVER = "20 Bumper"
LIP = "21 Chin spoiler"
# Parameter u is x to 700, wraps through the corner between 700 and 1000,
# then follows the side by station. v is height above the static road.
apex = Line(
  (165, 56, 0.0),
  (194, 48, 0),
  (228, 63, 0.46),
  (258, 89, 0.40),
  (273, 88, -0.17),
  (340, 67, -0.35),
  (410, 34, -0.57),
  (459, 7, -0.40),
  (486, 0, 0),
  (527, 6, 0.26),
  (557, 18, 0.66),
  (572, 29, 1.24),
  (584, 51, 2.5),
  (600, 101, 2.5),
)
cheek = Line(
  (160, 194, -0.1),
  (194, 191, 0),
  (225, 202, 0.46),
  (257, 211, 0.16),
  (270, 210, -0.16),
  (314, 199, -0.22),
  (381, 187, -0.20),
  (424, 174, -0.46),
  (466, 147, -0.57),
  (500, 137, 0),
  (544, 145, 0.25),
  (576, 165, 1.22),
  (598, 220, 4),
  (622, 286, 2),
)
header = Line(
  (0, 582, 0),
  (310, 585, 0.02),
  (663, 596, 0.05),
  (845, 603, 0.046),
  (1000, 612, 0.015),
  (1290, 603, -0.04),
)
split = Line((0, 267, 0), (336, 267, 0), (720, 269, 0.019), (950, 270, -0.024), (1190, 262, -0.04))
base = Line(
  (0, 189, 0), (324, 183, -0.04), (650, 176, -0.014), (905, 169, -0.01), (1160, 174, 0.015)
)


def face_depth(u, h):
  # Surround of the cooler turns in further than the two pressed cheeks.
  bowl = 22 * exp(-(((u - 368) / 95) ** 2)) * ramp(510, 458, h) * ramp(215, 274, h)
  mount = 25 * ramp(185, 155, u) * ramp(524, 503, h) * ramp(419, 447, h)
  return mix(apex(h), cheek(h), (u / 700) ** 2) + bowl + mount


junction = Line(
  (158, 801, 0.37),
  (190, 810, 0.18),
  (259, 816, 0.031),
  (286, 817.2, 0.076),
  (352, 821.7, 0.061),
  (433, 825.8, 0.037),
  (488, 827.1, 0),
  (551, 821.8, -0.135),
  (612, 815, -0.044),
)


def sweep(h):
  # Follow the actual arch rather than fading into a second surface near
  # the corner. Set the longitudinal radius and its tangent once, at the
  # joint between the face and the side of the bumper.
  end = 952 - sqrt(378**2 - max(0, h - 330) ** 2)
  span = end - 425
  start = junction(h)
  stop = outer(end, h) + 5.35 * ramp(17, -8, 0)
  mean = (stop - start) / span
  return start, mean + 0.04, 0.04 / span


def flank(s, h):
  start, slope, turn = sweep(h)
  x = start + (s - 425) * (slope - turn * (s - 425))
  return x - 5.35 * ramp(17, -8, arch_clearance(s, h))


def corner(t, h):
  # Match both tangents and the curvature of the side run. Different
  # section depths remain free to roll continuously beneath each lamp.
  s0 = face_depth(700, h)
  x1, slope, turn = sweep(h)
  dzdx = (cheek(h) - apex(h)) / 350
  advance = 425 - s0
  handle = 0.43 * advance
  dx = (x1 - 700 - slope * advance - 3 * turn * handle**2) / (1 - slope * dzdx)
  r = 1 - t
  x = 700 * r**3 + 3 * (700 + dx) * t * r * r + 3 * (x1 - slope * handle) * t * t * r + x1 * t**3
  s = s0 * r**3 + 3 * (s0 + dx * dzdx) * t * r * r + 3 * (425 - handle) * t * t * r + 425 * t**3
  return x, s


def wrap(u, h):
  q = abs(u)
  if q <= 700:
    return u, h, face_depth(q, h)
  if q <= 1000:
    x, s = corner((q - 700) / 300, h)
  else:
    s = 425 + (q - 1000)
    x = flank(s, h)
  return (-x if u < 0 else x), h, s


def midport():
  return trace(softened([(-366, 279), (366, 279), (360, 466), (-360, 466)], [11, 11, 38, 38]), 14)


def duct(side, low):
  if low:
    path = [(414, 209), (629, 209), (658, 216), (674, 251), (421, 251)]
    setback = (14, 14, 10, 11, 11)
  else:
    path = [(488, 306), (656, 306), (696, 316), (724, 435), (502, 435)]
    setback = (22, 16, 21, 25, 15)
  return trace(softened(path, setback), 9) * [side, 1]


def stations(end):
  positive = intervals(
    0, (145, 9), (193, 9), (321, 10), (402, 11), (700, 25), (1000, 42), (end, 22)
  )
  return [-x for x in positive[:0:-1]] + positive


def fascia():
  arch = [(952 - 378 * cos(a) + 575, 330 + 378 * sin(a)) for a in span(0, asin(273 / 378), 24)]
  leg = [(1149, h) for h in span(split(1149), 330, 8)[:-1]] + arch
  top = [(u, header(abs(u))) for u in stations(arch[-1][0])[1:-1]]
  bottom = [(u, split(abs(u))) for u in stations(1149)[1:-1]]
  edge = leg + top[::-1] + [(-u, h) for u, h in leg[::-1]] + bottom
  samples = [
    (u, h)
    for u in stations(1275)
    for h in intervals(276, (438, 12), (470, 5), (516, 6), (549, 4), (618, 14))
  ]
  for distance in (4, 10, 18, 36):
    samples.extend((u, header(abs(u)) - distance) for u in stations(1260))
  holes = [midport(), *(duct(sign, False) for sign in SIDES)]
  panel("Bumper cover", edge, holes, samples, wrap, FORE, COVER, hem=(2.25, 12), cut=(4.1, 10))


def chin():
  def mould(u, h):
    x, h, z = wrap(u, h)
    a = ramp(685, 933, abs(u))
    k = ramp(24, 0, h - base(abs(u))) ** 1.5
    return x - (1 if x > 0 else -1) * a * 13 * k, h, z + (1 - a) * k * 18

  top = [(u, split(abs(u)) - 6) for u in stations(1149)]
  bottom = [(u, base(abs(u))) for u in stations(1149)]
  side = [(1149, h) for h in span(bottom[-1][1], top[-1][1], 10)[1:-1]]
  samples = [(u, h) for u in stations(1149)[1:-1] for h in span(172, 261, 14)]
  samples.extend(
    (u, base(abs(u)) + distance) for u in stations(1149)[1:-1] for distance in (3, 7, 13, 20)
  )
  panel(
    "Lower spoiler",
    bottom + side + top[::-1] + [(-u, h) for u, h in side[::-1]],
    [duct(j, True) for j in SIDES],
    samples,
    mould,
    FORE,
    LIP,
    "Fold",
    hem=(2.4, 13),
    cut=(2.3, 8),
  )
  # Concealed gasket and horizontal return along the underside.
  gasket = []
  under = []
  for u in stations(1149):
    sign = 1 if u >= 0 else -1
    a = ramp(690, 970, abs(u))
    x, h, z = mould(u, base(abs(u)))
    under.append(
      [(x - sign * a * d, h + 1.8 + 0.081 * d, z + (1 - a) * d) for d in (0, 12, 42, 87)]
    )
    x, h, z = wrap(u, split(abs(u)))
    gasket.append([(x - sign * a * 8, h + k, z + (1 - a) * 10) for k in (-14, 6)])
  patch("Spoiler gasket", gasket, FORE, LIP, "Backing")
  patch("Spoiler return", under, (0, -1, 0), LIP, "Fold", roll=1.25, depth=5)


def assemble():
  fascia()
  chin()
