"""Recessed chassis, front bulkhead and sill end returns seen through the wheel bays."""

from metal import patch
from stations import FORE, SIDES, intervals, ramp, span, suffix

GROUP = "17 Closures"


def floor():
  rows = []
  for s in intervals(
    312, (567, 9), (1332, 14), (1700, 10), (2898, 11), (3194, 9), (3935, 10), (4348, 12)
  ):
    width = 467 + 286 * ramp(1351, 1404, s) * ramp(3183, 3129, s)
    height = (
      172
      + 26 * ramp(1310, 1610, s)
      + 98 * ramp(3208, 4133, s)
      + 29 * ramp(667, 330, s)
      + 59 * ramp(4180, 4338, s)
    )
    # Central transmission relief, side folds and turned-up perimeter.
    profile = [
      (0, 23),
      (84, 23),
      (118, 17),
      (137, 7),
      (165, 1),
      (220, 0),
      (238, -7),
      (287, -9),
      (302, 0),
      (width - 34, 11),
      (width - 12, 18),
      (width, 36),
      (width, 127),
    ]
    profile = [(-x, h) for x, h in profile[:0:-1]] + profile
    rows.append([(x, height + h, s) for x, h in profile])
  patch("Undertray", rows, (0, -1, 0), GROUP, "Backing", roll=3, depth=12)


def dash():
  patch(
    "Radiator support",
    [[(x, h, 382 + x * x * 0.0003) for x in span(-740, 740, 28)] for h in span(186, 681, 8)],
    FORE,
    GROUP,
    "Backing",
    roll=3,
    depth=26,
  )
  patch(
    "Bulkhead",
    [
      [(x, h, s + 64 * (x / 731) ** 2) for x in span(-731, 731, 42)]
      for h, s in [
        (202, 1420),
        (401, 1420),
        (628, 1411),
        (716, 1422),
        (831, 1431),
        (874, 1460),
        (905, 1565),
      ]
    ],
    FORE,
    GROUP,
    "Backing",
    roll=3,
    depth=18,
  )


def closures(side):
  for name, s, d in [("Front", 1331, 1), ("Rear", 3191, -1)]:
    rows = []
    for u in span(0, 1, 6):
      rows.append(
        [
          (side * x, 182 + u * (370 - 182) + (1 - u) * max(0, x - 660) * 0.24, s + d * k)
          for x, k in [(425, 2), (490, 2), (563, 12), (702, 24), (787, 15), (820, 3)]
        ]
      )
    patch(name + " sill cap" + suffix(side), rows, (0, 0, -d), GROUP, "Backing", roll=2.2, depth=8)
  patch(
    "Sill flange" + suffix(side),
    [
      [(side * x, h, z) for x, h in [(687, 290), (696, 237), (707, 221), (734, 215), (745, 232)]]
      for z in span(1330, 3190, 26)
    ],
    (side, 0, 0),
    GROUP,
    "Backing",
  )


def assemble():
  floor()
  dash()
  for side in SIDES:
    closures(side)
