"""Continuous low wing. The upper surface turns into the outsides of the two feet."""

from math import cos, radians, sin, tau

from flank import window_h
from metal import patch
from stations import SIDES, Line, intervals, mix, ramp, span, suffix

GROUP = "46 Rear spoiler"
# Stations go around the bend in the airfoil. The final section sits
# on the boot skin and pitches down with it towards the rear.
lateral = Line(
  (0, 0, 1),
  (430, 430, 1),
  (545, 545, 1),
  (574, 573, 0.91),
  (601, 595, 0.70),
  (635, 616, 0.55),
  (671, 634, 0.43),
  (710, 646, 0.27),
)
level = Line(
  (0, 1072, 0),
  (430, 1068, -0.022),
  (545, 1063, -0.059),
  (574, 1058, -0.32),
  (601, 1041, -0.73),
  (635, 1014, -0.85),
  (671, 982, -0.943),
  (710, 947, -0.889),
)
rotate = Line(
  (0, 0, 0),
  (430, 1.5, 0.003),
  (545, 4.5, 0.08),
  (574, 20, 0.95),
  (601, 45, 0.79),
  (635, 60, 0.27),
  (671, 70, 0.22),
  (710, 76, 0.13),
)
leading = Line(
  (0, 4210, 0),
  (510, 4212, 0.006),
  (553, 4210, -0.084),
  (585, 4201, -0.54),
  (608, 4182, -1.035),
  (643, 4138, -1.38),
  (679, 4094, -1.32),
  (702, 4068, -0.79),
  (710, 4066, 0.12),
)
trailing = Line(
  (0, 4421, 0),
  (431, 4424, 0.013),
  (557, 4429, 0.036),
  (582, 4429, -0.109),
  (607, 4417, -0.58),
  (637, 4397, -0.61),
  (685, 4366, -0.54),
  (710, 4354, -0.56),
)
thickness = Line(
  (0, 34, 0),
  (495, 33, -0.005),
  (580, 34, 0.039),
  (610, 29, -0.21),
  (641, 24, -0.071),
  (694, 22, 0),
  (710, 20, -0.3),
)

# Leading edge, convex upper skin, radiused trailing corner and concave lower skin.
FOIL = [
  (0, -0.47),
  (0.008, -0.32),
  (0.025, -0.20),
  (0.054, -0.083),
  (0.093, 0.014),
  (0.18, 0.145),
  (0.33, 0.30),
  (0.52, 0.476),
  (0.69, 0.665),
  (0.83, 0.872),
  (0.9, 0.97),
  (0.938, 1),
  (0.970, 0.977),
  (0.987, 0.902),
  (0.997, 0.788),
  (1, 0.65),
  (0.993, 0.443),
  (0.97, 0.117),
  (0.932, -0.24),
  (0.885, -0.576),
  (0.848, -0.78),
  (0.818, -0.847),
  (0.781, -0.869),
  (0.714, -0.86),
  (0.61, -0.863),
  (0.48, -0.91),
  (0.312, -0.971),
  (0.17, -1),
  (0.095, -0.985),
  (0.041, -0.906),
  (0.016, -0.791),
  (0.004, -0.63),
]


# At the foot the section is nearly rectangular, with rolled edges on all
# four sides. Keeping the thin aerofoil section here would twist its nose.
SHOE = [
  (0, 0),
  (0.002, 0.35),
  (0.008, 0.64),
  (0.018, 0.84),
  (0.038, 0.94),
  (0.115, 0.989),
  (0.27, 1),
  (0.48, 1),
  (0.68, 0.992),
  (0.84, 0.977),
  (0.938, 0.95),
  (0.966, 0.90),
  (0.982, 0.81),
  (0.992, 0.665),
  (0.998, 0.47),
  (1, 0.23),
  (0.998, -0.24),
  (0.991, -0.62),
  (0.974, -0.832),
  (0.946, -0.911),
  (0.887, -0.947),
  (0.80, -0.96),
  (0.696, -0.979),
  (0.57, -1),
  (0.45, -1),
  (0.32, -1),
  (0.187, -0.98),
  (0.09, -0.96),
  (0.043, -0.93),
  (0.017, -0.811),
  (0.006, -0.622),
  (0.001, -0.30),
]


def section(k, side):
  r, theta = thickness(k), radians(rotate(k))
  rise = ramp(566, 659, k)
  row = []
  for (u0, w0), (u1, w1) in zip(FOIL, SHOE, strict=True):
    u, w = mix(u0, u1, rise), mix(w0, w1, rise)
    p = mix(leading(k), trailing(k), u)
    f = w * r
    # A thicker back corner and a softly bowed upright give a second
    # break in the reflection as it travels over the side of the pedestal.
    x = lateral(k) + f * sin(theta) + rise * (0.62 - u) * 12
    h = level(k) + f * cos(theta)
    h = mix(h, window_h(p) + 5.4 - 2.2 * w + 0.83 * (710 - k), ramp(606, 707, k))
    x -= 2.4 * ramp(706, 711, k)
    row.append((side * x, h, p))
  return row


def upright(side):
  # Small inset braces seen through the outboard ends of the opening.
  rows = []
  for h, rx, rz in [
    (952, 13, 34),
    (960, 13, 33),
    (967, 11, 29),
    (975, 9, 23),
    (1021, 9, 23),
    (1032, 11, 28),
    (1043, 14, 34),
  ]:
    rows.append(
      [
        ((558 + rx * cos(q)) * side, h, 4292 + (h - 951) * 0.058 + rz * sin(q))
        for q in span(0, tau, 26)[:-1]
      ]
    )
  patch(
    "Spoiler brace" + suffix(side), rows, (-side, 0, 0), GROUP, "Moulding", wrap=True, closed=True
  )
  row = section(709, side)
  rows = [
    [(x * scale, y + d, z) for x, y, z in row]
    for scale, d in [(1.002, -11), (1.002, -7), (1.002, -3), (0.999, 1), (0.997, 2)]
  ]
  patch(
    "Spoiler foot" + suffix(side), rows, (-side, 0, 0), GROUP, "Moulding", wrap=True, closed=True
  )


def assemble():
  ks = intervals(0, (430, 18), (545, 11), (607, 18), (671, 12), (703, 9), (710, 4))
  rows = [section(k, -1) for k in ks[:0:-1]] + [section(k, 1) for k in ks]
  patch("Rear airfoil", rows, (0, 0.4, 1), GROUP, wrap=True, closed=True)
  for side in SIDES:
    upright(side)
