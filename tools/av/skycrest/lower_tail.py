"""Single stock outlet, recessed tank and returns at the rear bumper ends."""

from math import copysign, cos, sin, tau

from fittings import turn
from flank import outer
from metal import patch
from stations import SIDES, mix, ramp, span, suffix

GROUP = "45 Rear valance and exhaust"


def exhaust():
  # The brochure and MM08 show one small rolled outlet below the left tow point.
  center = (-519, 282, 4428)
  turn(
    "Tailpipe",
    center,
    (0, -0.053, 1),
    [
      (42, -227),
      (42, -124),
      (43, -36),
      (43, -4),
      (41.8, -1),
      (40, 0),
      (38, -0.4),
      (36, -3),
      (36, -12),
    ],
    GROUP,
    "Brushed",
    56,
  )
  turn(
    "Tailpipe bore",
    center,
    (0, -0.053, 1),
    [(36.85, -8), (36.85, -58), (35, -131), (34, -155), (0.4, -162)],
    GROUP,
    "Backing",
    56,
  )
  rings = []
  for z, k in [
    (3890, 0.78),
    (3898, 0.94),
    (3916, 1),
    (4125, 1),
    (4149, 0.96),
    (4152, 0.86),
    (4153, 0.48),
    (4154, 0.08),
  ]:
    rings.append(
      [(-473 + k * 147 * cos(a), 291 + 78 * k * sin(a), z) for a in span(0, tau, 45)[:-1]]
    )
  patch("Silencer", rings, (-1, 0, 0), GROUP, "Fold", wrap=True, closed=True)


def well():
  def oval(t):
    return copysign(abs(t) ** 0.47, t)

  rows = []
  for h, k in [
    (201, 0.78),
    (203, 0.86),
    (216, 0.93),
    (247, 0.98),
    (304, 1),
    (321, 1),
    (324, 0.985),
    (388, 0.95),
  ]:
    rows.append(
      [
        (134 + 448 * k * oval(cos(a)), h + 39, 3951 + 344 * k * oval(sin(a)))
        for a in span(0, tau, 88)[:-1]
      ]
    )
  patch("Pressed rear well", rows, (-1, 0, 0), GROUP, "Backing", wrap=True, closed=True)
  for x in (-245, 371):
    rows = []
    for s, h in [
      (3588, 357),
      (3591, 291),
      (3611, 232),
      (3668, 206),
      (3731, 198),
      (4166, 198),
      (4230, 211),
      (4270, 237),
      (4286, 313),
      (4293, 348),
    ]:
      rows.append([(x + d, h + 35, s) for d in (-17, -9, 11, 17)])
    patch("Tank strap " + str(x), rows, (0, -1, 0), GROUP, "Moulding", roll=1.6, depth=6)


def heel(side):
  rows = []
  for z in span(3937, 4324, 24):
    h = 326 + (z - 3936) * 0.0388
    x = outer(z, h)
    rows.append(
      [
        (side * (x - d), h + dy + 12 * ramp(4160, 4324, z) * ramp(5, 22, d), z)
        for d, dy in [(5, 27), (2, 8), (1, 1), (5, -4), (18, -9), (62, -12), (138, 7), (273, 22)]
      ]
    )
  patch("Valance heel" + suffix(side), rows, (0, -1, 0), GROUP, "Fold", roll=1.3, depth=7)
  rows = []
  for t in span(0, 1, 13):
    y = mix(347, 675, t)
    p = 4352 - (668 - y) * 0.095
    rows.append([(side * (outer(z, y) - 13), y, z) for z in span(p - 16, p + 21, 5)])
  patch("Bumper recess" + suffix(side), rows, (side, 0, 0), GROUP, "Backing")


def assemble():
  exhaust()
  well()
  for side in SIDES:
    heel(side)
