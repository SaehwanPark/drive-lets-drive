"""Five-speed lever, shaped hide gaiters, parking brake and the transmission cover."""

from math import cos, exp, pi, sin, tau

import numpy as np
from fascia import rim
from formed import Frame, pad, welting
from letterpress import Paint
from metal import normalized, patch
from stations import UP, Line, mix, ramp, span
from textiles import running_stitch

TUNNEL = "95 Transmission cover"
GEAR = "96 Shifter"
BRAKE = "97 Handbrake"
TABLE = Frame((-9, 451, 2134)).tilted(-1.232)
PAWL = Frame((69, 414, 2362)).tilted(-2.352)


def gaiter(brake):
  group = BRAKE if brake else GEAR
  material = "Horn surround" if brake else "Wheel hide"
  floor = Frame((69, 396, 2352)).tilted(-1.51) if brake else TABLE
  neck = PAWL.at(0, 0, 117) if brake else Frame((-9, 536, 2148)).tilted(-1.51)

  # Collapse each corner gradually. The stitched panels have two different
  # weights and the gathered sides fold back against the lever.
  def form(t, a):
    u, v = cos(a), sin(a)
    p = mix(6.42, 2, ramp(0.03, 0.93, t))
    q = (abs(u) ** p + abs(v) ** p) ** (-1 / p)
    v *= q
    u *= q
    b = 0.62 if brake else 1.0
    frill = sin(t * pi) ** 0.63
    # One loose diagonal valley and two compressed horizontal creases.
    slack = t + 0.112 * sin(2 * a + 2.37 * t) + 0.077 * cos(3 * a - 1.84 * t)
    pinch = (
      7.7 * exp(-(((slack - 0.14) / 0.084) ** 2))
      - 10.2 * exp(-(((slack - 0.254) / 0.066) ** 2))
      + 6.1 * exp(-(((slack - 0.346) / 0.089) ** 2))
      - 6.6 * exp(-(((slack - 0.664) / 0.119) ** 2))
    )
    pinch += (
      sin(5 * a + 2.71 * t + 0.68) * 7.49
      + sin(3 * a - 1.93 * t) * 4.68
      + cos(8 * a + 4.8 * t) * 1.89
    )
    released = frill * b * pinch
    foot = floor((32 if brake else 75) * u, (74 if brake else 78) * v, -9)
    cap = neck((15.1 if brake else 20.6) * u, (15.25 if brake else 20.6) * v, 1.7)
    point = mix(foot, cap, t)
    radial = normalized(mix(floor.direction(u, v, 0), neck.direction(u, v, 0), t))
    point += radial * (released + frill * 2.1)
    point += (
      floor.axes[2]
      * frill
      * (3.62 * cos(4 * a - 2.1 * t) + 3.87 * exp(-(((slack - 0.23) / 0.09) ** 2)))
    )
    return point

  count = 84
  rows = np.array([[form(t, a) for a in span(0, tau, count)[:-1]] for t in span(0, 1, 42)])
  patch("Gaiter", rows, -floor.axes[0], group, material, wrap=True)
  normals = normalized(
    np.cross(np.roll(rows, -1, axis=1) - np.roll(rows, 1, axis=1), np.gradient(rows, axis=0))
  )
  for col in (0, 21, 42, 63):
    path = rows[:, col]
    n = normals[:, col]
    welting("Turning", path, 0.79, n, group, material)
    if brake or col in (0, 42):
      side = normalized(np.cross(np.gradient(path, axis=0), n))
      for k in (-1, 1):
        running_stitch(
          "Bind", path + side * (k * 1.84), n, group, "Leather thread", pitch=3.44, radius=0.36
        )
  return neck


def gearstick():
  shaft = gaiter(False)
  shaft.turn(
    "Boot stay",
    [(15, -11), (22.2, -5), (22.2, -3), (21.8, 1.1), (20.4, 3.4), (17, 3.7), (14, -2)],
    GEAR,
    "Graphite",
    56,
  )
  radius = Line(
    (-3, 16.8),
    (4, 17.8),
    (24, 19.7),
    (43, 24.5),
    (55, 25.6, 0),
    (65, 24.21),
    (74, 18),
    (77, 12.87),
    (78, 8.8),
    (78.6, 0.2),
  )
  knots = span(-3, 72, 32) + span(73, 77, 7) + [78, 78.4, 78.6]
  shaft.turn("Shift knob", [(radius(z), z) for z in knots], GEAR, "Wheel hide", 64)
  for theta in (-2.1, -1.04, 1.04, 2.1):
    a, b = cos(theta), sin(theta)
    path = [shaft(a * radius(z), b * radius(z), z) for z in knots[:-3]]
    welting("Knob piping", path, 0.53, shaft.direction(a, b, 0), GEAR, "Horn surround", sides=6)
    running_stitch(
      "Fold", path, shaft.direction(a, b, 0), GEAR, "Leather thread", radius=0.26, pitch=3.4
    )
  shaft.turn(
    "Shift cap",
    [(13.7, 74), (13.5, 77), (12.03, 78.65), (10.31, 78.84), (0.13, 78.84)],
    GEAR,
    "Horn surround",
    44,
  )
  gate = Paint("Gate", GEAR, "Trim edge")
  head = shaft.at(0, 0, 79.03)
  gate.stroke(head, [(-6, 0), (6, 0)], 0.61)
  for i, num in enumerate(["1", "3", "5"]):
    at = head.at(-6 + i * 6)
    gate.stroke(at, [(0, -3.41), (0, 3.41)], 0.62)
    gate.text(at.at(0, 6.37), num, 3.4, bold=0.17)
    gate.text(at.at(0, -6.37), ["2", "4", "R"][i], 3.4, bold=0.17)
  gate.finish()


def handbrake():
  grip = gaiter(True)
  PAWL.turn("Lever", [(9, -63), (11, 113), (11, 138)], BRAKE, "Graphite")
  grip.turn(
    "Parking brake grip",
    [
      (11, -8),
      (16, -4),
      (17.1, 0),
      (17.5, 5),
      (17.42, 11),
      (15.26, 22),
      (14.73, 79),
      (15.5, 123),
      (15.37, 136),
      (14.44, 141),
      (12.31, 143),
      (7, 144),
      (5.81, 140),
    ],
    BRAKE,
    "Wheel hide",
    52,
  )
  grip.turn(
    "Parking brake button",
    [(5.91, 130), (6.2, 148), (5.8, 154), (5.33, 155.6), (0.09, 155.9)],
    BRAKE,
    "Trim edge",
  )
  for z in [3, 7.3]:
    grip.turn(
      "Grip rib",
      [(17.32, z - 1), (17.8, z - 0.4), (17.8, z + 0.4), (17.38, z + 1)],
      BRAKE,
      "Horn surround",
    )
  path = [
    grip(0, -r, d) for r, d in [(17.4, 11), (15.3, 22), (14.74, 79), (15.51, 123), (15.43, 136)]
  ]
  welting("Grip seam", path, 0.71, -grip.axes[1], BRAKE, "Leather thread")


def tunnel():
  rows = []
  # The top sweeps out of the ashtray land, dips below the gear plate and
  # stays low until clear of the uncovered parking-brake slot.
  for s, w, h in [
    (1642, 125, 560),
    (1840, 125, 588),
    (1979, 125, 576),
    (1993, 125, 546),
    (2008, 124, 514),
    (2020, 122, 499),
    (2048, 120, 479),
    (2107, 118, 458),
    (2180, 117, 433),
    (2219, 116, 419),
    (2242, 115, 411),
    (2279, 114, 402),
    (2301, 113, 400),
    (2418, 108, 390),
    (2457, 105, 403),
    (2497, 104, 425),
    (2579, 102, 430),
    (2692, 101, 426),
    (2710, 94, 414),
    (2724, 94, 403),
    (2735, 94, 387),
    (2745, 94, 352),
    (2752, 93, 288),
  ]:
    plate = ramp(1993, 2032, s) * ramp(2243, 2220, s)
    pocket = ramp(2219, 2271, s) * ramp(2457, 2415, s)
    groove = 24 * plate + 57 * pocket
    row = [
      (-w, 206),
      (-w, 226),
      (-w + 1, h - 37),
      (-w + 2, h - 14),
      (-w + 4, h - 7),
      (-w + 8, h - 3),
      (-w + 11, h - 2),
      (-w + 13, h - 2 - groove * 0.4),
      (-w + 18, h - 2 - groove),
      (-w + 40, h - groove),
    ]
    rows.append(
      [(x, y, s) for x, y in row + [(0, h - groove)] + [(-x, y) for x, y in reversed(row)]]
    )
  patch("Transmission tunnel", rows, UP, TUNNEL, "Black ABS", wrap=True, closed=True)

  face = TABLE.at(9, 0, 1.4)
  rim(
    "Centre sash",
    face,
    213,
    232,
    22,
    [
      (0, -49),
      (0, -14),
      (1, -10),
      (3, -6),
      (6, -2),
      (9, -0.6),
      (13, 0),
      (20, 0),
      (22, -0.31),
      (24, -1.21),
      (25, -5),
      (25, -22),
    ],
    TUNNEL,
    "Satin console",
  )
  rim(
    "Boot retainer",
    face.at(0, 0, -2),
    167,
    186,
    14,
    [(0, -17), (0, -2), (1, 0), (4, 1), (7, 0), (9, -3), (10, -14)],
    TUNNEL,
    "Graphite",
  )
  pad("Shift opening", face.at(0, 0, -13), 183, 197, 12, 32, 4, TUNNEL, "Mask")
  tray = Frame((-34, 405, 2355)).tilted(-1.49)
  pad("Pocket base", tray.at(32, 0, -42), 192, 239, 14, 36, 5, TUNNEL, "Black ABS")
  pad("Parking recess", tray.at(101, 0, -9), 77, 220, 11, 45, 4, TUNNEL, "Black ABS")
  rim(
    "Change tray",
    tray,
    130,
    218,
    16,
    [(0, -47), (0, -6), (2, -1), (4, 0), (9, 0), (12, -1), (14, -4), (16, -18), (17, -38)],
    TUNNEL,
    "Padded dash",
  )
  pad("Tray lining", tray.at(0, 0, -38), 108, 195, 7, 14, 3, TUNNEL, "Horn surround")
  pad("Brake slot", tray.at(103, 0, -8), 63, 194, 15, 33, 6, TUNNEL, "Mask")
  arm = Frame((0, 452, 2576)).tilted(-pi / 2)
  pad("Armrest seat", arm.at(0, 0, -16), 183, 244, 29, 32, 9, TUNNEL, "Graphite")
  pad("Armrest cover", arm, 181, 238, 24, 23, 9, TUNNEL, "Padded dash")


def assemble():
  gearstick()
  handbrake()
  tunnel()
