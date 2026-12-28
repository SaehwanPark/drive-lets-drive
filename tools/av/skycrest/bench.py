"""Sculpted two-place rear seat, raised tunnel and retracting shoulder belts."""

from math import exp, sin

import numpy as np
from formed import Frame, pad, welting
from metal import normalized, patch
from stations import AFT, FORE, SIDES, UP, Line, ramp, span, suffix
from textiles import running_stitch, woven

REAR = "83 Rear seat"
BELTS = "84 Rear belts"


def curve(samples):
  along, up, offset = map(list, zip(*samples))
  h = Line(*zip(along, up))
  s = Line(*zip(along, offset))
  return lambda t: (h(t), s(t))


cushion = curve(
  [
    (0, 289, 2767),
    (0.09, 331, 2744),
    (0.165, 409, 2736),
    (0.24, 453, 2759),
    (0.31, 463, 2821),
    (0.55, 442, 2944),
    (0.80, 419, 3056),
    (1, 417, 3176),
  ]
)
backrest = curve(
  [
    (0, 361, 3096),
    (0.063, 446, 3135),
    (0.097, 485, 3155),
    (0.176, 522, 3166),
    (0.38, 635, 3200),
    (0.64, 777, 3278),
    (0.82, 878, 3320),
    (0.922, 930, 3354),
    (0.97, 944, 3378),
    (1, 949, 3422),
  ]
)


def shape(x, t, back):
  u = abs(x)
  # The side pads taper around the inner wheelhouses. Keep two depressions
  # on either side of a single continuous centre bolster, including the nose.
  if back:
    h, s = backrest(t)
    s += 34 * exp(-(((u - 282) / 108) ** 2))
    s -= ramp(380, 516, u) * 64 * ramp(978, 644, h)
    s -= ramp(211, 45, u) * 63 * ramp(963, 764, h)
    s -= 27 * exp(-(((h - 472) / 32) ** 2))
    s += 14 * ramp(520, 586, u)
    s += ramp(505, 410, h) * ramp(429, 500, u) * -51
    h -= ramp(497, 624, u) * ramp(669, 934, h) * 43
  else:
    h, s = cushion(t)
    tunnel = ramp(167, 37, u)
    h += (81 * tunnel + 39 * ramp(361, 496, u)) * ramp(0.03, 0.24, t)
    h -= 24 * exp(-(((u - 287) / 94) ** 2)) * ramp(0.31, 0.67, t)
    s += tunnel * 61 * (1 - ramp(0.1, 0.588, t))
    s += 31 * ramp(444, 599, u) * ramp(0.7, 0.22, t)
    h -= 24 * ramp(491, 590, u) * ramp(0.616, 0.184, t)
    h += 14 * sin(8 * t - 1) * ramp(423, 563, u)
  return np.array((x, h, s))


def upholster(back, base, top, start, end, surface):
  insert = surface == "Slate cloth"
  xs = span(start, end, 51 if insert else 26)
  ts = span(base, top, max(6, int((top - base) * (117 if insert else 61))))
  toward = FORE if back else UP

  def fabric(x, t):
    a = shape(x, t, back)
    dropped = min((x - start), (end - x), 660 * (t - base), 660 * (top - t))
    p = 2.5 * ramp(9, 0, dropped)
    crease = sin(x * 0.123 + t * 22 + 0.6) * sin(t * 16 + 1.29)
    a += np.array(toward) * (-p + 0.68 * crease)
    return a

  name = "Seat back" if back else "Seat base"
  ob = patch(name, [[fabric(x, t) for x in xs] for t in ts], toward, REAR, surface)
  if insert:
    woven(ob, (1, 0, 0), (0, -0.481, 0.87) if back else (0, 0.975, 0.21), 0.483)
    for edge in (start, end):
      path = [fabric(edge, t) for t in ts]
      welting("Outer rolled seam", path, 1.26, toward, REAR, "Fell", sides=6)
      inset = edge + 4 if edge == start else edge - 4
      running_stitch("Seat piping", [fabric(inset, t) for t in ts], toward, REAR, pitch=5.44)
    if back:
      welting("Upper join", [fabric(x, top) for x in xs], 1.4, FORE, REAR, "Fell")


def foam():
  for back in (False, True):
    for a, b in [(-600, -396), (-137, 137), (396, 600)]:
      upholster(back, 0, 1, a, b, "Marine moquette")
    for sign in SIDES:
      left, right = sorted((sign * 137, sign * 396))
      for begin, end in (
        [(0, 0.145), (0.145, 0.716), (0.716, 1)] if back else [(0, 0.103), (0.103, 1)]
      ):
        surface = "Slate cloth" if back or begin else "Seat sides"
        upholster(back, begin, end, left, right, surface)
      if not back:
        continue
      # Rolled returns, disappearing into the rear side trim.
      rows = []
      for t in span(0, 1, 60):
        a = shape(sign * 600, t, back)
        direction = AFT
        rows.append(
          [
            a + np.array(direction) * drop + np.array((sign * x, 0, 0))
            for x, drop in [(0, 0), (13, 3), (19, 11), (21, 19), (20, 29), (11, 43)]
          ]
        )
      patch("Seat return" + suffix(sign), rows, (sign, 0, 0), REAR, "Marine moquette")
  # Tuck the outer returns around the wheelhouse and into the heel board.
  # Reach below the lowest corner of the rolled front section.
  for sign in SIDES:
    rows = []
    for t in span(0, 1, 57):
      x, h, s = shape(sign * 600, t, False)
      rows.append(
        [
          (x, h - 1, s),
          (x + sign * 13, h - 5, s + 1),
          (x + sign * 18, h - 16, s + 2),
          (x + sign * 19, min(h - 21, 296), s + 3),
          (x + sign * 12, 241, s + 12),
          (x - sign * 59, 237, s + 28),
        ]
      )
    patch("Squab gusset" + suffix(sign), rows, (sign, 0, 0), REAR, "Seat sides")
  for t, point in [(0, (0, 232, 2776)), (1, (0, 939, 3514))]:
    curve = [shape(x, t, bool(t)) for x in span(-599, 599, 91)]
    patch(
      "Heel" if not t else "Shoulder shelf",
      [curve, [(x, point[1], point[2]) for x, h, s in curve]],
      UP if t else FORE,
      REAR,
      "Seat sides",
    )


def webbing(name, anchors, normal, group, width=46):
  # Interpolate an arc-length parameter rather than tying curvature to
  # the spacing of anchor points.
  distances = np.r_[0, np.linalg.norm(np.diff(anchors, axis=0), axis=1).cumsum()]
  channels = [Line(*zip(distances, seq)) for seq in np.array(anchors).T]
  points = np.array([[value(t) for value in channels] for t in span(0, distances[-1], 47)])
  tangent = normalized(np.gradient(points, axis=0))
  across = normalized(np.cross(normal, tangent))
  out = normalized(np.cross(tangent, across))
  rows = []
  for p, u, n in zip(points, across, out):
    rows.append(
      [
        p + x * width * u + n * y
        for x, y in [
          (-0.51, -1),
          (-0.5, 0),
          (-0.445, 0.12),
          (0, 0.75),
          (0.445, 0.12),
          (0.5, 0),
          (0.51, -1),
          (0.44, -1.3),
          (0, -0.72),
          (-0.44, -1.3),
        ]
      ]
    )
  patch(name, rows, normal, group, "Webbing", wrap=True, closed=True)
  for d in (-0.45, 0.45):
    welting("Selvage", points + across * (d * width), 0.62, out, group, "Belt edge", sides=5)


def restraints(side):
  name = suffix(side)
  path = [
    (side * x, h, s)
    for x, h, s in [
      (535, 920, 3411),
      (516, 955, 3314),
      (515, 942, 3276),
      (511, 886, 3227),
      (506, 742, 3157),
      (504, 616, 3114),
      (496, 521, 3073),
      (481, 387, 3062),
    ]
  ]
  webbing("Rear sash" + name, path, FORE, BELTS)
  guide = Frame(path[1], w=FORE).tilted(-0.64)
  pad("Rear belt guide" + name, guide, 69, 22, 9, 24, 4, BELTS, "Graphite")
  latch = Frame((side * 508, 733, 3147), w=FORE).tilted(-0.32)
  pad("Rear collar" + name, latch, 57, 14, 4, 11, 2, BELTS, "Black ABS")
  pad("Sliding latch" + name, latch.at(0, -18, 7), 28, 32, 5, 3, 1, BELTS, "Bright nickel")
  pad("Lock notch" + name, latch.at(0, -17, 7.2), 12, 14, 1.7, 1, 0.25, BELTS, "Baffle")
  buckle = Frame((side * 119, 450, 3037), w=FORE).tilted(-0.53).rotated(-side * 0.15)
  pad("Rear buckle" + name, buckle, 40, 81, 9, 54, 4, BELTS, "Black ABS")
  pad("Buckle press" + name, buckle.at(0, 23, 0.74), 31, 25, 4, 12, 1.5, BELTS, "Release")


def assemble():
  from textiles import pile

  pile("Webbing", (0.023, 0.025, 0.03), 0.24, 0.41, 0.07)
  pile("Belt edge", (0.031, 0.032, 0.037), 0.21, 0.4, 0.05)
  foam()
  for side in SIDES:
    restraints(side)
