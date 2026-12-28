"""Valve stem, plain cap and five shouldered nuts on the 114.3 mm stud circle."""

from math import cos, pi, sin

from fittings import turn
from metal import patch
from stations import OUT
from wheel_frame import CENTRE, CLOCK, HUB, PCD, PITCH, centres, polar, wheel_point


def cap():
  turn(
    "Spigot", CENTRE, OUT, [(32, 22), (32, 42), (31.8, 53), (29, 58), (0, 57)], HUB, "Hub iron", 80
  )
  turn(
    "Centre boss",
    CENTRE,
    OUT,
    [
      (29, 47),
      (30.9, 48),
      (31, 59),
      (33, 63),
      (34.1, 64.3),
      (34.7, 65.8),
      (34.7, 67.6),
      (34.1, 68.4),
      (32.8, 68.7),
      (31.7, 68.3),
      (30.5, 65.7),
    ],
    HUB,
    "Pewter",
    96,
  )
  turn(
    "Cap seal",
    CENTRE,
    OUT,
    [(32.4, 66.1), (32.4, 68.2), (31.4, 69), (31, 69), (30, 68), (29, 67)],
    HUB,
    "Moulding",
    96,
  )
  turn(
    "Cap ferrule",
    CENTRE,
    OUT,
    [
      (30.7, 54),
      (30.8, 66),
      (30.5, 70.8),
      (30, 72.9),
      (29.4, 73.7),
      (28.4, 73.8),
      (27.8, 73.5),
      (27.3, 72),
      (26.2, 71.6),
      (23.4, 71.4),
    ],
    HUB,
    "Bright nickel",
    96,
  )
  turn(
    "Cap lacquer",
    CENTRE,
    OUT,
    [
      (27, 71),
      (27, 72.2),
      (26.4, 73),
      (25.7, 73.4),
      (23, 73.6),
      (17, 73.92),
      (11, 74.24),
      (4, 74.5),
      (0.02, 74.51),
    ],
    HUB,
    "Badge enamel",
    96,
  )
  turn(
    "Cap inlay",
    CENTRE,
    OUT,
    [(24.1, 73.3), (23.9, 73.72), (23.55, 73.76), (23.4, 73.5)],
    HUB,
    "Pewter",
    96,
  )


def nut(i, angle):
  offset = polar(PCD / 2, angle)
  origin = wheel_point(0, *offset)
  tag = f" {i + 1}"
  turn(
    "Sleeve" + tag,
    origin,
    OUT,
    [(14.94, 30), (15, 39), (14.99, 42), (14.62, 44), (13, 44.8), (12.9, 45), (6, 45.3)],
    HUB,
    "Hub iron",
    48,
  )
  turn(
    "Washer" + tag,
    origin,
    OUT,
    [(11, 43), (12.34, 44.9), (12.8, 46), (12.8, 47.9), (12.48, 48.5), (11, 48.9), (8, 49)],
    HUB,
    "Bright nickel",
    48,
  )

  # A short bevel catches a different highlight on each flat.
  phase = angle + 0.217 * i
  section = []
  for j in range(6):
    theta = phase + pi * j / 3
    for a, width in ((-0.071, 0.962), (-0.018, 0.988), (0.018, 0.988), (0.071, 0.962)):
      section.append(polar(width, theta + a))
  rows = []
  for d, r in [
    (48, 10.7),
    (48.7, 11.75),
    (49.4, 12.1),
    (59.7, 12.1),
    (60.5, 11.7),
    (61.6, 10.7),
    (62.3, 9.8),
    (62.55, 9.0),
    (62.55, 7.6),
  ]:
    rows.append([wheel_point(d, offset[0] + r * h, offset[1] + r * s) for h, s in section])
  patch("Hex" + tag, rows, (0, *section[len(section) // 2]), HUB, "Bright nickel", wrap=True)
  turn(
    "Acorn" + tag,
    origin,
    OUT,
    [(9.9, 60.6), (9.9, 62.3), (9.5, 63.6), (8.6, 64.5), (7.5, 65.1), (4.6, 65.6), (0.01, 65.74)],
    HUB,
    "Zinc",
    36,
  )


def valve():
  a = CLOCK + 2.5 * PITCH
  bottom = wheel_point(80.4, *polar(182, a))
  axis = (0.93, -0.38 * cos(a), -0.38 * sin(a))
  turn(
    "Stem grommet",
    bottom,
    axis,
    [
      (7, 3),
      (7.8, 8.5),
      (7.64, 10.7),
      (6.7, 12.3),
      (6, 12.9),
      (4.9, 14.1),
      (4.6, 19),
      (4.5, 23.2),
      (3.9, 24),
      (2.7, 24.6),
    ],
    HUB,
    "Seal rubber",
    36,
  )
  turn(
    "Stem collar",
    bottom,
    axis,
    [(4.3, 23), (4.35, 25.1), (4.3, 26), (3.85, 26.7)],
    HUB,
    "Bright nickel",
    32,
  )
  turn(
    "Valve cap",
    bottom,
    axis,
    [
      (4.8, 25.6),
      (5.1, 26),
      (5.1, 26.7),
      (4.9, 27),
      (4.7, 33.3),
      (4.3, 34.4),
      (3.5, 34.9),
      (0.02, 35.1),
    ],
    HUB,
    "Seal rubber",
    32,
  )


def assemble():
  cap()
  valve()
  for i, a in enumerate(centres()):
    nut(i, a)
