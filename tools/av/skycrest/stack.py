"""Factory layout of the centre stack, before the tunnel curves into the lever."""

from math import pi, sin

from fascia import rim
from formed import Frame, pad
from instruments import pointer, surround
from letterpress import Paint
from metal import finish

RADIO = "94 Cassette deck"
AC = "93 Centre stack"
BASE = Frame((0, 671, 1963)).tilted(-0.244)


# Low enough for the driver-side wiper stalk to pass above the corner.
def three():
  ink = Paint("Centre gauges", AC, "Ivory")
  pad("Triple gauge panel", BASE.at(0, 67, -4.6), 178, 58, 6, 11, 2, AC, "Mask")
  for i, (name, labels, pos) in enumerate(
    [
      ("V", ["6", "12", "18"], 0.62),
      ("°C", ["70", "", "150"], 0.096),
      ("X100MMHG", ["-7", "0", "+7"], 0.22),
    ]
  ):
    frame = BASE.at((i - 1) * 56.8, 67)
    surround(frame, 24.9, AC)
    pivot = frame.at(7.8, -6.3, -1.58)
    for j in range(7):
      t = j / 6
      f = pivot.rotated((1.032 - 0.429 * t) * pi)
      ln = 31.7 + 1.72 * sin(t * pi)
      ink.stroke(f, [(ln, 0), (ln - (4.1 if j % 3 else 5.65), 0)], 0.71 if j % 3 else 1.21)
      if j % 3 == 0:
        place = Frame(f(ln - 10), *pivot.axes)
        ink.text(place, labels[j // 3], 3.37, bold=0.174)
    ink.text(frame.at(0 if i == 2 else -4.3, -12, -1.4), name, 2.31)
    pointer(frame.at(7.8, -6.3, 0.64), AC, 29.9, (1.032 - 0.429 * pos) * pi)
    for x in (-13, -8):
      frame.at(x, -15, -1.31).turn(
        "Seat", [(1.53, -1.4), (1.48, 0), (1, 0.2), (0.05, 0.2)], AC, "Black ABS", 12
      )
  ink.finish()


def button(at, w, h, caption, ink, g=AC, size=2.34):
  pad("Key gap", at.at(0, 0, -1.6), w + 0.45, h + 0.5, 1.9, 5, 0.8, g, "Mask")
  pad("Key", at.tilted(-0.032), w - 0.54, h - 0.51, 1.51, 5, 0.67, g, "Black ABS", segments=3)
  if caption:
    ink.text(at.at(0, 0, 0.54), caption, size, bold=0.153)


def climate():
  base = BASE.at(0, 9)
  pad("Climate", base, 177, 56, 3, 13, 1.41, AC, "Black ABS")
  pad("Recessed climate glass", base.at(0, 12, 1), 168, 25, 12.4, 10, 3.1, AC, "Dial aperture")
  ink = Paint("Climate controls", AC, "Ivory")
  vfd = Paint("Temperature", AC, "Filter green")
  for x, w, key in [(17, 12, "OFF"), (35, 21, "ECON"), (57, 21, "A/C")]:
    button(base.at(x, 12, 3.37), w, 19, key, ink)
  vfd.text(base.at(-23, 11, 1.46), "25.0", 7.2, bold=0.133)
  vfd.text(base.at(-7, 13, 1.46), "°C", 3.37)
  vfd.text(base.at(-53, 14, 1.46), "AUTO", 3.01)
  for i in range(4):
    h = 1.6 + i * 0.89
    vfd.stroke(base.at(-58 + i * 3, 6, 1.46), [(0, 0), (0, h)], 1.92)
  ink.text(base.at(45, -3.3, 0.42), "AUTO", 2.61)
  for x, key in [(-65, "FAN"), (-45, "MODE"), (-25, ""), (-5, ""), (15, "AMB"), (35, ""), (55, "")]:
    f = base.at(x, -13, 2.14)
    button(f, 19, 11.7, key, ink)
    if x in (-5, -25):
      alert = Paint("Mix", AC, "Dial red" if x == -5 else "Filter blue")
      k = 1 if x == -5 else -1
      alert.shape(f.at(0, 0, 0.5), [(0, 3 * k), (-2.9, -2.5 * k), (2.9, -2.5 * k)])
      alert.finish()
    if x == 55:
      ink.stroke(f.at(0, 0, 0.5), [(-4, -2), (-5, 2), (5, 2), (4, -2), (-4, -2)], 0.37)
      for dx in (-2, 0, 2):
        ink.stroke(f.at(dx, 0, 0.5), [(0, -1), (-0.4, 0), (0, 1)], 0.45)
    elif x == 35:
      ink.stroke(
        f.at(0, 0, 0.5), [(-4, -1), (4, -1), (3, 1), (1, 2), (-1, 2), (-3, 1), (-4, -1)], 0.41
      )
  ink.finish()
  vfd.finish()


def deck():
  # MM10: cassette mouth in the top row and the volume knob on the right.
  deck = BASE.at(0, -45)
  pad("Chassis", deck, 177, 49, 4.1, 32, 1.2, RADIO, "Graphite")
  pad("Tape slot", deck.at(-8, 13, 0.91), 93, 17, 2.3, 10, 1, RADIO, "Dial aperture")
  pad("Flap", deck.at(-8, 13, 1.33), 88, 14, 1.8, 8, 0.74, RADIO, "Black ABS")
  ink = Paint("Audio printing", RADIO, "Ivory")
  for x, key in [(-60, "PLAY"), (44, "UP")]:
    button(deck.at(x, 13, 3.7), 13, 18, key, ink, RADIO, 2.07)
  ink.text(deck.at(-9, 12, 1.57), "STEREO CASSETTE", 2.37)
  for row, keys in enumerate([["REW", "FF", "STOP", "AM"], ["FM", "1-2", "3-4", "5-6"]]):
    for i, key in enumerate(keys):
      button(deck.at(-45 + 20.8 * i, -2.7 - row * 12.3, 3.14), 20.31, 10.6, key, ink, RADIO)
  for x, y, r in [(68, 10, 10.4), (56, -13, 4.4), (77, -13, 4.4)]:
    pin = deck.at(x, y)
    pin.turn(
      "Rotary",
      [
        (r + 0.4, -4),
        (r + 0.4, 1),
        (r, 4),
        (r - 0.43, 8),
        (r - 1.04, 8.7),
        (r * 0.32, 8.7),
        (0.1, 8.73),
      ],
      RADIO,
      "Black ABS",
    )
    ink.stroke(pin.at(0, 0, 8.91), [(-0.51 * r, 0.46 * r), (-0.67 * r, 0.65 * r)], 0.63)
  ink.text(deck.at(-68, -16, 0.49), "FM AM", 3.18)
  ink.text(deck.at(67, -21, 0.51), "BAL   FAD", 2.09)
  ink.finish()


def ashtray():
  frame = BASE.at(0, -123)
  pad("Lower aperture", frame.at(0, 0, -1), 184, 69, 7, 18, 3, AC, "Mask")
  pad("Lid", frame.at(25, 0, 2), 128, 63, 4, 9, 1.83, AC, "Black ABS")
  pad("Finger recess", frame.at(25, 16, 3.5), 117, 16, 6, 11, 2.17, AC, "Baffle")
  pad("Grip", frame.at(25, 21, 7), 111, 6.6, 2.7, 11, 1.13, AC, "Graphite")
  base = frame.at(-65, 0, 2)
  pad("Socket surround", base, 48, 63, 4, 9, 1.68, AC, "Black ABS")
  base.turn(
    "Lighter recess", [(22, -8), (22, 1.2), (20, 2.4), (19, 2.5), (18, 0), (8, 0)], AC, "Mask"
  )
  base.turn("Socket", [(16, -5), (16, 3.9), (15.2, 4.2), (14.2, 4.2), (13.4, 2)], AC, "Zinc spray")
  base.turn("Lighter", [(12, -2), (13, 7), (12.5, 9.3), (10, 10), (0.1, 10)], AC, "Graphite")
  ink = Paint("Lighter symbol", AC, "Ivory")
  ink.stroke(base.at(0, 0, 10.31), [(-6, -2), (4, -2), (4, 0), (-6, 0), (-6, -2)], 0.65)
  ink.stroke(base.at(0, 0, 10.31), [(5, -2), (5, 1), (3, 3), (4, 5)], 0.79)
  ink.finish()


def assemble():
  finish("Filter green", (0.09, 0.384, 0.293), 0.18, 0.336)
  finish("Filter blue", (0.027, 0.274, 0.566), 0.035, 0.414)
  finish("Satin console", (0.021, 0.023, 0.027), 0.086, 0.325)
  pad("Stack shell", BASE.at(0, -35, -18), 238, 329, 24, 231, 10, AC, "Black ABS")
  pad("Blackout", BASE.at(0, -26, -7), 214, 298, 13, 43, 5, AC, "Mask")
  rim(
    "Radio surround",
    BASE.at(0, 12, 9.3),
    221,
    214,
    21,
    [
      (0, -71),
      (0, -11),
      (1, -7),
      (4, -3),
      (9, -0.6),
      (12, 0),
      (15, -0.29),
      (18, -1.62),
      (20, -5),
      (20.5, -10),
      (20.5, -27),
    ],
    AC,
    "Satin console",
  )
  rim(
    "Shut line",
    BASE.at(0, -123, 7.6),
    216,
    88,
    18,
    [(0, -32), (0, -11), (0.9, -7), (4, -2), (8, -1), (12, -1), (15, -1.8), (16, -4), (16, -20)],
    AC,
    "Satin console",
  )
  three()
  climate()
  deck()
  ashtray()
