"""Top and drop of the boot lid, with the two scallops clearing the rear lights."""

from math import cos, sin

import numpy as np
from apertures import screen
from fittings import turn
from flank import window_h, window_x
from greenhouse import edge, mirrored
from metal import patch
from stations import AFT, SIDES, UP, Line, intervals, mix, ramp, span, suffix
from trimmed import panel

LID = "40 Boot lid"
FINISHER = "41 Tail garnish"
# Local parameter rises from the lock panel, around the lip (v=0)
# and forward over the deck towards the rear glass (v=540).
roll = Line(
  (0, 0, 0.0083),
  (42, 0.364, 0.0087),
  (88, 0.717, 0.0067),
  (120, 0.892, 0.0041),
  (160, 1, 0.00157),
  (201, 1.046, 0.00071),
  (246, 1.055, 0),
)
descent = Line(
  (0, 0, 0.00073),
  (35, 0.046, 0.0023),
  (72, 0.217, 0.0076),
  (104, 0.482, 0.0093),
  (134, 0.759, 0.0094),
  (160, 1, 0.00932),
  (245, 1.792, 0.00932),
)


def surface(u, v):
  q = u / 650
  z1 = 4379 - 17 * q * q
  s = mix(z1, 3924 - 121 * q * q, max(0, v) / 540)
  h = window_h(s) + (1 - q * q) * (18 + 3 * (1 - q * q))
  x = q * (window_x(s) - 3.5)
  if v < 0:
    a = -v
    z = s + roll(a) * (102 - 39 * q * q)
    y = h - descent(a) * (h - 847)
    if a > 160:
      y = mix(y, 847 - (a - 160) * 0.97, ramp(160, 171, a))
    x += q * (-3.3 * min(1, a / 160) ** 2)
    return np.array([x, y, z])
  return np.array([x, h, s])


def lid():
  # Compound lower edge cuts around the individual lamp pods.
  cut = [(u, -160) for u in span(650, 434, 17)[:-1]]
  cut += [(434 - 93 * sin(a), -249 + 89 * cos(a)) for a in span(0, 1.52, 24)]
  lower = cut + [(u, -244.5) for u in span(341, -341, 42)[1:-1]] + [(-u, v) for u, v in cut[::-1]]
  vs = intervals(-160, (-40, 22), (13, 15), (540, 38))[1:]
  side = [(650, v) for v in vs]
  outer = (
    lower + [(-u, v) for u, v in side] + [(u, 540) for u in span(-650, 650, 82)[1:-1]] + side[::-1]
  )
  rows = intervals(-244, (-157, 10), (-96, 11), (-40, 8), (12, 13), (538, 31))
  samples = [(u, v) for u in span(-650, 650, 92)[1:-1] for v in rows]
  panel("Boot lid", outer, [], samples, surface, (0, 1, 1), LID, hem=(1.75, 14))
  turn(
    "Boot lock escutcheon",
    (0, 844, 4481),
    (0.0, 0.084, 1),
    [(20, -7), (19, -2), (18, 1), (16, 3), (12, 3.2), (9, 2.4), (0.3, 1.6)],
    LID,
    "Moulding",
  )
  turn(
    "Boot lock",
    (0, 844, 4484),
    (0.0, 0.084, 1),
    [(11, -2), (11, 0.5), (10, 2), (0.2, 2.4)],
    LID,
    "Brushed",
  )
  patch(
    "Lock slot",
    [[(x, h, 4486.85 - (h - 844) * 0.084) for x in (-0.95, 0.95)] for h in (838, 850)],
    AFT,
    LID,
    "Backing",
  )


def apron():
  rows = []
  for q in span(-1, 1, 94):
    a = screen(False, q, 0)
    b = surface(q * 650, 540)
    rows.append(
      [
        mix(a, b, t) - [0, d, 0]
        for t, d in [
          (-0.25, 9),
          (0.12, 9),
          (0.4, 9.5),
          (0.68, 6.3),
          (0.85, 2),
          (0.90, 1),
          (1.0, 1),
          (1.02, 9),
          (1.1, 12),
        ]
      ]
    )
  patch("Rear glass sill", rows, UP, LID, roll=0.8, depth=6)
  for side in SIDES:
    rows = []
    for t in span(0, 1, 11):
      a = edge(mix(2.89, 3, t))
      b = mix(screen(False, 1, 0), surface(650, 540), t)
      rows.append([mirrored(side, mix(a, b, r) - [0, 1.8, 0]) for r in span(0, 1, 8)])
    patch("Rear sill corner" + suffix(side), rows, UP, LID, roll=0.42, depth=4)
    rows = []
    for z in span(3784, 4365, 46):
      x = window_x(z)
      h = window_h(z)
      rows.append([((x + k) * side, h - 11, z) for k in (-15, 0, 16)])
    patch("Boot gutter" + suffix(side), rows, UP, LID, "Backing")


def assemble():
  lid()
  apron()
