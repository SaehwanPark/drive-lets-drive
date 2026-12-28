"""Fold joint, tapered door mirror shells and convex silvered glass."""

from math import cos, radians, sin

from flank import window_h
from formed import Frame, oval, pad, rectangle, welting
from glazing import lateral
from metal import finish, patch
from stations import SIDES, UP, span, suffix
from trimmed import softened, trace

BASE = "76 Mirror bases"
POD = "77 Door mirrors"
HEADER = "78 Header mirror"


def sail(side):
  outline = trace(
    softened([(1611, -5), (1817, -4), (1825, 120), (1816, 131), (1780, 109)], [13, 11, 5, 6, 12]), 7
  )
  rows = []
  for k, d in [
    (1, -19),
    (1, 2),
    (0.96, 7),
    (0.916, 8),
    (0.898, 10),
    (0.83, 17),
    (0.63, 21),
    (0.29, 31),
    (0.05, 33),
  ]:
    row = []
    for s, y in outline:
      s = 1752 + (s - 1752) * k
      h = window_h(s) + 38 + (y - 38) * k
      x = lateral(True, h, s) + d
      row.append((side * x, h, s))
    rows.append(row)
  patch(
    "Sail seal" + suffix(side), rows[:4], (side, 0, 0), BASE, "Weather seal", wrap=True, closed=True
  )
  patch(
    "Mirror socket" + suffix(side), rows[3:], (side, 0, 0), BASE, "Graphite", wrap=True, closed=True
  )
  # The stalk sweeps out before the horizontal fold line, over the door waist.
  shoulder = []
  for x, h, s, b, a in [
    (738, 925, 1722, 18, 56),
    (754, 927, 1728, 22, 59),
    (768, 928, 1731, 26, 61),
    (777, 924, 1740, 28, 63),
    (785, 922, 1750, 25, 60),
    (795, 920, 1762, 19, 55),
    (805, 917, 1767, 13, 46),
    (817, 915, 1776, 10, 33),
    (832, 914, 1786, 8, 24),
  ]:
    shoulder.append(
      [(side * (x - 9 * v), h + v * b, s + u * a + v * a * 0.67) for u, v in oval(48, 2.75)]
    )
  patch("Mirror root" + suffix(side), shoulder, (0, 0, -1), BASE, "Paint", wrap=True, closed=True)
  pin = Frame((side * 829, 911, 1792), (side * 0.93, 0, 0.37), (-side * 0.37, 0, 0.93), UP)
  for name, mat, prof in [
    ("Hinge foot", "Graphite", [(0.76, -11), (0.9, -10), (1, -7), (1, 1), (0.97, 3), (0.92, 4)]),
    ("Folding ring", "Weather seal", [(0.9, 3), (0.91, 4), (0.91, 8), (0.85, 9)]),
    ("Cap", "Graphite", [(0.95, 8), (0.99, 10), (0.92, 12), (0.78, 23)]),
  ]:
    patch(
      name + suffix(side),
      [[pin(u * 54 * k, v * 40 * k, d) for u, v in oval(36, 3.1)] for k, d in prof],
      -pin.axes[0],
      BASE,
      mat,
      wrap=True,
      closed=True,
    )


def pod(side):
  # MM08 and Y35 show an angled aperture, almost vertical at the inside edge,
  # flat at the top, tucked up at the outer heel. Glass adjustment differs
  # slightly on the passenger side. Width and height refer to the opening.
  a = radians(23 if side == 1 else 27)
  case = Frame((side * 860, 966, 1889), (side * cos(a), 0, sin(a)), UP, (-side * sin(a), 0, cos(a)))

  def ring(width, height, d, shift=0, lift=0, *, optical=False):
    row = []
    for u, v in oval(80, 3.32):
      x = width * (u + 0.061 * v * (0.64 - 0.36 * u))
      y = height * (v * (1 - 0.071 * u) + 0.089 * u)
      z = d
      if optical:
        # Bisect the direction to the fixed right-hand eye and a road
        # ray about 7.4 degrees outboard, 4.1 down. Preserve the 1.235 m
        # convex radius, including on the backing plate.
        dx, dy = (0.01635, -0.05239) if side < 0 else (-0.11477, -0.10537)
        z += dx * x + dy * y - (x * x + y * y) / 2470
      row.append(case(x + shift, y + lift, z))
    return row

  shell = [
    (2, 1.7, -110, -56.2, -14),
    (24, 17, -108, -53, -12),
    (38, 26, -103, -50, -8),
    (54, 35, -94, -44, -4),
    (67, 44, -82, -32, -1),
    (78, 51, -66, -20, 0),
    (87, 56, -48, -9, 0),
    (92, 59, -29, -3, 1),
    (94.2, 60.8, -12, -1, 1),
    (94.6, 61, -5, 0, 0.6),
    (94.4, 60.9, -3, 0, 0.4),
    (93.3, 60, -1.3),
    (91.4, 58, -0.94),
    (89.6, 56.1, -1.26),
    (88.2, 54.9, -2.9),
    (87.8, 54.7, -6),
    (87.8, 54.7, -14),
  ]
  patch(
    "Mirror cover" + suffix(side),
    [ring(*p) for p in shell],
    -case.axes[0],
    POD,
    "Paint",
    wrap=True,
    closed="start",
  )
  seal = [
    (90, 57, -2.5),
    (89.8, 56.1, -1.03),
    (89, 55.6, 0),
    (87.5, 54.6, 0.1),
    (86, 53.4, -1),
    (84.9, 52.5, -3),
    (84.6, 52.1, -19),
    (82, 50.1, -34),
    (73, 43, -49),
    (1, 1, -55),
  ]
  patch(
    "Mirror bezel" + suffix(side),
    [ring(*p) for p in seal],
    case.axes[0],
    POD,
    "Weather seal",
    wrap=True,
    closed="end",
  )
  glass = [ring(82.1 * k, 50.1 * k, -16.4, optical=True) for k in span(1, 0.01, 12)]
  patch(
    "Mirror face" + suffix(side), glass, case.axes[2], POD, "Silvering", wrap=True, closed="end"
  )
  edge = [
    ring(82.0, 50.0, -16.5, optical=True),
    ring(82.8, 50.5, -19, optical=True),
    ring(82.8, 50.5, -25, optical=True),
    ring(0.1, 0.1, -27, optical=True),
  ]
  patch("Mirror edge" + suffix(side), edge, -case.axes[0], POD, "Graphite", wrap=True, closed="end")


def assemble():
  finish("Silvering", (0.714, 0.784, 0.798), 1, 0.041)
  for side in SIDES:
    sail(side)
    pod(side)
  rear_view()


def rear_view():
  # Y34 and Y48. At the locked eye the normal bisects the path from the
  # driver to the mirror and the line to the middle of the backlight.
  # The top quarter of the screen clears the next left-hand turn below
  # the dipped tab. Sight from (343, 1178, 2471.5) towards (0, 1084, 3560).
  a = radians(18.87)
  casing = Frame((0, 1217, 2028), (cos(a), 0, -sin(a)), UP, (sin(a), 0, cos(a))).tilted(0.0824)

  def bevel(w, h, r, d):
    return [casing(x, y, d) for x, y in rectangle(w, h, r, 10)]

  rows = [
    bevel(*p)
    for p in [
      (87, 19, 8, -28),
      (146, 37, 13, -27),
      (192, 52, 14, -23),
      (213, 57, 14, -16),
      (222, 60, 13, -8),
      (222.4, 60.5, 13, -3),
      (222.3, 60.5, 13, -1),
      (221.6, 60, 12, 1),
      (220, 58, 11, 1.9),
      (217, 55, 10, 2),
      (214, 53, 10, 1.6),
      (212.4, 52, 10, 0.8),
      (211, 51, 10, -0.2),
      (210, 50, 10, -6),
    ]
  ]
  patch("Rear view housing", rows, -casing.axes[0], HEADER, "Graphite", wrap=True, closed="start")
  pad("Rear view silver", casing, 212, 51, 10, 4, 1, HEADER, "Silvering", segments=10)
  pad("Prism tab", casing.at(0, -31, -10).tilted(-0.4), 29, 8, 3, 15, 1.7, HEADER, "Baffle")
  pad(
    "Mirror mounting plate",
    Frame((0, 1277, 2139), w=(0, -1, 0), v=(0, 0, 1)),
    69,
    92,
    19,
    21,
    8,
    HEADER,
    "Graphite",
  )
  points = [
    (0, 1284, 2142),
    (0, 1277, 2142),
    (0, 1265, 2129),
    (0, 1261, 2110),
    (0, 1259, 2072),
    (0, 1254, 2034),
    (0, 1249, 2004),
    (0, 1239, 1990),
    (0, 1226, 1994),
    (0, 1219, 2005),
  ]
  welting("Header link", points, 10.6, (1, 0, 0), HEADER, "Graphite", sides=16)
  for point in ((0, 1276, 2142), (0, 1224, 1995)):
    joint = Frame(point, (1, 0, 0), (0, 0, -1), UP)
    joint.turn(
      "Ball joint",
      [(3, -14), (10, -10), (14.4, -5), (15, 0), (14.4, 5), (10, 10), (2, 14)],
      HEADER,
      "Baffle",
    )
