"""Deep instrument cowl, curved switch cheeks and recessed liquid crystal clock."""

from math import cos, pi, sin

import numpy as np
from formed import Frame, pad, welting
from instruments import DIAL
from letterpress import Paint
from metal import patch
from stations import SIDES, span, suffix

HOOD = "88 Instrument cowl"
SWITCH = "89 Dash switches"


def arch(t, width, rise, depth):
  s, c = sin(t * pi / 2), cos(t * pi / 2)
  return DIAL(
    width * s * (1 + 0.19 * c * c), -56 + rise * c * (1 + 0.262 * s * s), depth - 21 * s * s
  )


def visor():
  ts = span(-1, 1, 96)
  # A nested return from behind the frame to the driver's side of the lip.
  # The soft vinyl wrapping uses a separate, slightly proud outer radius.
  for name, material, profile in [
    (
      "Inner reveal",
      "Mask",
      [
        (192, 117, -34),
        (188, 116, -4),
        (189, 118, 0),
        (192, 122, 3),
        (198, 130, 17),
        (201, 136, 48),
        (204, 139, 68),
        (206, 140, 75),
        (209, 143, 77),
        (210, 145, 78),
      ],
    ),
    (
      "Peak",
      "Black ABS",
      [
        (209, 143, 76),
        (209, 145, 78.1),
        (211, 148, 79),
        (214, 151, 78),
        (216, 152, 76),
        (220, 154, 70),
        (222, 158, 51),
        (228, 164, 31),
        (233, 165, 21),
        (235, 165, 17),
      ],
    ),
    (
      "Dashtop",
      "Padded dash",
      [
        (234, 165, 19),
        (238, 166, 17),
        (241, 167, 12),
        (245, 167, 5),
        (248, 166, -7),
        (250, 158, -49),
        (255, 148, -97),
        (259, 122, -151),
        (263, 91, -218),
        (266, 60, -290),
      ],
    ),
  ]:
    direction = (
      DIAL.axes[2] if name == "Peak" else DIAL.axes[1] * (-1 if name == "Inner reveal" else 1)
    )
    patch(name, [[arch(t, *p) for t in ts] for p in profile], direction, HOOD, material)
  welting(
    "Cap edge",
    [arch(t, 235, 165, 17) for t in ts],
    1.26,
    DIAL.axes[2],
    HOOD,
    "Weather seal",
    sides=8,
  )
  # Narrow return below the dial card and the recess for the column below it.
  pad("Dial shelf", DIAL.at(0, -56, 43), 421, 11, 4, 88, 1.71, HOOD, "Mask")
  pad("Under panel", DIAL.at(0, -102, 29), 423, 92, 18, 107, 6.7, HOOD, "Black ABS")
  pad("Ankle cushion", DIAL.at(0, -169, 6), 422, 94, 31, 122, 11, HOOD, "Padded dash")


def switch_plane(t):
  point = arch(t, 223.2, 156.8, 61.4)
  tangent = arch(t + 0.002, 222.3, 156, 58.7) - arch(t - 0.002, 222.3, 156, 58.7)
  tangent /= np.linalg.norm(tangent)
  up = np.cross(DIAL.axes[2], tangent)
  return Frame(point, tangent, up, DIAL.axes[2])


def controls():
  ink = Paint("Wheel switches", SWITCH, "Ivory")
  alert = Paint("Warning", SWITCH, "Dial red")
  for side in SIDES:
    # The lamp and wash switches in MM10 flank the arc, standing tangentially.
    band = []
    for t in span(0.482, 0.806, 34):
      frame = switch_plane(side * t)
      strip = []
      for x, z in [
        (-22, -44),
        (-21, -14),
        (-19, -6),
        (-17, -1),
        (-12, 0),
        (10, 0),
        (14, -0.4),
        (17, -1.8),
        (20, -5),
        (23, -12),
        (26, -22),
        (26, -42),
        (22, -56),
      ]:
        strip.append(frame(0, x, z))
      band.append(strip)
    patch(
      "Switch cheek" + suffix(side), band, DIAL.axes[2], SWITCH, "Black ABS", wrap=True, closed=True
    )
    for i, t in enumerate([0.571, 0.638, 0.705]):
      face = switch_plane(side * t)
      pad("Rocker seat" + suffix(side), face.at(0, 0, 0.3), 23.2, 28, 4, 8, 1.8, SWITCH, "Baffle")
      cap = face.at(0, 0, 2.8).tilted(-0.088)
      pad("Push switch" + suffix(side), cap, 21.1, 25, 4, 8, 1.83, SWITCH, "Black ABS")
      label = cap.at(0, 0, 0.35)
      if side < 0:
        if i == 0:
          alert.stroke(label, [(-5, -4), (0, 5), (5, -4), (-5, -4)], 1.01)
        else:
          ink.text(label.at(0, -5), "TUNE", 2.32, bold=0.131)
          pad("Seek key", label.at(0, 5, 5), 18, 5, 2, 7, 0.87, SWITCH, "Trim edge")
      elif i == 0:
        ink.stroke(label, [(-6, -4), (-4, 4), (4, 4), (6, -4), (-6, -4)], 0.79)
        for x in (-2, 0, 2):
          ink.stroke(label.at(x), [(0, -2), (0.5, 0.3), (0, 2)], 0.61)
      else:
        ink.ring(label.at(-1, 0), 3.9, 0.83, -pi / 2, pi / 2)
        ink.stroke(label, [(-1, -4), (-1, 4)], 0.9)
        for y in (-2.3, 0, 2.3):
          ink.stroke(label, [(-7, y - 1.4), (-2, y)], 0.88)
  ink.finish()
  alert.finish()


def clock():
  frame = DIAL.at(-141, -87, 33)
  pad("Clock bezel", frame, 114, 38, 7, 25, 3, HOOD, "Graphite")
  pad("Clock panel", frame.at(0, 0, 0.9), 105, 30, 6, 5, 1.56, HOOD, "Dial aperture")
  lens = Paint("Clock print", HOOD, "Ivory")
  for i, label in enumerate(["H", "M", "RESET"]):
    key = frame.at(-19 + i * 28, -3, 2)
    pad("Clock button", key, 6, 5, 1.7, 3, 0.68, HOOD, "Baffle")
    lens.text(key.at(0, -6), label, 2.6)
  lens.finish()


def assemble():
  visor()
  controls()
  clock()
