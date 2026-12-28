"""Roof cloth, pillar claddings, rear parcel shelf and front sash guides."""

from math import pi, sin

from apertures import post, screen
from bench import webbing
from cards import facing
from formed import Frame, pad, welting
from greenhouse import edge, reveal, roof, side_x
from metal import patch
from stations import SIDES, UP, intervals, mix, ramp, span, suffix
from textiles import pile

LINER = "102 Headliner"
POSTS = "103 Trimmers"
REAR = "104 Parcel shelf"
TRIM = "105 Visors"
BELTS = "106 Front seat belts"
DOWN = (0, -1, 0)


def ceiling():
  rows = []
  for k in span(1, 2, 51):
    row = []
    for q in span(-1, 1, 63):
      x, h, s = roof(k, q)
      leading = ramp(1.174, 1, k)
      trailing = ramp(1.819, 2, k)
      edge = ramp(0.69, 1, abs(q))
      drop = 24 + 8 * edge + 9 * leading + 9 * trailing
      row.append((x, h - drop, s - 11 * leading + 15 * trailing))
    rows.append(row)
  patch("Fabric roof", rows, DOWN, LINER, "Roof cloth", roll=2.5, depth=22)
  for label, i, d in [("Header", 0, 1), ("Backlight trim", -1, -1)]:
    path = rows[i]
    section = [
      (0, 58),
      (-4, 38),
      (-4, 10),
      (-4, 2),
      (4, -2),
      (16, -2.4),
      (27, -1),
      (32, 4),
      (33, 13),
      (32, 29),
    ]
    patch(
      label,
      [[(x, h + y, s + d * z) for y, z in section] for x, h, s in path],
      DOWN,
      LINER,
      "Roof cloth",
      wrap=True,
      closed=True,
    )
    welting(
      "Screen edge", [(x, h + 3, s + d * 7) for x, h, s in path], 3.84, DOWN, LINER, "Graphite"
    )


def cant(k):
  rows = []
  # The forward and rear linings track the independent roof and side-glass
  # cut lines. The padding grows around the rear shoulder-belt anchorage.
  for f in intervals(0, (0.93, 48), (1.64, 36), (2.08, 21), (3, 37)):
    front = ramp(1.2, 0.88, f)
    rear = ramp(1.9, 2.161, f)
    foot = max(ramp(0.13, 0, f), ramp(2.846, 3, f))
    t = max(front, rear)
    a, b = reveal(f), edge(f)
    profile = [
      (0, 17, 2),
      (0, 22, 8),
      (0.02, 26, 12),
      (0.1, 35, 14),
      (0.27, 47, 17),
      (0.53, 55, 21),
      (0.76, 53, 24),
      (0.93, 48, 26),
      (1.02, 34, 24),
      (1.06, 16, 17),
      (1.06, 10, 9),
      (0.95, 8, 5),
    ]
    strip = []
    for u, dx, dh in profile:
      x, h, s = mix(a, b, u)
      push = front * (12 + 21 * u) - rear * (20 + 11 * u)
      lift = 12 * (1 - t) * sin(pi * u)
      inward = dx * (0.81 + 0.27 * t + 0.39 * rear)
      strip.append((k * (x - inward), h - dh - lift - 73 * foot, s + push))
    rows.append(strip)
  patch(
    "Cantrail lining" + suffix(k), rows, (-k, -0.27, 0), POSTS, "Post cloth", wrap=True, closed=True
  )
  welting("Door weatherstrip", [r[1] for r in rows], 5.17, (-k, 0, 0), POSTS, "Weather seal")
  rows = []
  for t in span(-0.067, 1.047, 37):
    s, h = post(t)
    x = side_x(s, h)
    rows.append(
      [
        (k * (x - u), h, s + ds)
        for u, ds in [
          (14, -11),
          (32, -13),
          (49, -11),
          (57, -7),
          (61, 0),
          (63, 22),
          (63, 52),
          (60, 72),
          (54, 78),
          (44, 81),
          (29, 81),
          (15, 75),
        ]
      ]
    )
  patch("Pillar lining" + suffix(k), rows, (-k, 0, 0), POSTS, "Post cloth", wrap=True, closed=True)


def sunshades():
  for k in SIDES:
    # Folded against the lining, the inner clip sits aft of the mirror stalk.
    # Follow the transverse crown. Keep the leading edge above the
    # sightline to the head seal, with the hinges in the roof cloth.
    base = Frame((k * 285, 1268, 2280)).rotated(-0.089 * k).tilted(1.469)
    pad("Sun visor" + suffix(k), base, 386, 164, 27, 18, 8, TRIM, "Visor cloth", segments=8)
    for dx in (142, -156):
      link = base.at(k * dx, -64, 1)
      pad("Visor hinge", link, 38, 34, 8, 27, 3, TRIM, "Graphite")
      pad("Clip", link.at(0, 0, 4), 11, 26, 4, 8, 1.82, TRIM, "Black ABS")
    if k < 0:
      pad("Vanity flap", base.at(11, 3, 3), 184, 91, 9, 6, 2.75, TRIM, "Post cloth")
      pad("Catch", base.at(11, 47, 6), 42, 7, 3, 9, 1, TRIM, "Black ABS")
    else:
      pad("Card band", base.at(k * 113, 0, 2.3), 37, 164, 4, 6, 1, TRIM, "Webbing")
  lamp = Frame((0, 1300, 2675)).tilted(pi / 2)
  pad("Dome bezel", lamp, 149, 84, 18, 21, 7, TRIM, "Post cloth")
  pad("Dome lens", lamp.at(0, 0, 5), 126, 56, 13, 9, 4, TRIM, "Visor cloth")
  for u in span(-53, 53, 30):
    pad("Lens rib", lamp.at(u, 0, 5.55), 2, 43, 0.87, 2, 0.31, TRIM, "Visor cloth", segments=3)
  pad("Lamp switch", lamp.at(0, 32, 4), 34, 8, 4, 11, 1.76, TRIM, "Black ABS")


def parcel():
  rows = []
  for t in span(0, 1, 22):
    row = []
    for q in span(-1, 1, 54):
      s = screen(False, q, 0)[2]
      row.append((q * mix(652, 648, t), mix(937, 965, t) - 14 * q * q, mix(3458, s, t)))
    rows.append(row)
  patch("Luggage shelf", rows, UP, REAR, "Floor pile", roll=4, depth=21)
  for k in SIDES:
    f = Frame((k * 331, 948, 3596)).tilted(-1.64)
    pad("Rear speaker", f, 251, 127, 47, 29, 11, REAR, "Black ABS")
    pad("Rear grille", f.at(0, 0, 1.4), 238, 113, 41, 11, 4, REAR, "Grille")
    for u in span(-93, 93, 43):
      pad(
        "Rear mesh",
        f.at(u, 0, 1.89),
        1.76,
        94 - 11 * (u / 93) ** 6,
        0.8,
        2,
        0.36,
        REAR,
        "Mask",
        segments=2,
      )


def sash(k):
  s, h = post(0.742)
  x = side_x(s, h) - 69
  top = facing(k, s + 33, h, x - 17).tilted(-0.45)
  pad("Sash top" + suffix(k), top, 79, 52, 16, 38, 7, BELTS, "Black ABS")
  top.turn("Bolt cover", [(12, -2), (13, 3), (12, 6), (9, 7), (0.1, 7.3)], BELTS, "Graphite")
  pad("Rail", top.at(0, -32, 6), 68, 27, 12, 31, 5, BELTS, "Black ABS")
  pad("Guide", top.at(0, -30, 9.4), 53, 8, 4, 7, 1, BELTS, "Mask")
  path = [
    top(0, -31, 9.1),
    top(0, -38, 12),
    top(0, -51, 11),
    (k * 546, 947, 2768),
    (k * 573, 763, 2758),
    (k * 602, 549, 2734),
    (k * 627, 397, 2682),
    (k * 664, 278, 2592),
  ]
  webbing("Front sash" + suffix(k), path, (-k, 0, 0), BELTS)
  tab = facing(k, 2765, 898, 549).tilted(-0.147)
  pad("Latch collar", tab, 63, 17, 7, 19, 3, BELTS, "Black ABS")
  blade = tab.at(0, -14, 8).tilted(-0.82)
  pad("Tongue", blade, 28, 37, 4, 3.6, 1, BELTS, "Bright nickel")
  pad("Slot", blade.at(0, -6, 0.37), 13, 14, 2, 1, 0.42, BELTS, "Baffle")


def assemble():
  pile("Roof cloth", (0.088, 0.085, 0.09), 0.263, 1.43, 0.083)
  pile("Post cloth", (0.025, 0.024, 0.027), 0.26, 0.78, 0.062)
  pile("Visor cloth", (0.107, 0.099, 0.101), 0.271, 0.82, 0.093)
  ceiling()
  sunshades()
  parcel()
  for k in SIDES:
    cant(k)
    sash(k)
