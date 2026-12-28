"""Three-spoke wrapped wheel with a dished hub at the existing steering axis."""

from math import cos, pi, sin, tau

import numpy as np
from contour import blend, casting
from finishes import grain
from formed import Frame, welting
from insignia import relief
from metal import finish
from stations import SIDES, SPEC, span
from textiles import running_stitch

WHEEL = "86 Handwheel"
BASE = Frame((343, 834, 2066.5)).tilted(-0.285)
R = SPEC["rim"] * 1000


def grip(x, y):
  vertical = np.exp(-(((y - 47) / 36) ** 2))
  a = abs(x) / R
  bias = vertical * np.clip((a - 0.641) * 3, 0, 1)
  return 14.35 + 3.15 * bias, 16.6 + 2.13 * bias, 1.95 * bias


def envelope(x, y, z):
  rx, rz, shift = grip(x, y)
  r = np.hypot(x, y)
  torus = np.sqrt(((r - R + shift) / rx) ** 2 + (z / rz) ** 2) * 15 - 15
  # There is a shallow dish inside the rim, a gentle crown above the horn,
  # and a much narrower return along the bottom spoke.
  u = np.abs(x)
  t = np.clip(u / R, 0, 1)
  b = np.clip(-y / R, 0, 1)
  lateral = np.exp(-((u / 51) ** 2))
  centre = 2.6 + 9.4 * np.sin(pi * t) - 3 * t
  width = 16.6 + 32.9 * lateral
  depth = -26.6 + 25.4 * t * t
  thickness = 14.4 + 12.1 * lateral

  def section(p, q, a, b):
    return ((abs(p / a) ** 2.64 + abs(q / b) ** 2.64) ** (1 / 2.64) - 1) * 16

  side = section(y - centre, z - depth, width, thickness)
  side = np.maximum(side, u - 171)
  lower = section(x, z + 27 - 26 * b * b, 14.7 + 2 * b, 15.1 + 2 * b)
  lower = np.maximum(lower, np.maximum(y + 10, -y - 172))
  # Rounded triangular horn surround flaring smoothly into all three arms.
  boss = np.sqrt((x / 52) ** 2 + ((y + 1) / 52) ** 2 + ((z + 26.5) / 28) ** 2) * 33 - 33
  arms = blend(blend(side, boss, 10.5), lower, 16.5)
  return blend(torus, arms, 14.9)


def seam():
  for a, b in [
    (0.118, pi - 0.118),
    (pi + 0.106, pi * 1.5 - 0.106),
    (pi * 1.5 + 0.106, tau - 0.106),
  ]:
    points = []
    normals = []
    for t in span(a, b, round((b - a) * 65)):
      u, v = cos(t), sin(t)
      r = R - 15
      for _ in range(5):
        rx, _, d = grip(u * r, v * r)
        r = R - d - rx + 0.12
      points.append(BASE(u * r, v * r, 0))
      normals.append(BASE.direction(-u, -v, 0))
    welting("Inner seam", points, 0.79, normals, WHEEL, "Fell", sides=7)
    for sign in SIDES:
      running_stitch(
        "Inner stitching",
        np.array(points) + BASE.axes[2] * sign * 1.95,
        normals,
        WHEEL,
        "Leather thread",
        pitch=4.38,
        radius=0.455,
      )
  # Seams at the hand-stitched junctions stay with the spinning shell.
  for side in SIDES:
    x = side * 83
    pts = []
    for t in span(0.054, pi - 0.054, 41):
      u, v = cos(t), sin(t)
      y = 10.7 + 18.78 * np.sign(u) * abs(u) ** 0.757
      z = -21.08 + 15.33 * v**0.757
      pts.append(BASE(x, y, z))
    welting("Spoke join", pts, 0.46, BASE.axes[2], WHEEL, "Fell", sides=7)


def horn():
  horn = BASE.at(0, -2.5, 0)
  horn.turn(
    "Horn collar",
    [
      (28, -13),
      (31, -10),
      (32, -7),
      (32, -1),
      (31, 1.4),
      (30, 2.25),
      (28.8, 2.4),
      (27.7, 1.78),
      (27, 0.6),
      (26, -4),
    ],
    WHEEL,
    "Horn surround",
    72,
  )
  horn.turn(
    "Press pad",
    [
      (26, -6),
      (26.4, 0.44),
      (26, 1.2),
      (25.4, 2.3),
      (24, 3),
      (22.6, 3.3),
      (16, 3.99),
      (9, 4.6),
      (0.05, 4.77),
    ],
    WHEEL,
    "Wheel hide",
    80,
  )
  for sign in SIDES:

    def mark(x, y, d):
      return horn(x, y, d + 4.74 - 0.00204 * (x * x + y * y))

    outline = (
      [(-14, 4.1), (-4, 9), (12, 4.4), (2, 5), (-5, 6.5), (-13, -1.3)]
      if sign < 0
      else [(-8, -4), (11, 3), (12, -1.5), (-7, -7)]
    )
    relief("Pressed peak", mark, outline, 0.4, "Horn surround", 0.17, WHEEL)
  BASE.turn(
    "Wheel boss",
    [(47, -82), (50, -72), (50, -52), (49, -42), (43, -31), (41, -30), (5, -30)],
    WHEEL,
    "Black ABS",
    68,
  )


def assemble():
  hide = grain(
    finish("Wheel hide", (0.0113, 0.012, 0.0142), 0.008, 0.368, 0.031), 1201, 49, 0.104, 3.7
  )
  hide.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.253
  centre = grain(finish("Horn surround", (0.0122, 0.013, 0.0147), 0, 0.387), 1373, 32, 0.081, 3.1)
  centre.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.19
  finish("Leather thread", (0.021, 0.022, 0.024), 0, 0.67)
  casting(
    "Three spokes", BASE, envelope, [(-201, 201), (-201, 201), (-64, 29)], 1.76, WHEEL, "Wheel hide"
  )
  seam()
  horn()
