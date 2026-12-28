"""Rear bumper, separate registration pocket, towing eyes and lower roll."""

from math import cos, sin, tau

from fittings import fastener
from flank import outer
from metal import patch
from quarters import aperture
from stations import AFT, SIDES, Line, intervals, mix, ramp, span, suffix
from trimmed import panel

BUMPER = "43 Rear bumper"
POCKET = "44 Registration recess"

# Height above ground -> centre section. The lower roll stands out
# behind a much deeper return, visible in profile under the plate.
centre = Line(
  (314, 4318, 2.5),
  (339, 4402, 3.3),
  (359, 4469, 2.4),
  (379, 4493, 0.52),
  (388, 4495, 0),
  (397, 4492, -0.89),
  (402, 4478, -1.9),
  (410, 4478, 0.79),
  (449, 4512, 0.75),
  (501, 4537, 0.24),
  (563, 4544, 0.046),
  (603, 4545, 0),
  (625, 4544, -0.15),
  (638, 4537, -1.16),
  (649, 4516, -2.8),
  (658, 4492, -1.69),
  (664, 4482, -0.38),
)
edge = Line(
  (314, 4290, 1.8),
  (341, 4354, 2.55),
  (368, 4412, 1.46),
  (385, 4428, 0.51),
  (395, 4431, 0),
  (406, 4426, -0.55),
  (425, 4429, 0.49),
  (474, 4466, 0.58),
  (529, 4480, 0.062),
  (607, 4482, 0),
  (630, 4479, -0.32),
  (642, 4469, -1.85),
  (658, 4436, -1.15),
  (665, 4431, -0.55),
)
HALF = 710
STOP = 935


def corner(t, h):
  # Start tangent matches the bumper arc. End tangent turns onto the flank
  # just behind the upright bumper joint in the pressed rear quarter.
  z0 = edge(h)
  z1 = 4357.7 - (668 - h) * 0.095
  x1 = outer(z1, h) - 0.45
  dx = min(65, (x1 - HALF) * 0.61)
  dz = (edge(h) - centre(h)) * dx * 2 / HALF
  r = 1 - t
  x = (
    HALF * r**3
    + 3 * (HALF + dx) * t * r * r
    + 3 * (x1 - 0.09 * (z0 - z1) * 0.43) * t * t * r
    + x1 * t**3
  )
  z = z0 * r**3 + 3 * (z0 + dz) * t * r * r + 3 * mix(z0, z1, 0.49) * t * t * r + z1 * t**3
  return x, h, z


def skin(u, h):
  q = abs(u)
  if q <= HALF:
    return u, h, mix(centre(h), edge(h), (q / HALF) ** 2)
  x, h, z = corner((q - HALF) / (STOP - HALF), h)
  return (-x if u < 0 else x), h, z


def base(u):
  return 338 + 5 * ramp(658, 908, abs(u))


def stations():
  v = intervals(0, (280, 18), (410, 10), (635, 20), (710, 9), (935, 36))
  return [-x for x in v[:0:-1]] + v


def cover():
  us = stations()
  hs = intervals(343, (372, 8), (395, 8), (413, 10), (460, 12), (606, 16), (644, 10), (664, 11))
  outline = [(u, base(u)) for u in us] + [(935, h) for h in hs[1:]]
  outline += [(u, 664) for u in us[-2::-1]] + [(-935, h) for h in hs[-2:0:-1]]
  samples = [(u, h) for u in us[1:-1] for h in hs[:-1]]
  openings = [aperture(0, 498, 521, 136, 17), *[aperture(x, 415, 33, 68, 15) for x in (-513, 513)]]
  panel("Rear cover", outline, openings, samples, skin, AFT, BUMPER, hem=(2, 12), cut=(2.3, 10))
  rows = []
  for u in us:
    x, h, s = skin(u, base(u))
    rows.append(
      [(x * (1 - 0.23 * d), h + 1.5 + 9 * d, mix(s, 4100, d)) for d in (0, 0.13, 0.48, 1)]
    )
  patch("Rear bumper return", rows, (0, -1, 0), BUMPER, "Moulding", roll=1.2, depth=5)
  rows = []
  for u in us:
    x, h, s = skin(u, 664)
    q = ramp(696, 899, abs(u))
    sign = 1 if x >= 0 else -1
    rows.append([(x - q * 14 * sign, h + d, s - (1 - q) * 13) for d in (-21, -7, 3, 22)])
  patch("Rear cover joint", rows, AFT, BUMPER, "Backing")


def pocket():
  rows = []
  for scale, d in [(1.03, 19), (0.985, 6), (0.954, 12), (0.937, 34), (0.927, 59), (0.91, 94)]:
    row = []
    for x, h in aperture(0, 498, 521, 136, 17):
      x *= scale
      h = 498 + (h - 498) * scale
      row.append((x, h, skin(x, h)[2] - d))
    rows.append(row)
  patch("Plate cove", rows, AFT, POCKET, "Moulding", wrap=True)
  patch(
    "Plate back",
    [[(x, h, 4419) for x in span(-262, 262, 12)] for h in span(411, 598, 9)],
    AFT,
    POCKET,
    "Backing",
    roll=2,
    depth=8,
  )
  for side in SIDES:
    point = side * 214
    rows = []
    for d, f in [(-32, 1.1), (-6, 1.01), (0, 0.98), (1, 0.94), (0, 0.88), (-4, 0.83), (-14, 0.81)]:
      rows.append(
        [
          (point + (x - point) * f, 501 + (y - 501) * f, 4467 + d + 0.29 * (501 - y))
          for x, y in aperture(point, 501, 71, 111, 9)
        ]
      )
    patch("Reversing light socket" + suffix(side), rows, AFT, POCKET, "Moulding", wrap=True)

  def plate(x, y):
    return x, y, 4525 + 0.235 * (463 - y)

  rows = [[plate(x, y) for x in span(-165, 165, 21)] for y in span(381, 545, 13)]
  patch("Rear registration plate", rows, AFT, POCKET, "Fold", roll=2.1, depth=4.4)
  rows = [[(x, y, plate(x, y)[2] - 7) for x in span(-171, 171, 17)] for y in span(376, 549, 16)]
  patch("Rear plate frame", rows, AFT, POCKET, "Moulding", roll=2.6, depth=19)
  for x in (-105, 105):
    fastener("Plate screw " + str(x), plate(x, 523), (0, 0.235, 1), POCKET, 6.5)


def tow(side):
  x = 513 * side
  name = suffix(side)
  # Narrow relieved socket and a real opening in the bent steel hook.
  rows = []
  for k, d in [(1.07, 11), (0.93, 6), (0.88, 15), (0.78, 37)]:
    rows.append(
      [
        (x + (u - x) * k, 415 + (h - 415) * k, skin(u, h)[2] - d)
        for u, h in aperture(x, 415, 33, 68, 15)
      ]
    )
  patch("Tow recess" + name, rows, AFT, BUMPER, "Backing", wrap=True)
  patch(
    "Tow cover" + name,
    [[(u, h, 4392) for u in (x - 32, x + 32)] for h in (367, 469)],
    AFT,
    BUMPER,
    "Backing",
  )
  rows = []
  for a in span(-2.12, 2.12, 34):
    rows.append(
      [
        (x + 6.4 * cos(b), 416 + (19 + 6.4 * sin(b)) * sin(a), 4441 + (44 + 6.4 * sin(b)) * cos(a))
        for b in span(0, tau, 16)[:-1]
      ]
    )
  patch("Tow eye" + name, rows, (1, 0, 0), BUMPER, "Moulding", wrap=True, closed=True)


def assemble():
  cover()
  pocket()
  for side in SIDES:
    tow(side)
