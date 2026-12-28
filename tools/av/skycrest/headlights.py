"""Swept multi-chamber lights for the August '89 car. All coordinates in mm."""

from math import cos, sin, sqrt, tau

from front_openings import indicator, light, perimeter
from metal import patch
from optics import polish
from stations import FORE, mix, span, suffix
from trimmed import panel, softened, trace

REFLECTORS = "62 Forward reflectors"
TURNS = "63 Front repeaters"


def station(x, h):
  # Third order fit to the jamb and covering glass (max deviation <1 mm).
  u, v = x - 495, h - 654
  return (
    154.64
    + 0.34725 * v
    + 0.37456 * u
    + 0.000346 * v**2
    + 0.000677 * u * v
    + 0.000347 * u**2
    - 3.53e-7 * v**3
    + 3.82e-7 * u * v * v
    - 5.19e-7 * u * u * v
    - 4.67e-8 * u**3
  )


def circle(x, h, r):
  return [(x + r * cos(a), h + r * sin(a)) for a in span(0, tau, 80)[:-1]]


def high_beam():
  return trace(
    softened(
      [(324, 609), (477, 612), (485, 635), (483, 682), (476, 697), (366, 696), (353, 684)],
      [8, 8, 9, 7, 7, 9, 12],
    ),
    6,
  )


def trim(side):
  edge = []
  for u, t in perimeter(False):
    x, h, _ = light(0.024 + 0.945 * u, 0.054 + 0.883 * t)
    edge.append((x, h))
  samples = [(x, h) for x in range(327, 669, 11) for h in range(602, 706, 8)]
  panel(
    "Swept headlamp liner" + suffix(side),
    edge,
    [high_beam(), circle(545, 657, 41), circle(622, 657, 22)],
    samples,
    lambda x, h: (side * x, h, station(x, h) + 11),
    FORE,
    REFLECTORS,
    "Lamp surround",
    hem=(1.28, 7),
    cut=(1.1, 15),
  )


def round_part(side, x, h, center=None, group=REFLECTORS):
  def section(name, profile, surface):
    def coords(u, v, d):
      depth = station(x + u, h + v) if center is None else center
      return side * (x + u), h + v, depth + d

    return polish(name + suffix(side), profile, coords, group, surface, flip=side > 0)

  return section


def dipped(side):
  # Chrome bezel follows the slanted cover. Inside it the optical axis
  # straightens into the projector. The bulb and cut-off live behind
  # a plano-convex lens. Fproj is the visible pole of the lens.
  trim = round_part(side, 545, 657)
  trim(
    "Projection rim",
    [
      (36.6, 32),
      (36.9, 12),
      (37.6, 9),
      (38.4, 7.7),
      (40.1, 7.3),
      (41.9, 7.7),
      (43.3, 9.2),
      (44, 13),
    ],
    "Aluminised",
  )
  trim(
    "Projection separator",
    [(33.8, 30), (34, 13), (34.8, 9.5), (36, 9.6), (37, 11.5), (37, 28)],
    "Baffle",
  )
  fixed = round_part(side, 542, 657, 193)
  profile = [(r, 43 - sqrt(43**2 - r**2)) for r in span(0, 34.2, 20)]
  profile.extend([(34.8, 18.1), (35, 19.7), (34.9, 21.6), (34, 22.9)])
  profile.extend((r, 21.4 + 1.5 * (r / 34) ** 2) for r in span(33.3, 0, 11))
  fixed("Plano convex", profile, "Projector lens")
  fixed(
    "Projector barrel",
    [
      (0.5, 49),
      (27, 48),
      (32.6, 43),
      (33.8, 38),
      (34.7, 29),
      (35, 21),
      (36, 20),
      (37, 22),
      (38, 28),
      (38, 49),
    ],
    "Lamp holder",
  )
  fixed(
    "Ellipsoid",
    [(0, 48), (11, 47.7), (19, 46.7), (26, 43.8), (30, 39), (31.5, 31), (32, 25), (33, 23)],
    "Aluminised",
  )
  fixed("Dipped emitter", [(0, 37), (6, 38.1), (11, 40), (14, 42), (14.2, 45), (0, 45)], "Head")
  # Separate cut-off in front of the bowl, visible through an unlit projector.
  rows = [
    [(side * (542 + x), 657 + y, 220 + (x / 18) ** 2) for x in span(-29, 29, 18)]
    for y in (-31, -26, -21, -19, -18, -17.7)
  ]
  patch("Shield" + suffix(side), rows, FORE, REFLECTORS, "Lamp surround", roll=0.4, depth=1.4)


def baffles(side):
  # A ribbed silver strip catches oblique light in the smaller chamber. A
  # separate pierced panel leaves a clear aperture for the position light.
  def rib(x, h, start, pitch):
    d = 9.7 + 0.84 * cos((x - start) * tau / pitch) - 1.5 * ((h - 659) / 52) ** 2
    return side * x, h, station(x, h) + d

  rows = [[rib(x, h, 487, 16 / 5) for h in span(611, 702, 22)] for x in span(487, 503, 20)]
  patch("Ribbed spine" + suffix(side), rows, FORE, REFLECTORS, "Aluminised")
  edge = [(587, 611), (658, 611), (658, 702), (587, 702)]
  samples = [(x, h) for x in span(587, 658, 84)[1:-1] for h in span(611, 702, 22)[1:-1]]
  panel(
    "Fluted surround" + suffix(side),
    trace(edge, 2),
    [circle(622, 657, 26)],
    samples,
    lambda x, h: rib(x, h, 587, 71 / 21),
    FORE,
    REFLECTORS,
    "Aluminised",
    hem=(0.32, 3.6),
    cut=(0.41, 5),
  )


def main_beam(side):
  # A rounded rectangular reflector, turned through the sweep of the fascia.
  baffles(side)
  path = high_beam()
  rings = []
  for i, f in enumerate(span(0.12, 1, 36)):
    ring = []
    for x, h in path:
      u, v = mix(409, x, f), mix(654, h, f)
      d = 15 + 54 * (1 - f * f) - 0.21 * (u - 409) * (1 - f) - 0.26 * (v - 654) * (1 - f)
      d += 0.42 * cos(i * tau / 6) * f + 0.46 * cos((v - 654) * tau / 12)
      ring.append((side * u, v, station(u, v) + d))
    rings.append(ring)
  patch("Main reflector" + suffix(side), rings, FORE, REFLECTORS, "Beam silver", wrap=True)
  rings = []
  for f, d in [(0.968, 19), (0.975, 13), (0.994, 9.2), (1, 9), (1.022, 10.1), (1.047, 16)]:
    ring = []
    for x, h in path:
      u, v = mix(409, x, f), mix(654, h, f)
      ring.append((side * u, v, station(u, v) + d))
    rings.append(ring)
  patch("Main bezel" + suffix(side), rings, FORE, REFLECTORS, "Lamp surround", wrap=True)
  fix = round_part(side, 409, 654, 141)
  fix("High beam holder", [(0, 42), (9, 41), (12, 40), (14, 42), (16, 51)], "Lamp holder")
  fix("Main capsule", [(0, 14), (2.7, 15), (3.6, 19), (4.2, 36), (5, 41), (0, 44)], "Pressed glass")
  fix(
    "Halogen shield",
    [(0.1, 12.4), (6.1, 12.8), (9, 14.6), (10.4, 18), (10, 20), (8, 21)],
    "Lamp holder",
  )
  fix("Main filament", [(0, 20), (1, 20), (1.2, 29), (0, 31)], "Zinc")


def sidelamp(side):
  line = round_part(side, 622, 657)
  line("Position rim", [(19, 17), (20, 11), (22, 9.6), (23, 9.5), (25, 11), (26, 16)], "Aluminised")
  line(
    "Parking reflector",
    [(0, 52), (6.2, 52), (8, 46), (16, 33), (20.4, 18), (21, 15)],
    "Lamp surround",
  )
  light = round_part(side, 622, 657, 213)
  light(
    "Parking bulb",
    [(0, 12), (3.7, 14), (6.5, 17), (7.4, 23), (6.6, 29), (4.9, 33), (5.4, 40), (0, 40)],
    "Pressed glass",
  )
  light("Parking filament", [(0, 18), (1.1, 19), (1.6, 24), (1.2, 31), (0, 34)], "Head")


def corner(side):
  rows = []
  for i, u in enumerate(span(0.032, 0.909, 70)):
    row = []
    for j, t in enumerate(span(0.069, 0.894, 20)):
      x, h, z = indicator(u, t)
      d = 9 + (31 + 1.3 * (i % 2) + 0.65 * (j % 2)) * sin(t * tau / 2) * sin(u * tau / 2)
      row.append((side * (x - (0.26 + 0.73 * u) * d), h, z + (0.87 - 0.57 * u) * d))
    rows.append(row)
  patch(
    "Turn reflector" + suffix(side),
    rows,
    (side, 0, -1),
    TURNS,
    "Lamp surround",
    roll=0.8,
    depth=3.3,
  )
  # The long lower return under the amber bulb is a separate shelf.
  lower = []
  for u in span(0.033, 0.86, 48):
    row = []
    for t, d in [
      (0.04, 9),
      (0.113, 17),
      (0.179, 17),
      (0.224, 11),
      (0.237, 8),
      (0.263, 7),
      (0.289, 8),
      (0.316, 12),
      (0.316, 28),
    ]:
      x, h, z = indicator(u, t)
      row.append((side * (x - (0.26 + 0.73 * u) * d), h, z + (0.87 - 0.57 * u) * d))
    lower.append(row)
  patch("Lower reflex" + suffix(side), lower, (side, 0, -1), TURNS, "Aluminised")
  fix = round_part(side, 710, 648, 265, TURNS)
  fix("Turn aperture", [(6, 34), (10, 31), (13, 31), (15, 36), (17, 48)], "Lamp holder")
  fix(
    "Direction bulb",
    [(0, 14), (5.4, 15), (9.8, 20), (10.4, 24), (9.3, 28), (6.9, 32), (7, 35), (0, 35)],
    "Indicator",
  )


def assemble(side):
  trim(side)
  dipped(side)
  main_beam(side)
  sidelamp(side)
  corner(side)
