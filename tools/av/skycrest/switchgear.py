"""Steering column shroud, transverse lamp/wiper barrels and ignition lock."""

from math import cos, sin, tau

from formed import Frame, oval, pad, welting
from handwheel import BASE
from letterpress import Paint
from metal import patch
from stations import SIDES, UP, span, suffix

COLUMN = "90 Column switchgear"


def shroud():
  rows = []
  for d, b, h, y in [
    (-229, 84, 51, -9),
    (-184, 81, 51, -10),
    (-137, 76, 48, -11),
    (-99, 67, 48, -7),
    (-92, 65, 48, -6),
    (-87, 60, 47, -4),
    (-84, 53, 45, -2),
    (-83, 48, 40, 0),
    (-82, 23, 20, 0),
  ]:
    rows.append([BASE(b * u, h * v + y, d) for u, v in oval(52, 3.73)])
  patch("Column covers", rows, -BASE.axes[0], COLUMN, "Black ABS", wrap=True, closed=True)
  BASE.turn(
    "Column seal",
    [(49, -93), (52, -86), (52, -84.1), (51, -83.5), (44, -83), (41, -78)],
    COLUMN,
    "Weather seal",
    64,
  )
  # The lock sits in the fixed surround and stays put with the rotating rim.
  lock = BASE.at(96, -51, -98)
  pad("Ignition plinth", lock.at(0, -3, -11), 62, 72, 25, 49, 11, COLUMN, "Graphite")
  for name, surface, profile in [
    ("Key bezel", "Baffle", [(25, -37), (26, -12), (26, -8), (23, -5), (17, -5)]),
    (
      "Lock face",
      "Zinc spray",
      [(18, -8), (19, -4), (18, -2), (16, -1), (13, -1), (12, -2), (9, -2)],
    ),
    ("Barrel", "Bright nickel", [(11, -7), (12, -2), (11, -0.5), (0.1, -0.5)]),
  ]:
    lock.turn(name, profile, COLUMN, surface, 44)
  pad("Ignition blade", lock.at(0, 0, 2).rotated(-0.61), 4, 13, 1, 6, 0.4, COLUMN, "Grained steel")
  pad("Key head", lock.at(0, 0, 26).rotated(-0.61), 8, 30, 3, 24, 1.1, COLUMN, "Baffle")
  ring = lock.at(0, -24, 21)
  welting(
    "Key ring",
    [ring(3 * cos(t), 15 * sin(t), 14.8 * cos(t)) for t in span(0, tau, 36)[:-1]],
    1.09,
    ring.axes[0],
    COLUMN,
    "Bright nickel",
    loop=True,
  )


def barrel(side, ink):
  # The two separate stalks emerge just below the switch banks on the fascia.
  frame = Frame((343 + side * 184, 833, 1987), (0, 0, -side), UP, (side, 0, 0))
  end = suffix(side)
  pad("Column switch mount" + end, frame.at(0, -6, 13), 72, 50, 19, 50, 7, COLUMN, "Black ABS")
  for name, material, profile in [
    ("Barrel base", "Baffle", [(20, -9), (21, 7), (20.3, 15), (17.8, 16), (15, 17)]),
    ("Tube", "Black ABS", [(14, 11), (15.7, 17), (15.7, 44), (15.1, 45), (14, 46)]),
    ("Ring", "Graphite", [(15, 44), (16.6, 46), (16.6, 55), (15.4, 57), (14, 58)]),
    (
      "End cap",
      "Black ABS",
      [(14, 56), (16.2, 57), (17.8, 64), (17.6, 74), (16.7, 76), (12, 77), (0.1, 77.5)],
    ),
    ("Press", "Graphite", [(11, 76), (10, 79), (8, 80), (0.2, 80)]),
  ]:
    frame.turn(name + end, profile, COLUMN, material)
  for i in range(38):
    a = tau * i / 38
    welting(
      "Switch grip" + end,
      [frame(16.5 * cos(a), 16.5 * sin(a), d) for d in (46, 54)],
      0.38,
      frame.direction(cos(a), sin(a), 0),
      COLUMN,
      "Black ABS",
      sides=5,
    )

  def legend(radius, offset, draw):
    start = len(ink.vertices)
    draw(Frame((offset, 0, 0)))
    for index in range(start, len(ink.vertices)):
      u, v, _ = ink.vertices[index]
      a = v / radius
      ink.vertices[index] = frame(-side * radius * cos(a), radius * sin(a), 29 + side * u)

  if side < 0:

    def wipe(face):
      for y, name in [(6, "MIST"), (1, "OFF"), (-4, "INT")]:
        ink.text(face.at(0, y), name, 2.74, bold=0.157)
      ink.stroke(face.at(1, -8), [(-5, 1), (0, -3), (5, 1), (-5, 1)], 0.68)

    legend(16.03, 0, wipe)
    legend(17.13, -24, lambda f: ink.stroke(f, [(0, 2), (6, 2), (4, 4)], 1))
  else:
    legend(16.03, 0, lambda f: ink.text(f, "OFF", 3.24, bold=0.14))

    def light(face):
      ink.ring(face, 3.51, 0.85)
      for k in range(8):
        ink.stroke(face.rotated(tau * k / 8), [(4.3, 0), (5.9, 0)], 0.62)

    legend(17.13, 21.6, light)


def assemble():
  shroud()
  ink = Paint("Stalk legends", COLUMN, "Ivory")
  for side in SIDES:
    barrel(side, ink)
  ink.finish()
