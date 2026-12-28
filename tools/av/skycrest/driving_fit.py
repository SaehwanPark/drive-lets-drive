"""A seated adult at the existing GT-32 eye. Dimensions are in vehicle millimetres."""

from math import cos, pi, sin, tau

import numpy as np
from apertures import post
from bench import webbing
from cards import facing
from finishes import grain
from formed import Frame, pad, welting
from greenhouse import side_x
from metal import finish, patch
from stations import AFT, FORE, MID, RIDE, SIDES, SPEC, UP, Line, span
from textiles import pile

YOKE = "111 Jacket"
LAP = "112 Lap"
HAT = "113 Head"
VISOR = "114 Shield"
WEB = "115 Driver belt"
EYE = np.array(SPEC["cameras"]["Eye"]) * 1000 + (0, RIDE, MID)
SEAT = EYE[0]


def wardrobe():
  pile("Twill", (0.035, 0.049, 0.064), 0.196, 0.695)
  pile("Rib", (0.018, 0.025, 0.031), 0.153)
  pile("Canvas", (0.039, 0.046, 0.059), 0.153)
  grain(finish("Palm", (0.027, 0.022, 0.019), 0.0, 0.412), 1403, 45, 0.084)
  grain(finish("Glove back", (0.051, 0.042, 0.037), 0.0, 0.342), 1204, 57, 0.095)
  finish("Seam", (0.148, 0.126, 0.106), 0.013, 0.562)
  finish("Vent", (0.0038, 0.0033, 0.0031), 0.0, 0.862)
  finish("Nickel snap", (0.218, 0.211, 0.191), 0.884, 0.339)
  finish("Helmet", (0.214, 0.221, 0.225), 0.36, 0.251, 0.51)
  finish("Seal", (0.0083, 0.0091, 0.011), 0.016, 0.531)
  finish("Smoke shield", (0.0121, 0.0167, 0.019), 0.278, 0.152, 0.533)
  finish("Binding", (0.122, 0.131, 0.132), 0.04, 0.41)
  finish("Glove piping", (0.089, 0.071, 0.053), 0.012, 0.476)
  finish("Visor rim", (0.047, 0.055, 0.062), 0.288, 0.286)


def profile(lines, count):
  axes = [Line(*zip([p[0] for p in lines], seq)) for seq in np.array(lines).T[1:]]
  for s in span(lines[0][0], lines[-1][0], count):
    yield (s, *(a(s) for a in axes))


def torso():
  # The jacket flattens against the sewn lumbar pad. The neck and
  # shoulders occupy the space between the two upper seat bolsters.
  fit = [
    (404, 132, 2198, 2410),
    (484, 157, 2181, 2421),
    (553, 151, 2191, 2449),
    (597, 153, 2206, 2465),
    (726, 151, 2256, 2510),
    (817, 161, 2283, 2551),
    (890, 185, 2301, 2560),
    (939, 191, 2334, 2569),
    (978, 166, 2377, 2565),
    (1004, 90, 2402, 2560),
    (1015, 61, 2419, 2550),
  ]
  rows, zipline = [], []
  for h, w, front, back in profile(fit, 48):
    row = []
    for t in span(0, tau, 56)[:-1]:
      a, b = sin(t), cos(t)
      crease = 4.7 * sin((h + 37 * a) * 0.113) + 2.6 * cos(h * 0.237 - a * 4)
      x = a * (w + crease * a * a)
      s = (front + back) * 0.5 - b * ((back - front) * 0.5 + crease)
      row.append([SEAT + x, h, s - a * a * 28])
    zipline.append(row[0])
    rows.append(row)
  patch("Jacket", rows, AFT, YOKE, "Twill", wrap=True, closed=True)
  welting("Zip", zipline, 3.6, FORE, YOKE, "Rib", sides=9)
  welting("Zip teeth", np.array(zipline) - (0, 0, 3), 1.3, FORE, YOKE, "Binding")
  for i, (r, h, material) in enumerate([(80, 1001, "Rib"), (61, 1043, "Seal")]):
    rolls = [(-36, r + 13), (-30, r + 17), (-6, r + 7), (9, r), (23, r), (27, r - 3)]
    rows = [
      [
        (SEAT + w * sin(a), h + y - 12 * cos(a), 2483 - 1.1 * w * cos(a))
        for a in span(0, tau, 46)[:-1]
      ]
      for y, w in rolls
    ]
    patch("Collar" if not i else "Lining", rows, AFT, YOKE, material, wrap=True, closed=True)


def trousers():
  for k in SIDES:
    rows = []
    # Leg folds drop below the lower spoke and the centre console lip.
    for s, x, y, w, h in profile(
      [
        (1737, 79, 232, 47, 34),
        (1813, 87, 375, 59, 51),
        (1873, 98, 503, 67, 80),
        (1925, 105, 552, 73, 75),
        (1998, 107, 529, 74, 79),
        (2108, 103, 476, 78, 89),
        (2246, 89, 438, 88, 87),
        (2356, 84, 438, 87, 85),
        (2400, 72, 437, 61, 56),
      ],
      53,
    ):
      row = []
      for t in span(0, tau, 39)[:-1]:
        fold = (1.7 * sin((s + 24 * cos(t)) / 12.7) + 0.77 * cos(0.15 * s + 2.2 * sin(t))) * (
          1 + sin(t)
        )
        row.append((SEAT + k * x + w * cos(t), y + (h + fold) * sin(t), s))
      rows.append(row)
    patch("Trouser", rows, (-1, 0, 0), LAP, "Canvas", wrap=True, closed=True)


def restraint():
  s, h = post(0.742)
  top = facing(1, s + 33, h, side_x(s, h) - 86).tilted(-0.45)
  # The right shoulder carries the diagonal to the inner latch at +116.
  path = [
    top(0, -31, 9.1),
    top(0, -36, 22),
    (500, 1044, 2600),
    (472, 990, 2458),
    (450, 952, 2331),
    (407, 893, 2282),
    (347, 810, 2261),
    (262, 701, 2241),
    (207, 610, 2234),
    (171, 552, 2281),
    (134, 505, 2397),
    (122, 480, 2463),
  ]
  webbing("Shoulder strap", path, (-0.33, 0.26, -1.0), WEB)
  webbing(
    "Lap belt",
    [
      (122, 480, 2463),
      (153, 520, 2319),
      (208, 551, 2209),
      (315, 555, 2169),
      (446, 545, 2190),
      (539, 521, 2260),
      (598, 450, 2390),
      (664, 278, 2592),
    ],
    (0, 0.42, -1),
    WEB,
  )
  latch = Frame((122, 476, 2469)).tilted(0.41)
  pad("Fastened clip", latch, 32, 54, 5, 19, 2, WEB, "Graphite")
  pad("Tab", latch.at(0, -18, 0), 8, 33, 3, 21, 1, WEB, "Bright nickel")


# The rest position, constrained by the actual seat back and headlining.
# Anchor the eye opening at h=1178, station 2471.5. The outer radius
# tapers sharply into the nape, clearing the head restraint.
SHELL = [
  (1027, 60, 2427, 2492),
  (1031, 77, 2395, 2532),
  (1059, 93, 2381, 2566),
  (1100, 103, 2372, 2581),
  (1130, 108, 2377, 2595),
  (1178, 112, 2393, 2620),
  (1213, 109, 2401, 2626),
  (1243, 96, 2424, 2612),
  (1260, 79, 2445, 2594),
  (1277, 46, 2478, 2564),
  (1281, 25, 2499, 2544),
  (1283, 1, 2520, 2522),
]
SHAPE = [Line(*zip([p[0] for p in SHELL], seq)) for seq in np.array(SHELL).T[1:]]


def shell(t, h, distance=0):
  w, front, back = (axis(h) for axis in SHAPE)
  a, b = sin(t), cos(t)
  # Blend the face shield into a rounder rear shell.
  flat = 1 + 0.083 * a * a * max(0, b)
  return np.array(
    [SEAT + (w + distance) * a, h, (front + back) / 2 - ((back - front) / 2 + distance) * b * flat]
  )


def head():
  ts = span(-pi, pi, 81)[:-1]

  def sweep(name, stations, material):
    rows = [[shell(t, h, r) for t in ts] for h, r in stations]
    patch(name, rows, FORE, HAT, material, wrap=True, closed=name == "Crown")

  sweep("Crown", [(h, 0) for h in span(1027, 1283, 67)], "Helmet")
  sweep(
    "Collar welt",
    [(1027, -0.6), (1027, 1), (1029, 1.6), (1035, 1.2), (1036, 0.7), (1036, -1)],
    "Seal",
  )
  rows = []
  for t in span(-1.574, 1.574, 77):
    edge = abs(t) / 1.574
    lo = 1120 + 33 * edge**2 + 21 * edge**8
    hi = 1216 + 3 * edge - 19 * edge**6
    row = [shell(t, h, 3.4 + 2.3 * cos(t)) for h in span(lo, hi, 23)]
    rows.append(row)
  patch("Shield", rows, FORE, VISOR, "Smoke shield", roll=1.6, depth=6)
  for i in (0, -1):
    lip = np.array([r[i] for r in rows])
    welting("Seal bead", lip, 2.8, FORE, VISOR, "Seal")
    welting("Visor lip", lip - (0, 0, 1.7), 1.32, FORE, VISOR, "Visor rim")
  for k in SIDES:
    hinge = Frame((SEAT + k * 112, 1176, 2503), (0, 0, k), UP, (k, 0, 0))
    hinge.turn("Hinge", [(23, -4), (23, 4), (19, 7), (2, 7)], VISOR, "Seal")
    hinge.turn("Pin", [(15, 7), (14, 8.5), (10, 8.5), (8, 9.8), (0.1, 10)], VISOR, "Nickel snap")
    for h in [1071, 1081, 1091]:
      pts = [shell(k * t, h, 0.3) for t in span(0.12, 0.42 - (h - 1071) * 0.003, 12)]
      welting("Vent slot", pts, 2.3, FORE, HAT, "Vent")
    pts = [shell(k * t, 1109 + 19 * sin(t), 0.35) for t in span(1.44, pi, 33)]
    welting("Undercut", pts, 1.79, UP, HAT, "Binding")


def seat():
  wardrobe()
  torso()
  trousers()
  restraint()
  head()
