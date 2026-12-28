"""Twin circular lamp surrounds, lock rail and rear closing panel."""

from math import cos, pi, sin, sqrt, tau

from deck import FINISHER
from flank import outer
from metal import patch
from quarters import aperture
from stations import AFT, SIDES, mix, ramp, span, suffix
from trimmed import panel

PODS = "42 Rear lamp sockets"
PAIR = (434, 667)
CIRCLE = 75
HUB = 756
SIGNAL = 551


def lens_depth(x, h):
  return 4489.5 - 0.000124 * x * x - 0.000615 * (h - HUB) ** 2


def recess(x, h):
  # The outer corner wraps onto the side of the quarter.
  e = ramp(735, 832, x)
  top = ramp(781, 848, h)
  s = lens_depth(x, h) - 4.5 * top - 1.6 * ramp(724, 664, h)
  s -= max(0, (x - 701) / 116) ** 3 * 14
  a = ramp(751, 826, x)
  s = mix(s, 4386.5 + (0.0 if x > 827 else 0.66 * (827 - x)), a * a)
  x = mix(x, outer(4386, h) - 2.9 - 0.09 * (827 - x), e * e)
  return x, h, s


def housing(side):
  line = [(434 + 87 * cos(a), 756 + 84 * sin(a)) for a in span(0.5 * pi, 1.5 * pi, 48)]
  line.extend((x, 672) for x in span(434, 827, 55)[1:])
  line.extend((827, h) for h in span(672, 834, 25)[1:])
  line.extend((x, 840 - 6 * ramp(686, 827, x)) for x in span(827, 434, 52)[1:-1])
  holes = [
    [(x + (CIRCLE + 2) * cos(a), HUB + (CIRCLE + 2) * sin(a)) for a in span(0, tau, 72)[:-1]]
    for x in PAIR
  ]
  holes.append(aperture(SIGNAL, HUB, 53, 77, 4.6))
  samples = [(x, h) for x in range(351, 826, 7) for h in range(675, 840, 8)]

  def point(u, v):
    x, h, s = recess(u, v)
    return side * x, h, s

  panel(
    "Rear lamp apron" + suffix(side),
    line,
    holes,
    samples,
    point,
    AFT,
    PODS,
    "Fold",
    hem=(1.43, 12),
    cut=(1.24, 9),
  )
  # A recessed black seat and annular step are separate from each optic.
  for i, x in enumerate(PAIR):
    rings = []
    z = lens_depth(x, HUB)
    for r, d in [
      (83, -17),
      (76, -6),
      (75, -1),
      (74, 0.35),
      (72, 0.7),
      (71, -1),
      (70, -18),
      (68, -56),
    ]:
      row = []
      for a in span(0, tau, 72)[:-1]:
        u, v = x + r * cos(a), HUB + r * sin(a)
        row.append((side * u, v, mix(lens_depth(u, v), z, 0.04) + d))
      rings.append(row)
    patch("Socket " + str(i) + suffix(side), rings, AFT, PODS, "Moulding", wrap=True)
  patch(
    "Tail board" + suffix(side),
    [
      [(side * x, h, lens_depth(x, h) - 81) for x in span(313, 797, 21)] for h in span(618, 856, 12)
    ],
    AFT,
    PODS,
    "Backing",
    roll=3,
    depth=15,
  )


def waist():
  rows = []
  for h, d in [
    (667, -9),
    (669, -4),
    (672, -0.6),
    (676, 0),
    (687, 0.25),
    (717, 0.5),
    (744, 0.2),
    (750, -0.5),
    (754, -4),
    (755, -17),
  ]:
    length = 434 - sqrt(max(0, 92**2 - (h - HUB) ** 2))
    rows.append([(x, h, lens_depth(x, h) + d) for x in span(-length, length, 49)])
  patch("Tail light bridge", rows, AFT, FINISHER, "Fold", roll=1.18, depth=8)
  rows = [[(x, h, lens_depth(x, h) - 20) for x in span(-353, 353, 38)] for h in span(648, 821, 8)]
  patch("Latch channel", rows, AFT, FINISHER, "Backing")


def assemble():
  waist()
  for side in SIDES:
    housing(side)
