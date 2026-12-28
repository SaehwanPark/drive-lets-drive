"""Pillars, gutters and double-curved roof. The side light and screens share the opening."""

from math import exp

import numpy as np
from flank import deck_slope, window_h, window_x
from metal import patch
from stations import SIDES, UP, Line, intervals, mix, ramp, span, suffix

ROOF = "30 Roof"
SIDESHELL = "31 Cantrails and posts"
CHANNEL = "32 Channels and seals"

# Distance parameter from the base of the A-pillar, over the cant rail,
# to the base of the rear pillar. The two sidelines have different rakes.
outside_s = Line(
  (0, 1518, 676),
  (0.24, 1675, 611),
  (0.76, 1991, 615),
  (1, 2146, 691),
  (1.45, 2578, 1065),
  (2, 3140, 926),
  (2.3, 3363, 701),
  (3, 3803, 643),
)
outside_h = Line(
  (0, 921.28, 331),
  (0.2, 997, 385),
  (0.68, 1177, 353),
  (0.88, 1243, 276),
  (1, 1272, 201),
  (1.15, 1293, 79),
  (1.5, 1307, 1),
  (1.82, 1301, -54),
  (2, 1281, -175),
  (2.13, 1250, -289),
  (2.53, 1118, -332),
  (2.94, 981, -308),
  (3, 961, -241),
)
outside_x = Line(
  (0, 727.7, -135),
  (0.15, 705, -168),
  (0.66, 604, -207),
  (1, 536, -164),
  (1.16, 519, -56),
  (1.43, 510, -11),
  (1.72, 509, 6),
  (2, 520, 92),
  (2.3, 558, 153),
  (2.73, 620, 155),
  (2.91, 651, 211),
  (3, 680, 433),
)
inside_s = Line(
  (0, 1616, 623),
  (0.24, 1758),
  (0.71, 2045, 617),
  (0.94, 2196, 774),
  (1.2, 2409, 865),
  (1.57, 2694, 792),
  (1.85, 2918, 676),
  (1.94, 2972, 420),
  (2.2, 3069, 332),
  (2.74, 3248, 328),
  (3, 3327, 296),
)
inside_h = Line(
  (0, 891, 345),
  (0.23, 975, 362),
  (0.75, 1170, 360),
  (0.92, 1224, 213),
  (1.06, 1247, 108),
  (1.3, 1267, 57),
  (1.57, 1278, 9),
  (1.83, 1278, -7),
  (1.94, 1271, -163),
  (2.14, 1207, -349),
  (2.77, 999, -337),
  (2.94, 949, -195),
  (3, window_h(3327), -64),
)
centre_h = Line(
  (1, 1298, 175),
  (1.15, 1322, 93),
  (1.35, 1336, 41),
  (1.524, 1340, 0),
  (1.79, 1332, -72),
  (2, 1304, -195),
)


def side_x(s, h):
  d = h - window_h(s)
  return window_x(s) - d * (0.475 + 0.000295 * d) + 8.7 * ramp(2770, 2966, s) * ramp(3340, 3100, s)


def edge(k):
  return np.array([outside_x(k), outside_h(k), outside_s(k)])


def reveal(k):
  s, h = inside_s(k), inside_h(k)
  return np.array([side_x(s, h), h, s])


def roof(k, q):
  x, h, s = edge(k)
  c = centre_h(k)
  fore = 76 * ramp(1.55, 1, k)
  aft = 92 * ramp(1.52, 2, k)
  return np.array([x * q, mix(c, h, q * q * (0.71 + 0.29 * q * q)), s + (aft - fore) * (1 - q * q)])


def post_skin(s, h):
  # Local cubic in height/station, fitted to both glazing lands and the
  # rear shoulder. Use physical planes instead of following the oblique
  # rows of the window cut. A change of rake must not crease the middle.
  u, v = (h - 1100) / 200, (s - 3400) / 400
  return (
    625.45
    - 137.94 * u
    - 68.13 * v
    - u * u * (38.86 + 6.55 * u + 9.94 * v)
    - u * v * (56.26 + 14.75 * v)
    - v * v * (22.64 - 10.55 * v)
  )


def buttress(s, h):
  # The short convex return at the deck follows the edge tangent, then
  # decays over a distance set by the actual lateral offset there.
  h0 = window_h(s)
  gap = window_x(s) - post_skin(s, h0)
  slope = post_skin(s, h0 + 1) - post_skin(s, h0)
  radius = max(1, gap / max(0.3, deck_slope(s) + slope))
  return post_skin(s, h) + gap * exp(-max(0, h - h0) / radius)


def helmet(k, t):
  # The crown rolls around the opening. A narrower ridge before the door
  # seal sends a second reflection down the pillar and around the quarter.
  a, b = reveal(k), edge(k)
  x, h, s = mix(a, b, t)
  crest = ramp(0.42, 1.11, k) * ramp(2.40, 1.85, k)
  bow = 4.4 + 1.7 * crest + 9.3 * ramp(1.89, 2.48, k)
  arch = 4 * t * (1 - t)
  # Correct the offset at the foot while keeping the rail's inclination.
  # Sliding along the side edge here would flatten the last strip to a line
  # and reverse the normal on its returned flange.
  foot = max(ramp(0.185, 0, k), ramp(2.73, 3, k))
  u = 0 if k < 1.5 else 3
  x0, h0, z0 = mix(reveal(u), edge(u), t)
  x += arch * bow * (1 - foot) + foot * (window_x(z0) - x0)
  h += arch * (3.4 + 5.2 * crest + 3.7 * ramp(1.98, 2.51, k)) * (1 - foot) + foot * (
    window_h(z0) - h0
  )
  if k > 1.9:
    forw = a[0] - buttress(a[2], a[1])
    aft = b[0] - buttress(b[2], b[1])
    seat = buttress(s, h) + (1 - t) ** 3 * forw + t**3 * aft
    x = mix(x, seat, ramp(1.9, 2.34, k))
  x += 1.2 * exp(-(((t - 0.08) / 0.08) ** 2)) * ramp(0, 0.13, k) * ramp(2.24, 1.92, k)
  return np.array([x, h, s])


def mirrored(side, p):
  return p * [side, 1, 1]


def cap():
  ks = intervals(1, (1.125, 10), (1.524, 25), (1.846, 21), (2, 12))
  qs = intervals(-1, (-0.77, 11), (0.77, 44), (1, 11))
  # End on a small standing seam. The gutter sits on its own folded lip.
  rows = [[roof(k, q) for q in qs] for k in ks]
  patch("Roof pressing", rows, UP, ROOF, roll=2.1, depth=16)


def rail(side):
  ks = intervals(
    0,
    (0.18, 13),
    (0.76, 24),
    (1.2, 32),
    (1.73, 24),
    (2.2, 30),
    (2.79, 43),
    (2.925, 17),
    (2.974, 10),
    (3, 12),
  )
  ts = intervals(0, (0.21, 9), (0.90, 18), (1, 5))
  rows = [[mirrored(side, helmet(k, t)) for t in ts] for k in ks]
  patch("Roof side" + suffix(side), rows, (side, 0.7, 0), SIDESHELL, roll=1.3, depth=12)
  rows = []
  for k in ks:
    x, h, s = reveal(k)
    a = ramp(0.53, 1.28, k) * ramp(2.53, 1.93, k)
    z = 15 * (ramp(1.25, 0.66, k) - ramp(1.85, 2.22, k))
    row = []
    for dx, dy, dz in [
      (-24, 9, -0.6),
      (-14, 8, -0.4),
      (-4, 4, -0.24),
      (0, -1, 0),
      (1, -5, 0.26),
      (-2, -9, 0.57),
      (-11, -12, 0.74),
      (-17, -14, 0.81),
      (-23, -22, 1),
    ]:
      row.append(((x + dx) * side, h + dy * (0.6 + 0.4 * a), s + dz * z))
    rows.append(row)
  patch("Side channel" + suffix(side), rows, (side, 0, 0), CHANNEL, "Moulding")
  rows = []
  for k in span(0.976, 2.021, 72):
    x, h, s = edge(k)
    rows.append(
      [
        ((x + dx) * side, h + dy, s)
        for dx, dy in [(-7, -7), (-5, 0.6), (-3, 1), (1, 1.2), (3, 0.62), (5, -6), (4, -17)]
      ]
    )
  patch("Rain channel" + suffix(side), rows, (side, 1, 0), CHANNEL, "Fold")


def assemble():
  cap()
  for side in SIDES:
    rail(side)
