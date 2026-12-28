"""Seat rails, opening in the outer pivot cover, knurled adjuster and buckle."""

from math import cos, sin, tau

import numpy as np
from formed import Frame, pad
from metal import patch
from stations import FORE, SIDES, UP, span, suffix
from trimmed import panel, softened, trace

TRIM = "82 Recliners"


def mount(side):
  for shift in (-161, 161):
    track = Frame((343 * side + shift, 258, 2249), v=FORE, w=UP)
    for d, w, h, depth, mat in [
      (0, 41, 525, 29, "Grained steel"),
      (7, 27, 492, 7, "Baffle"),
      (19, 36, 461, 14, "Grained steel"),
      (66, 28, 412, 47, "Black ABS"),
    ]:
      pad("Seat runner", track.at(0, 0, d), w, h, 7, depth, 2, TRIM, mat)
    for s in (-245, 245):
      track.at(0, s, 0).turn(
        "Seat screw", [(8, -1), (8, 2), (6, 3), (5.5, 5.4), (0.1, 5.4)], TRIM, "Zinc spray", 6
      )
  base = Frame((side * 343, 341, 2250), v=FORE, w=UP)
  pad("Seat carrier" + suffix(side), base, 427, 475, 53, 55, 16, TRIM, "Graphite", segments=10)
  grip = Frame((116 * side, 458, 2481)).tilted(0.41)
  grip = Frame(grip(), grip.axes[0], -grip.axes[2], grip.axes[1])
  pad("Tongue receiver" + suffix(side), grip, 32, 61, 8.7, 127, 4.3, TRIM, "Black ABS")
  pad("Belt slot" + suffix(side), grip.at(6 * side, 1, 1), 9, 47, 3, 9, 1, TRIM, "Shadow")
  pad(
    "Release button" + suffix(side),
    grip.at(-6 * side, -2, 3.5),
    12,
    48,
    4.8,
    17,
    2.3,
    TRIM,
    "Release",
  )


def cover(side):
  # The broad pivot cap and narrow rail cover form a single injection moulding.
  outline = trace(
    softened(
      [
        (2024, 322),
        (2064, 280),
        (2459, 269),
        (2507, 352),
        (2488, 433),
        (2446, 463),
        (2377, 448),
        (2340, 398),
        (2304, 386),
        (2264, 384),
        (2227, 376),
        (2170, 347),
        (2053, 339),
      ],
      [14, 24, 33, 42, 25, 24, 32, 18, 15, 15, 11, 16, 11],
      8,
    ),
    9,
  )
  lever = trace(
    softened(
      [(2342, 330), (2414, 328), (2424, 375), (2378, 397), (2330, 357)], [11, 14, 11, 9, 7], 8
    ),
    7,
  )
  recess = trace(
    softened(
      [(2196, 301), (2302, 291), (2315, 332), (2286, 368), (2234, 360)], [20, 15, 22, 19, 18], 7
    ),
    9,
  )

  def face(s, h):
    tip = 1.9e-4 * (s - 2277) ** 2 + 0.00082 * (h - 337) ** 2
    return np.array([side * (576 - tip), h, s])

  panel(
    "Hinge shell" + suffix(side),
    outline,
    [lever, recess],
    [(s, h) for s in span(2030, 2500, 30) for h in span(271, 460, 17)],
    face,
    (side, 0, 0),
    TRIM,
    "Trim edge",
    hem=(5.8, 62),
    cut=(3.3, 27),
  )
  frame = Frame((558 * side, 328, 2261), FORE, UP, (side, 0, 0))
  pad("Wheel bed", frame, 170, 76, 24, 9, 3, TRIM, "Baffle")
  wheel = frame.at(0, 0, 18)
  wheel.turn(
    "Thumb wheel" + suffix(side),
    [
      (28, -23),
      (30, -19),
      (30, -4),
      (29, 2),
      (26, 4),
      (21, 4.6),
      (20, 4.1),
      (19.4, 4.4),
      (18, 5.5),
      (10, 5.9),
      (0.1, 6),
    ],
    TRIM,
    "Black ABS",
    64,
  )
  knurl = []
  for r, d in [(29.4, -16), (30.2, -14), (30.36, -6), (29.68, -3), (28.27, 2.4)]:
    row = []
    for i, t in enumerate(span(0, tau, 168)[:-1]):
      rr = r + (0.71 if i % 2 == 0 else -0.21)
      row.append(wheel(rr * cos(t), rr * sin(t), d))
    knurl.append(row)
  patch("Knurled grip" + suffix(side), knurl, (0, 0, 1), TRIM, "Black ABS", wrap=True)
  pocket = frame.at(-116, 34, 8.3)
  pad("Lever cavity", pocket, 99, 86, 17, 12, 5, TRIM, "Shadow")
  pad("Folding catch", pocket.at(0, -18, 7.5).rotated(0.053), 70, 16, 5, 23, 2.3, TRIM, "Black ABS")
  frame.at(149, -13, 7.6).turn(
    "Sunken fastener", [(8, -3), (9, 2), (8, 6), (5, 7), (4, 4), (0.1, 4)], TRIM, "Baffle"
  )


def assemble():
  for side in SIDES:
    mount(side)
    cover(side)
