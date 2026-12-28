"""Full-width instrument pad, air distribution and lower passenger fascia."""

from math import pi, sqrt

import numpy as np
from formed import Frame, pad, rectangle
from metal import patch
from stations import AFT, SIDES, ramp, span, suffix

DASH = "91 Facia pad"
AIR = "92 Registers"


def rim(name, base, w, h, r, profile, group, surface, segments=6):
  """Rolled or stepped opening. Each section is (inset, depth) from the lip."""
  rings = [
    [base(x, y, d) for x, y in rectangle(w - 2 * i, h - 2 * i, r - i, segments)] for i, d in profile
  ]
  patch(name, rings, base.axes[2], group, surface, wrap=True)


def end_frame(k):
  return Frame((k * 616, 915, 1766)).tilted(-1.025).rotated(k * 0.63)


REGISTERS = [
  (Frame((-35, 858, 1820)).tilted(-0.48), True),
  (Frame((-559, 849, 1827)).tilted(-0.47), False),
]


def full_width():
  # The end caps wrap into the A-post. Lower the panel behind the right
  # instrument arc so the inside of the cowl remains clear.
  outline = [
    (840, 1444),
    (919, 1444),
    (926, 1470),
    (935, 1521),
    (940, 1609),
    (939, 1662),
    (933, 1710),
    (929, 1729),
    (924, 1747),
    (918, 1763),
    (910, 1777),
    (898, 1791),
    (887, 1797.5),
    (879, 1802),
    (872, 1805.8),
    (857, 1813.9),
    (844, 1820.84),
    (838, 1824),
    (831, 1827.8),
    (825, 1831),
    (818, 1838),
    (815, 1848),
    (813, 1869),
    (806, 1886),
    (789, 1898),
    (765, 1902),
    (749, 1901),
    (734, 1899),
    (701, 1893),
    (666, 1881),
    (641, 1863),
    (614, 1829),
    (575, 1794),
    (545, 1650),
    (557, 1499),
    (572, 1450),
    (619, 1445),
  ]
  rows = []
  for x in span(-702, 702, 214):
    t = abs(x) / 702
    recess = ramp(85, 163, x) * (1 - ramp(524, 591, x))
    path = []
    for h, s in outline:
      lift = ramp(805, 927, h)
      bow = (1 - ramp(1500, 1818, s)) * 104 * t * t
      face = ramp(1714, 1848, s)
      inset = recess * ramp(1748, 1842, s)
      squash = ramp(650, 712, abs(x))
      path.append(
        (
          x * (1 - 0.032 * (1 - face) * lift - 0.03 * (1 - lift) * (1 - face)),
          h - 17 * t * t * lift - 21 * inset - 14 * squash * lift,
          s + bow + face * (12 * t * t - 72 * inset - 13 * squash),
        )
      )
    if abs(x) > 524:
      f = end_frame(1 if x > 0 else -1)
      for j, p in enumerate(path):
        u, v, d = f.axes @ (np.asarray(p) - f())
        if d > -38:
          path[j] = f(u, v, d - ramp(59, 27, np.hypot(u, v)) * max(0, d + 19))
    for f, pair in REGISTERS:
      half = 94 if pair else 54
      if abs(x - f()[0]) < half + 28:
        for j, p in enumerate(path):
          u, v, d = f.axes @ (np.asarray(p) - f())
          r = max(abs(u) - half, abs(v) - 32)
          if -28 < d < 24:
            path[j] = f(u, v, d - ramp(12, -3, r) * max(0, d + 16))
    rows.append(path)
  patch("Moulded instrument pad", rows, AFT, DASH, "Padded dash", wrap=True, closed=True)
  # Door line, soft radiused lid, thumb lift with a recess above it.
  pad("Lower pad", Frame((-378, 642, 1879)).tilted(0.14), 555, 213, 43, 215, 19, DASH, "Black ABS")
  glove = Frame((-371, 660, 1896)).tilted(0.127)
  pad("Glove box shut", glove, 449, 162, 24, 106, 5, DASH, "Mask")
  pad("Glove box", glove.at(0, 0, 3), 443, 156, 21, 112, 6.8, DASH, "Padded dash")
  pad("Latch surround", glove.at(0, 44, 6), 74, 31, 9, 18, 3.6, DASH, "Graphite")
  pad("Hand recess", glove.at(0, 44, 7), 66, 24, 6, 8, 2, DASH, "Mask")
  pad("Glove box lift", glove.at(0, 37, 13).tilted(-0.22), 61, 10, 3, 12, 1.3, DASH, "Black ABS")
  pad("Lift edge", glove.at(0, 41, 14), 57, 1.9, 0.7, 3, 0.31, DASH, "Trim edge")


def register(name, f, w, h, count, adjust):
  pad(name + " socket", f.at(0, 0, -15), w - 3, h - 3, 6, 29, 2, AIR, "Mask")
  for i in range(1, count):
    pos = (i / count - 0.5) * (h - 5)
    pad(
      name + " blade",
      f.at(0, pos, -1.4).tilted(-0.093),
      w - 6.5,
      2.51,
      1.21,
      18,
      0.48,
      AIR,
      "Black ABS",
      segments=3,
    )
  for x in span(-w / 2 + 10, w / 2 - 10, 6):
    pad(name + " divider", f.at(x, 0, -7), 1.94, h - 6, 0.81, 12, 0.31, AIR, "Graphite", segments=3)
  if adjust:
    pad("Vent pull", f.at(0, 0, 2.4), 18, 3.8, 1.61, 9, 0.65, AIR, "Trim edge")
  rim(
    name + " fillet",
    f,
    w,
    h,
    6,
    [(0, -31), (0, -2), (0.3, -0.71), (1, 0), (2, 0), (2.9, -1), (3.3, -3), (3.3, -17)],
    AIR,
    "Black ABS",
  )


def air_band(f, pair):
  w = 190 if pair else 111
  rim(
    "Flange shadow",
    f,
    w + 7,
    70,
    9,
    [(0, -38), (0, -4), (1, -3), (2, -2), (4, -2), (4, -13)],
    AIR,
    "Baffle",
  )
  rim(
    "Vent support",
    f,
    w + 3,
    66,
    7,
    [(0, -3), (0, -1.3), (1, -0.5), (2.1, -0.45), (3.7, -0.6), (4, -7)],
    AIR,
    "Black ABS",
  )
  for side in SIDES if pair else [1]:
    register("Louvre", f.at(47.6 * side if pair else 6), 85 if pair else 94, 60, 6, True)
  slide = f.at(0 if pair else -46, 0, 0.5)
  pad("Air control", slide, 10, 38, 4, 6, 1.3, AIR, "Baffle")
  pad("Air roller", slide.at(0, 0, 2.2), 6, 30, 2.9, 6, 1.26, AIR, "Trim edge")
  for v in span(-12, 12, 9):
    pad("Knurl", slide.at(0, v, 2.54), 5, 0.85, 0.3, 1, 0.14, AIR, "Graphite", segments=2)


def end_vent(frame):
  frame.turn(
    "Demister housing",
    [(30, -36), (32, -11), (32, 0), (30, 1), (28, 1), (25, -3), (25, -21)],
    AIR,
    "Black ABS",
    50,
  )
  frame.turn("Air duct", [(26, -24), (26, -14), (0.2, -14)], AIR, "Mask", 44)
  for y in span(-19, 19, 6):
    pad(
      "Demister vane",
      frame.at(0, y, -3.7),
      2 * sqrt(25.5**2 - y * y),
      2.43,
      1,
      13,
      0.46,
      AIR,
      "Graphite",
    )


def heating():
  for f, pair in REGISTERS:
    air_band(f, pair)
  for k in SIDES:
    f = end_frame(k)
    end_vent(f)
    # Slender outlets follow the curved lower edge of the screen.
    for i in range(3):
      x = k * (85 + 161 * i)
      v = (
        Frame((x, 940 - 19 * (x / 702) ** 2, 1548 + 94 * (x / 702) ** 2))
        .tilted(-pi / 2 + 0.061)
        .rotated(-0.00037 * x)
      )
      pad("Defrost" + suffix(k), v, 157, 20, 7, 19, 2.7, AIR, "Black ABS")
      pad("Outlet" + suffix(k), v.at(0, 0, 0.86), 151, 15, 5, 10, 1, AIR, "Mask")
      for dx in span(-69, 69, 12):
        pad(
          "Deflector",
          v.at(dx, 0, 1.31).rotated(k * 0.34),
          2.2,
          15,
          0.74,
          4,
          0.29,
          AIR,
          "Graphite",
          segments=3,
        )
  foot = Frame((617, 734, 1920)).tilted(-0.11)
  pad("Foot duct", foot.at(-4, 1, -11), 132, 152, 29, 148, 10, DASH, "Padded dash")
  end_vent(foot)
  foot.turn("Register centre", [(7, -18), (9, -1), (7, 1), (2, 1)], AIR, "Baffle")
  for i in range(4):
    pad(
      "Spoke",
      foot.rotated(pi * i / 2 + pi / 4).at(16, 0, -0.6),
      25,
      2,
      0.7,
      8,
      0.21,
      AIR,
      "Graphite",
    )


def assemble():
  full_width()
  heating()
