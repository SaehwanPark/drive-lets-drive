"""Front doors and rear side trim. The front panel moves with its separate outer skin."""

from math import cos, pi, sin, sqrt, tau

import numpy as np
from fascia import rim
from flank import outer, window_h, window_x
from formed import Frame, oval, pad, welting
from letterpress import Paint
from metal import finish, mesh, patch
from quarters import DOOR_A, DOOR_B
from stations import SIDES, UP, mix, ramp, span, suffix
from textiles import pile, woven
from trimmed import panel, softened, trace

SIDE = "98 Door linings"
BACK = "99 Quarter trim"


def facing(k, s, h, x):
  return Frame((k * x, h, s), (0, 0, k), UP, (-k, 0, 0))


def shut(k):
  for edge in (DOOR_A, DOOR_B):
    sign = 1 if edge is DOOR_A else -1
    rows = []
    for h in span(323, 854, 42):
      s = edge(h) + sign * 2
      out = outer(s, h)
      rows.append(
        [
          (k * x, h, s + sign * d)
          for x, d in [
            (out - 10, 9),
            (out - 9, 2),
            (out - 12, 1),
            (out - 19, 1),
            (789, 1),
            (777, 3),
            (772, 8),
            (764, 27),
            (744, 31),
            (716, 37),
          ]
        ]
      )
    patch("Door return" + suffix(k), rows, (0, 0, -sign), SIDE, "Paint")
  row = []
  for s in span(1583, 2715, 41):
    row.append(
      [
        (k * x, h, s)
        for x, h in [(outer(s, 323) - 9, 323), (793, 323), (770, 324), (738, 331), (707, 347)]
      ]
    )
  patch("Door foot" + suffix(k), row, (0, -1, 0), SIDE, "Paint")


def substrate(k, front):
  group = SIDE if front else BACK
  tail = suffix(k)
  rows = []
  for t in span(0, 1, 39):
    ring = []
    for x, h in [
      (759, 353),
      (756, 346),
      (744, 339),
      (730, 338),
      (710, 339),
      (687, 343),
      (678, 356),
      (676, 376),
      (680, 425),
      (685, 509),
      (687, 585),
      (692, 636),
      (693, 732),
      (695, 797),
      (711, 833),
      (740, 840),
      (764, 813),
      (770, 725),
      (768, 607),
      (764, 505),
    ]:
      # Follow the outside of the rear wheel tub. A straight vertical
      # closing edge would pass through it ahead of the crown.
      stop = min(3388, 3564 - 409 * sqrt(max(0, 1 - ((h - 330) / 401) ** 2)))
      s = mix(DOOR_A(h) + 31, DOOR_B(h) - 35, t) if front else mix(DOOR_B(h) - 28, stop, t)
      # Quarter trim kicks inboard over the tub but stays behind the backrest.
      offset = ramp(2830, 3197, s) * (53 + ramp(860, 510, h) * 101)
      ring.append((k * (x - offset), h, s))
    rows.append(ring)
  if not front:
    seal = []
    for x, h, s in rows[0][4:15]:
      seal.append(
        [
          (x + 12 * k, h, s - 25),
          (x + 4 * k, h, s - 12),
          (x + 3 * k, h, s - 3),
          (x + 6 * k, h, s + 8),
        ]
      )
    patch("Door seal" + tail, seal, (-k, 0, 0), group, "Weather seal")
  # The lower shut slopes forward sharply. Across that bend a single
  # n-gon would cut through the adjoining panel near the armrest.
  for index, sign in ((0, -1), (-1, 1)):
    edge = rows[index]
    front_radii = []
    cap = []
    for i, (x, h, s) in enumerate(edge):
      shift = k * ramp(736, 707, abs(x))
      cap.append([(x + shift * 4, h, s), (x + shift * 14, h, s), (k * 747, h, s), (k * 769, h, s)])
      front_radii.append(
        [
          (x, h, s - sign * 7),
          (x + shift, h, s - sign * 3.1),
          (x + shift * 2, h, s - sign * 1),
          (x + shift * 4, h, s),
        ]
      )
    if index == 0:
      rows = [*np.swapaxes(front_radii, 0, 1)[::-1], *rows[1:]]
    else:
      rows = [*rows[:-1], *np.swapaxes(front_radii, 0, 1)]
    patch("Trim return" + tail, cap[3:16], (0, 0, sign), group, "Black ABS")
  patch("Trim board" + tail, rows, (-k, 0, 0), group, "Black ABS", wrap=True)
  rows = []
  for s in span(1594, 2815, 53) if front else span(2819, 3347, 40):
    edge = window_x(s)
    bottom = window_h(s)
    x = 684 + 13 * ramp(2450, 1686, s) - 12 * ramp(2590, 2820, s) - 40 * ramp(2819, 3281, s)
    profile = [
      (edge - 26, bottom - 58),
      (edge - 26, bottom + 1),
      (edge - 31, bottom + 6),
      (edge - 41, bottom + 7),
      (x + 5, bottom + 6),
      (x - 6, bottom + 1),
      (x - 11, bottom - 10),
      (x - 12, bottom - 23),
      (x - 12, bottom - 53),
      (x - 11, bottom - 79),
      (x - 9, bottom - 91),
      (x - 4, bottom - 98),
      (x + 6, bottom - 101),
      (x + 21, bottom - 102),
      (edge - 9, bottom - 101),
      (edge - 5, bottom - 76),
    ]
    rows.append([(k * u, h, s) for u, h in profile])
  patch("Window bolster" + tail, rows, (-k, 0, 0), group, "Padded dash", wrap=True, closed=True)


def insert(k, front):
  # Shallow, sewn door inset with a raised lower corner at the rear.
  if front:
    poly = [
      (1940, 800),
      (1959, 693),
      (2019, 641),
      (2530, 643),
      (2692, 674),
      (2779, 824),
      (2779, 836),
      (2451, 825),
    ]
    radii = [21, 25, 39, 65, 61, 5, 5, 32]
  else:
    poly = [(2854, 841), (2920, 681), (3142, 675), (3320, 809), (3320, 846)]
    radii = [12, 48, 36, 9, 4]
  group = SIDE if front else BACK
  outline = trace(softened(poly, radii), 8.7)

  def point(s, h):
    x = 679 + ramp(829, 670, h) * 2.1 - ramp(2440, 2794, s) * 12 - 9 * ramp(693, 647, h)
    if not front:
      x -= ramp(2815, 3197, s) * (53 + 101 * ramp(860, 510, h))
    return np.array([k * x, h, s])

  lo, hi = (1946, 2774) if front else (2858, 3317)
  sample = [(s, h) for s in range(lo, hi, 6) for h in range(647, 840, 7)]
  ob = panel(
    "Door fabric" + suffix(k),
    outline,
    [],
    sample,
    point,
    (-k, 0, 0),
    group,
    "Card weave",
    hem=(4, 32),
  )
  woven(ob, (0, -0.95, 0.33), (0, 0.33, 0.95), 0.443)
  welting(
    "Bound edge", [point(s, h) for s, h in outline], 1.73, (-k, 0, 0), group, "Fell", loop=True
  )


def release(k):
  f = facing(k, 2098, 723, 659)
  pad("Release base", f.at(0, 0, -4.7), 175, 76, 23, 55, 9, SIDE, "Black ABS")
  pad("Release cup", f.at(0, 0, -2), 159, 63, 19, 19, 6, SIDE, "Mask")
  rim(
    "Handle bezel",
    f,
    175,
    75,
    20,
    [(0, -13), (0, -5), (2, -1), (5, 0), (7, -1), (9, -4), (12, -10)],
    SIDE,
    "Graphite",
  )
  rows = []
  for x, y, d, r in [
    (-67, 0, 0, 7),
    (-62, -8, 1, 8),
    (-51, -13, 2, 8),
    (-32, -13, 4, 8),
    (-4, -11, 7, 9),
    (11, -6, 8, 12),
    (15, 1, 6, 19),
    (20, 4, 5, 20),
    (27, 4, 2, 18),
    (31, 4, -1, 15),
  ]:
    rows.append(
      [
        f(k * x, y + v * r, d + z * 8)
        for v, z in [
          (1, -2),
          (1, -0.5),
          (0.96, 0.42),
          (0.81, 0.86),
          (0.44, 1),
          (-0.73, 1),
          (-0.91, 0.7),
          (-1, 0.22),
          (-1, -0.31),
          (-0.84, -1),
          (0, -1.5),
        ]
      ]
    )
  patch("Release lever" + suffix(k), rows, f.axes[2], SIDE, "Trim edge", wrap=True, closed=True)
  pad("Lock", f.at(k * 54, 2, 6).tilted(0.19), 34, 43, 9, 18, 4, SIDE, "Black ABS")
  pad("Lock tab", f.at(k * 46, 12, 9), 4, 11, 1, 3, 0.4, SIDE, "Release")


def loudspeaker(k):
  speaker = facing(k, 1852, 463, 657)
  pad("Speaker surround", speaker, 272, 169, 44, 62, 9, SIDE, "Graphite", segments=10)
  pad("Speaker grille", speaker.at(0, 0, 2.3), 254, 154, 38, 11, 5.24, SIDE, "Grille", segments=10)
  # Staggered recess pattern inside the rounded perimeter. The real badge
  # and the aftermarket name stay out of this fictional trim.
  verts = []
  faces = []
  circle = [(1.32 * cos(j * tau / 6), 1.32 * sin(j * tau / 6)) for j in range(6)]
  for j in range(-23, 24):
    v = j * 3
    for i in range(-36, 37):
      u = (i + 0.5 * (j % 2)) * 3.45
      if max(0, abs(u) - 87) ** 2 + max(0, abs(v) - 38) ** 2 > 32**2:
        continue
      p = len(verts)
      verts.extend(speaker(u + x, v + y, 2.63) for x, y in circle)
      faces.append(tuple(range(p, p + 6)))
  mesh("Perforations" + suffix(k), verts, faces, SIDE, "Mask", smooth=False)
  tag = speaker.at(0, -54, 5.3)
  pad("Speaker plate", tag, 79, 13, 2, 5, 0.85, SIDE, "Black ABS")
  name = Paint("Speaker script", SIDE, "Ivory")
  name.text(tag.at(0, 0, 0.33), "SKYCREST", 5.23, aspect=1.38)
  name.finish()


def rest(k):
  rows = []
  for s, x, h, b in [
    (1723, 709, 623, 25),
    (1744, 680, 623, 26),
    (1783, 656, 624, 34),
    (1865, 637, 616, 39),
    (1968, 622, 613, 38),
    (2068, 621, 612, 37),
    (2190, 620, 611, 36),
    (2324, 618, 611, 35),
    (2460, 619, 613, 35),
    (2592, 623, 626, 35),
    (2662, 628, 654, 32),
    (2715, 640, 729, 32),
    (2753, 647, 799, 31),
    (2785, 670, 846, 26),
    (2799, 699, 847, 25),
  ]:
    rows.append(
      [
        (k * a, y, s)
        for a, y in [
          (max(733, x + 52), h + b),
          (max(704, x + 47), h + b),
          (x + 42, h + b),
          (x + 24, h + b - 1),
          (x + 11, h + b - 4),
          (x + 4, h + b - 10),
          (x, h + b - 21),
          (x, h - b + 26),
          (x + 2, h - b + 14),
          (x + 9, h - b + 6),
          (x + 21, h - b + 1),
          (x + 36, h - b),
          (max(701, x + 43), h - b),
          (max(731, x + 53), h - b),
        ]
      ]
    )
  patch("Armrest" + suffix(k), rows, (-k, 0, 0), SIDE, "Padded dash", wrap=True, closed=True)
  pocket = facing(k, 2319, 462, 664)
  pad("Pocket frame", pocket, 545, 155, 54, 61, 13, SIDE, "Black ABS")
  pad("Pocket liner", pocket.at(0, 0, 0.6), 520, 132, 45, 22, 8, SIDE, "Mask")
  rim(
    "Pocket lip",
    pocket,
    524,
    137,
    51,
    [(0, -13), (0, 0), (1, 4), (4, 5), (7, 4), (10, -6)],
    SIDE,
    "Padded dash",
  )
  pad("Map divider", pocket.at(k * 35, 0, 5), 10, 130, 4, 11, 1.87, SIDE, "Black ABS")
  # Forward rising grab handle on the passenger side.
  if k < 0:
    bar = []
    for s, x, h, w in [
      (1953, 672, 782, 19),
      (1962, 651, 782, 24),
      (1985, 638, 757, 23),
      (2011, 634, 716, 18),
      (2033, 632, 678, 18),
      (2057, 640, 644, 23),
      (2062, 651, 629, 32),
    ]:
      bar.append([(k * (x + u * w), h + v * w * 0.72, s + v * w * 0.55) for u, v in oval(32, 2.51)])
    patch("Grab", bar, (1, 0, 0), SIDE, "Black ABS", wrap=True, closed=True)
    facing(k, 1980, 767, 615).turn(
      "Top screw", [(13, -20), (14, -3), (13, 0), (0.11, 0.01)], SIDE, "Graphite"
    )


def arm_controls(k):
  frame = Frame((k * 652, 651, 2091 if k > 0 else 2144), v=(0, 0, -1), w=UP)
  height = 232 if k > 0 else 98
  pad("Panel bezel", frame, 52, height, 10, 24, 4, SIDE, "Baffle")
  pad("Switch panel", frame.at(0, 0, 1), 48, height - 5, 8, 11, 2, SIDE, "Graphite")
  ink = Paint("Window keys", SIDE, "Ivory")
  if k > 0:
    f = frame.at(0, 81, 4.3)
    f.turn("Mirror adjust", [(19, -5), (19, 2), (16, 3), (0.01, 3)], SIDE, "Black ABS")
    pad("Mirror toggle", f.at(0, 0, 6), 13, 11, 4, 11, 1.2, SIDE, "Trim edge")
    for i in range(4):
      ink.shape(f.at(0, 0, 3.43).rotated(pi * i / 2), [(-2, 12), (2, 12), (0, 15)])
    for i, caption in enumerate(["L   R", "LOCK"]):
      key = frame.at(0, 41 - i * 19, 5)
      pad("Lock switch", key, 36, 14, 3, 6, 1.2, SIDE, "Black ABS")
      ink.text(key.at(0, 0, 0.51), caption, 3.1)
  for t in [-20, -75] if k > 0 else [0]:
    switch = frame.at(0, t, 6)
    pad("Window socket", switch.at(0, 0, -3), 37, 51, 7, 13, 3, SIDE, "Mask")
    pad("Window rocker", switch.tilted(0.19), 26, 32, 6, 11, 2.4, SIDE, "Black ABS")
    pad("Window tab", switch.at(0, 10, 6), 26, 8, 3, 9, 1.14, SIDE, "Black ABS")
    if t == -20:
      ink.text(switch.at(0, 0, 0.65).tilted(0.19), "AUTO", 3.53)
  ink.finish()
  grip = Frame((k * 650, 652, 2363), v=(0, 0, -1), w=UP)
  pad("Grab recess", grip, 42, 176, 16, 21, 5, SIDE, "Mask")
  rim(
    "Lip",
    grip,
    45,
    181,
    17,
    [(0, -9), (0, -1), (2, 1), (5, 1), (6, -1), (8, -11)],
    SIDE,
    "Black ABS",
  )


def assemble():
  finish("Grille", (0.029, 0.031, 0.039), 0.351, 0.467)
  pile("Card weave", (0.059, 0.061, 0.079), 0.27)
  for k in SIDES:
    shut(k)
    substrate(k, True)
    substrate(k, False)
    insert(k, True)
    insert(k, False)
    release(k)
    loudspeaker(k)
    rest(k)
    arm_controls(k)
