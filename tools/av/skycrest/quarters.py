"""Panel junctions defined on the shared shoulder surface. No projected lines."""

from math import asin, cos, pi, sin

import numpy as np
from flank import REVEAL, belt, body
from stations import SIDES, Line, span, suffix
from trimmed import panel, softened, trace

DOOR_A = Line(
  (309, 1583, -0.21), (414, 1555, -0.19), (482, 1546, -0.059), (650, 1543, 0.03), (779, 1553, 0.12)
)
DOOR_B = Line(
  (309, 2721, 1.6),
  (344, 2765, 1.03),
  (415, 2820, 0.56),
  (480, 2840, 0.095),
  (630, 2855, 0.041),
  (729, 2854, -0.028),
  (816, 2850, -0.06),
)
TOP = [*range(150, 4, -9), 3, 0, -4, -9, -15, -25, -39, -56, -77]
FRONT_START = asin(280 / 378)


def flat(s, h):
  return s, h - belt(s)


def aperture(cx, h, w, d, r):
  box = [
    (cx - w / 2, h - d / 2),
    (cx + w / 2, h - d / 2),
    (cx + w / 2, h + d / 2),
    (cx - w / 2, h + d / 2),
  ]
  return trace(softened(box, r), 13)


def arch(fore, d=0):
  if fore:
    return [(952 - (378 + d) * cos(a), 330 + (378 + d) * sin(a)) for a in span(FRONT_START, pi, 67)]
  return [(3564 - (372 + d) * cos(a), 330 + (365 + d) * sin(a)) for a in span(0, pi, 96)]


def jamb(front, gap):
  match = DOOR_A if front else DOOR_B
  lo = 779 if front else 816
  return [flat(match(h) + gap, h) for h in span(318, lo - 5, 38)] + [
    (match(lo) + gap, t) for t in TOP[::-1] if t >= 0
  ]


def press(name, side, outer, lower, upper, collection, holes=(), ring=None):
  # The shoulder is sampled explicitly across the crease. The wheel opening
  # has concentric support courses following the curled return into the bay.
  top = [*TOP[1:], *range(-98, -560, -18)]
  points = [(s, v) for s in np.arange(lower + 7, upper, 18) for v in top]
  if lower == 425:
    points.extend((s, v) for s in range(1390, 1550, 7) for v in range(61, 150, 7))
  if upper == 4386:
    # Additional courses straddle the narrow pressed line and give the
    # rolling light enough stations as the deck meets the pillar foot.
    points.extend((s, v) for s in range(2866, 4379, 12) for v in (-6, -2, 1, 5, 8, 141, 146))
    points.extend(
      (4386 + 160 * k * t, 150 * k) for k in span(0, 1, 25)[1:-1] for t in span(0, 1, 26)[:-1]
    )
  if ring is not None:
    for gap in (5, 12, 18, 27, 43, 65, 96):
      points.extend(flat(s, h) for s, h in arch(ring, gap) if h < belt(s) - 26)
  panel(
    name + suffix(side),
    outer,
    holes,
    points,
    lambda u, v: body(side, u, v),
    (side, 0, 0),
    collection,
    hem=(1.3, 14),
    cut=(0.8, 8),
  )


def front(side):
  arc = arch(True)
  a = [flat(s, 619 - (s - 425) * 9 / (arc[0][0] - 425)) for s in span(425, arc[0][0], 24)[:-1]]
  b = [flat(s, h) for s, h in arc] + [flat(1332, 318)]
  door = jamb(True, -3.05)
  c = [flat(s, 318) for s in span(1332, door[0][0], 15)[1:-1]]
  edge = [(s, REVEAL) for s in span(door[-1][0], 425, 92)[1:]]
  press(
    "Front wing",
    side,
    a + b + c + door + edge + [(425, v) for v in TOP[1:] if v >= 0],
    425,
    1553,
    "11 Front wings",
    ring=True,
  )


def door(side):
  a, b = jamb(True, 3.05), jamb(False, -3.05)
  outline = a + [(s, REVEAL) for s in span(a[-1][0], b[-1][0], 68)[1:-1]] + b[::-1]
  outline += [flat(s, 318) for s in span(b[0][0], a[0][0], 70)[1:-1]]
  handle = aperture(2685, -9, 179, 68, 30)
  press("Door", side, outline, 1544, 2860, "12 Doors", [handle])


def quarter(side):
  a = jamb(False, 3.05)
  outline = a + [(s, REVEAL) for s in span(a[-1][0], 4386, 85)[1:]]
  outline += [(s, REVEAL) for s in span(4386, 4546, 29)[1:-1]]
  outline += [(4386 + 160 * k, 150 * k) for k in span(1, 0, 28)]
  outline += [(4386, v) for v in TOP if v < 0]
  outline += [flat(4386, h) for h in span(750, 668, 7)]
  outline += [flat(s, 668) for s in span(4386, 4352, 5)[1:]]
  outline += [flat(4352 - (668 - h) * 0.095, h) for h in span(668, 341, 30)[1:]]
  outline += [flat(s, 326 + (s - 3936) * 0.0388) for s in span(4308, 3947, 29)]
  outline += [flat(s, h) for s, h in arch(False)[::-1]]
  outline += [flat(s, 318) for s in span(3189, a[0][0], 22)[:-1]]
  holes = []
  if side == 1:
    fuel = aperture(3959, 733, 183, 146, 32)
    holes.append([flat(s, h) for s, h in fuel])
  press("Quarter", side, outline, 2850, 4386, "13 Quarters", holes, ring=False)


def assemble():
  for side in SIDES:
    front(side)
    door(side)
    quarter(side)
