"""Six recessed instruments, in physical millimetres at the game's DialMount."""

from math import pi

from finishes import grain
from formed import Frame, pad
from letterpress import Paint
from metal import finish
from stations import SIDES
from trimmed import panel, softened, trace

CLUSTER = "87 Instruments"
DIAL = Frame((343, 865, 1919.5)).tilted(-0.19)
SPEED = -60
TACH = 60
START = -0.804 * pi
SWEEP = 1.392 * pi


def finishes():
  grain(finish("Mask", (0.006, 0.007, 0.008), 0, 0.423), 1234, 19, 0.061)
  grain(finish("Instrument", (0.043, 0.047, 0.053), 0.074, 0.46), 1881, 8, 0.051)
  finish("Ivory", (0.73, 0.784, 0.71), 0, 0.511)
  finish("Dial red", (0.718, 0.062, 0.024), 0, 0.429)
  finish("Needle", (0.816, 0.026, 0.006), 0.037, 0.398)
  finish("Dial aperture", (0.0042, 0.0045, 0.0041), 0, 0.377)


def surround(at, r, group=CLUSTER):
  # The face sits behind both the needle and the lip of the bezel.
  at.turn(
    "Recess",
    [
      (r + 2.2, -9),
      (r + 2.9, -2),
      (r + 2.51, 1.69),
      (r + 1.8, 2.47),
      (r + 0.57, 2.71),
      (r, 2.2),
      (r - 0.59, 0.6),
      (r - 0.97, -6),
    ],
    group,
    "Mask",
    68,
  )
  at.turn(
    "Dial card", [(r + 0.29, -6), (r + 0.29, -2), (r - 2, -2), (0.012, -2)], group, "Instrument", 76
  )


def pointer(at, group, r, angle, surface="Needle"):
  pivot = at.rotated(angle)
  outline = [
    (-r * 0.174, -r * 0.038),
    (r * 0.94, -r * 0.0108),
    (r * 0.94, r * 0.0108),
    (-r * 0.174, r * 0.038),
  ]
  blade = panel("Sweep", outline, [], [], pivot, pivot.axes[2], group, surface, hem=(0.14, 1.25))
  at.turn(
    "Needle pin",
    [(0.128 * r, -2.41), (0.136 * r, 2.37), (0.113 * r, 3.8), (0.092 * r, 4), (0.02, 4.24)],
    group,
    "Mask",
    36,
  )
  return blade


def major(speed):
  cx = SPEED if speed else TACH
  base = DIAL.at(cx, 0, 0)
  ink = Paint("Screen print", CLUSTER, "Ivory")
  red = Paint("Limit band", CLUSTER, "Dial red")
  surround(base, 47.3)
  card = base.at(0, 0, -1.63)
  count = 8 if speed else 9
  for i in range(5 * count + 1):
    t = i / (5 * count)
    radial = card.rotated(START - t * SWEEP)
    paint = ink if speed or t < 0.84 else red
    minor = bool(i % 5)
    paint.stroke(radial, [(44.9, 0), (41.6 if minor else 39.1, 0)], 0.68 if minor else 1.63)
    if not minor:
      label = str(i * 8 if speed else i // 5)
      ink.text(Frame(radial(34.8, 0, 0), *card.axes), label, 4.42 if speed else 5.13, bold=0.163)
  if not speed:
    red.ring(card, 45.09, 1.53, START - SWEEP, START - 0.84 * SWEEP)
  ink.text(card.at(0, 15), "KM/H" if speed else "X1000 R/MIN", 3.1)
  # The mileage apertures take live gameplay numbers in place of a fixed
  # photographed odometer. The black backing is just behind the live plane.
  pad(
    "Counter recess",
    base.at(0, -24.6, -0.51),
    42.5 if speed else 46.4,
    17.8,
    2.7,
    3,
    0.7,
    CLUSTER,
    "Dial aperture",
  )
  ink.finish()
  red.finish()
  blade = pointer(base.at(0, 0, 1.53), CLUSTER, 46, START - SWEEP * (0 if speed else 850 / 9000))
  blade.name = "RoadSpeed" if speed else "EngineSpeed"


def secondary(
  name, base, labels, position, group, *, radius=20, arc=(0.94 * pi, 0.4 * pi), caption=""
):
  surround(base, radius, group)
  card = base.at(0, 0, -1.58)
  lettering = Paint(name + " markings", group, "Ivory")
  left, right = arc
  count = (len(labels) - 1) * 3
  for i in range(count + 1):
    radial = card.rotated(left + i / count * (right - left))
    edge = radius * 0.914
    lettering.stroke(
      radial, [(edge, 0), (edge - (1.5 if i % 3 else 3.7), 0)], 0.5 if i % 3 else 0.95
    )
    if i % 3 == 0:
      pos = Frame(radial(radius * 0.605, 0), *card.axes)
      lettering.text(pos, labels[i // 3], 2.69, bold=0.16)
  if caption:
    lettering.text(card.at(0, -radius * 0.433), caption, 2.21, bold=0.145)
  lettering.finish()
  pointer(base.at(0, 0, 0.57), group, radius * 0.984, left + position * (right - left))


def cluster():
  ink = Paint("Instrument legends", CLUSTER, "Ivory")
  rear = DIAL.at(0, 0, -5.3)
  corners = softened(
    [
      (-205, -54),
      (205, -54),
      (197, -4),
      (161, 43),
      (101, 62),
      (0, 69),
      (-101, 62),
      (-161, 43),
      (-197, -4),
    ],
    [10, 10, 20, 26, 29, 44, 26, 20, 20],
    9,
  )
  panel(
    "Cluster mask", trace(corners, 8), [], [], rear, rear.axes[2], CLUSTER, "Baffle", hem=(0.84, 9)
  )
  for speed in (True, False):
    major(speed)
  pad("Shift indicator", DIAL.at(0, -1, -0.78), 18, 29, 3, 6, 1.26, CLUSTER, "Dial aperture")
  ink.text(DIAL.at(0, 20, -4.8), "GEAR", 3.37)
  ink.finish()
  for name, x, y, labels, fraction, caption in [
    ("Fuel", -151, -28.2, ["E", "1/2", "F"], 0.26, "FUEL"),
    ("Torque", -129.5, 5.9, ["0", "10", "50"], 0, "FRONT"),
    ("Pressure", 129.5, 5.9, ["0", "4", "8"], 0.23, "OIL"),
    ("Water", 151, -28.2, ["C", "", "H"], 0.46, "TEMP"),
  ]:
    secondary(
      name,
      DIAL.at(x, y),
      labels,
      fraction,
      CLUSTER,
      radius=16.3 if y > 0 else 17.3,
      arc=(pi * 1.12, pi * 0.43),
      caption=caption,
    )
  for side in SIDES:
    for v in (-22, -36):
      pad("Check lamp", DIAL.at(side * 119, v, -4.1), 18.5, 10, 4, 2, 0.8, CLUSTER, "Dial aperture")


def assemble():
  finishes()
  cluster()
