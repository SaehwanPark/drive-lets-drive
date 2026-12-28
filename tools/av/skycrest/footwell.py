"""Carpet over the bulkhead, clipped mats, pedal box and doorsills."""

from math import pi, sin

from formed import Frame, pad, welting
from letterpress import Paint
from metal import patch
from stations import SIDES, UP, ramp, span, suffix
from textiles import pile
from trimmed import panel, softened, trace

FLOOR = "100 Footwells"
PEDALS = "101 Pedal box"


def carpet(x, s):
  a = abs(x)
  h = 224 + 3 * ramp(2280, 2693, s)
  h += ramp(1703, 1468, s) * 218 + ramp(1527, 1447, s) * 211
  h += ramp(621, 704, a) * 84
  h += ramp(181, 63, a) * (94 + 73 * ramp(2613, 2854, s))
  h += ramp(3000, 3211, s) * 144
  return h


def pilework():
  rows = []
  for s in span(1448, 3177, 88):
    rows.append([(x, carpet(x, s), s) for x in span(-720, 720, 92)])
  patch("Main carpet", rows, UP, FLOOR, "Floor pile", roll=1.64, depth=12)
  for k in SIDES:
    rows = []
    for s in span(1478, 3180, 55):
      rows.append(
        [
          (x * k, h, s)
          for x, h in [
            (618, 211),
            (656, 248),
            (670, 291),
            (678, 313),
            (689, 319),
            (696, 324),
            (708, 326),
            (752, 326),
            (771, 331),
            (777, 338),
            (779, 344),
          ]
        ]
      )
    patch("Scuff moulding" + suffix(k), rows, UP, FLOOR, "Black ABS", roll=1.6, depth=9)
    rail = Frame((k * 720, 328, 2214)).tilted(-pi / 2).rotated(k * pi / 2)
    pad("Sill cap", rail, 831, 53, 19, 9, 4, FLOOR, "Graphite")
    stamp = Paint("Threshold", FLOOR, "Trim edge")
    stamp.text(rail.at(0, 0, 0.74), "SKYCREST", 20, aspect=2.06, bold=0.18)
    stamp.finish()
    for u in (-294, 0, 294):
      rail.at(u, 18, 1).turn(
        "Sill screw", [(5, -2), (4.6, 0), (4, 0.47), (1, 0.51)], FLOOR, "Baffle", 16
      )


def mat(k):
  outline = trace(
    softened(
      [(149, 1718), (202, 1591), (536, 1588), (641, 1650), (638, 2087), (125, 2080), (132, 1915)],
      [31, 27, 45, 38, 28, 24, 14],
    ),
    9,
  )

  def point(x, s):
    return k * x, carpet(x, s) + 8.2 + 0.49 * sin(0.20 * (0.83 * x - s)), s

  panel(
    "Overmat" + suffix(k),
    outline,
    [],
    [(x, s) for x in range(126, 642, 6) for s in range(1588, 2086, 7)],
    point,
    UP,
    FLOOR,
    "Mat",
    hem=(2.41, 9),
  )
  welting("Binding", [point(x, s) for x, s in outline], 3.45, UP, FLOOR, "Braid", loop=True)
  tag = Frame((513 * k, 234.1, 1934)).tilted(-pi / 2)
  pad("Mat label", tag, 87, 14, 6, 6, 2.31, FLOOR, "Horn surround")
  ink = Paint("Floor script", FLOOR, "Release")
  ink.text(tag.at(0, 0, 0.43), "SKYCREST", 6.68, aspect=1.36)
  ink.finish()
  if k > 0:
    heel = Frame((436, 237.4, 1791)).tilted(-pi / 2)
    pad("Heel pad", heel, 238, 104, 38, 9, 3.91, FLOOR, "Weather seal")
    for x in span(-97, 97, 10):
      pad("Heel rib", heel.at(x, 0, 1), 8, 88 - 27 * (x / 100) ** 4, 3.7, 4, 1, FLOOR, "Baffle")


def transmission():
  def point(x, s):
    return x, carpet(x, s) + 8.46 + 0.49 * sin(0.20 * (0.83 * x - s)), s

  xs = span(-256, 256, 62)
  rows = [[point(x, z) for x in xs] for z in span(2573, 2860, 49)]
  patch("Rear overmat", rows, UP, FLOOR, "Mat", roll=2.24, depth=9)
  for k in SIDES:
    welting("Rear piping", [point(k * 153, s) for s in span(2660, 2819, 32)], 3, UP, FLOOR, "Braid")
  tag = Frame((0, carpet(0, 2770) + 11, 2770)).tilted(-1.949)
  pad("Rear label", tag, 85, 13, 4, 7, 1.92, FLOOR, "Horn surround")
  ink = Paint("Rear embroidery", FLOOR, "Release")
  ink.text(tag.at(0, 0, 0.4), "SKYCREST", 6.31, aspect=1.31)
  ink.finish()


def pads():
  for name, x, h, s, w, d, tilt in [
    ("Footrest", 188, 339, 1612, 68, 151, -0.64),
    ("Clutch", 295, 350, 1712, 63, 69, -0.39),
    ("Brake", 435, 354, 1701, 69, 67, -0.39),
    ("Throttle", 536, 330, 1670, 40, 114, -0.56),
  ]:
    base = Frame((x, h, s)).tilted(tilt)
    top = Frame((x, 562, 1624)).tilted(-0.22)
    if name == "Footrest":
      pad("Dead pedal", base.at(0, 0, -4), w + 9, d + 11, 13, 142, 6, PEDALS, "Black ABS")
    else:
      end = Frame((x, h, s - 24))
      pad("Pedal stay", top.at(0, 0, -6), 44, 89, 9, 191, 4, PEDALS, "Graphite")
      mid = top.at(-17, -103, -73 if name == "Throttle" else 12)
      rows = []
      for t in span(0, 1, 11):
        p = (1 - t) ** 2 * top() + 2 * t * (1 - t) * mid() + t * t * end()
        rows.append(
          [
            p + [a, 0, b]
            for a, b in [(-6, -19), (-7, -18), (-7, 6), (-5, 9), (5, 9), (7, 6), (7, -18), (5, -19)]
          ]
        )
      patch("Hanger", rows, (0, 0, 1), PEDALS, "Grained steel", wrap=True, closed=True)
    pad(name + " shoe", base.at(0, 0, -4), w - 4, d - 2, 7, 17, 3, PEDALS, "Graphite")
    pad(name, base, w, d, 9, 14, 3, PEDALS, "Baffle")
    for u in span(-w / 2 + 6, w / 2 - 6, round(w / 7) - 1):
      pad(
        "Rubber rib",
        base.at(u, 0, 1.74),
        3.73,
        d - 9 - 7 * (2 * u / w) ** 4,
        1.38,
        3,
        0.64,
        PEDALS,
        "Weather seal",
        segments=3,
      )


def assemble():
  pile("Floor pile", (0.013, 0.014, 0.017), 0.193, 2.44, 0.39)
  pile("Mat", (0.054, 0.059, 0.062), 0.283, 2.14, 0.46, fleck=219)
  pile("Braid", (0.262, 0.217, 0.167), 0.253, 1.09)
  pilework()
  for k in SIDES:
    mat(k)
  transmission()
  pads()
