"""Windscreen returns, rear glass landing, centre pillar and door seals."""

import numpy as np
from bonnet import skin, tail
from fittings import strip
from flank import window_h, window_x
from greenhouse import CHANNEL, edge, mirrored, reveal, side_x
from metal import patch
from stations import SIDES, UP, intervals, mix, ramp, span, suffix

PILLAR = "33 Centre posts"
SCUTTLE = "34 Scuttle"


def screen(front, q, t):
  # Zero is the foot on both screens. The backlight runs farther onto
  # the deck in the centre than at either side of the opening.
  k = mix(0.062, 1, t) if front else mix(2.912, 2, t)
  a, h, s = edge(k)
  width = a - (2 + (0.0 if front else 11) * (1 - t) ** 2)
  bend = mix(-102, -76, t) if front else mix(142, 92, t)
  curvature = mix(18, 26, t) if front else mix(19, 23, t)
  z = s + bend * (1 - q * q)
  y = h + curvature * (1 - q * q) - mix(14, 5, t)
  return np.array([q * width, y, z])


def perp(front, q, t):
  return np.cross(
    screen(front, q + 0.002, t) - screen(front, q - 0.002, t),
    screen(front, q, t + 0.003) - screen(front, q, t - 0.003),
  ) * (-1 if front else 1)


def rim(front):
  name = "Windshield" if front else "Backlight"
  us = intervals(-1, (-0.89, 11), (0.89, 55), (1, 11))
  vs = intervals(0, (0.1, 9), (0.85, 40), (1, 12))
  # Clockwise in screen space with short radiused corners, closed over the cowl.
  points = [(q, 0) for q in us[:-1]] + [(1, t) for t in vs[:-1]]
  points += [(q, 1) for q in us[:0:-1]] + [(-1, t) for t in vs[:0:-1]]
  if front:
    points = points[::-1]
  coords = [screen(front, q, t) for q, t in points]
  normals = [perp(front, q, t) for q, t in points]
  strip(
    name + " weatherstrip",
    coords,
    normals,
    [(-13, -23), (-9, -3), (-7, 2), (-4, 5), (-1, 6), (4, 5.3), (7, 3.3), (9, 0), (9, -18)],
    CHANNEL,
    "Moulding",
    loop=True,
  )
  strip(
    name + " reveal",
    coords,
    normals,
    [(-17, -37), (-19, -24), (-16, -11), (-10, -8), (9, -7), (23, -9), (26, -22)],
    CHANNEL,
    "Backing",
    loop=True,
  )


def post(t):
  # Leading shutline between the frameless front glass and fixed quarter.
  z = 2821 - 127 * t + 18 * t * (1 - t)
  h = mix(window_h(2821), 1278, t)
  return z, h


def pillar(side):
  rows = []
  for t in span(-0.021, 1.012, 39):
    z, h = post(t)
    row = []
    for d, x in (
      (-9, -41),
      (-15, -21),
      (-15, -9),
      (-13, -4),
      (-9, -1.5),
      (0, 0),
      (17, 1),
      (44, 1),
      (62, -0.5),
      (71, -2),
      (74, -5),
      (75, -14),
      (71, -41),
      (42, -53),
      (3, -53),
    ):
      s = z + d
      row.append((side * (side_x(s, h) + x), h - 1.3 * ramp(66, 75, d), s))
    rows.append(row)
  patch(
    "Centre post" + suffix(side), rows, (side, 0, 0), PILLAR, "Moulding", wrap=True, closed=True
  )
  pts = []
  for t in span(-0.008, 0.995, 35):
    s, h = post(t)
    pts.append((side * (side_x(s, h) - 0.2), h, s))
  strip(
    "Glass divider" + suffix(side),
    pts,
    (side, 0.55, 0),
    [(-4, -5), (-3, 0), (-1, 2.4), (1, 2.6), (2, 1), (2, -3)],
    PILLAR,
    "Fold",
  )


def belt_seals(side):
  for front, start, end in ((True, 1616, 2819), (False, 2823, 3328)):
    label = ("Door" if front else "Quarter") + suffix(side)
    rows = []
    for s in span(start, end, 52 if front else 28):
      x, h = window_x(s), window_h(s)
      rows.append(
        [
          ((x + dx) * side, h + dy, s)
          for dx, dy in [
            (-24, -9),
            (-6, -8),
            (-1, -2),
            (1, 2),
            (0.6, 4),
            (-3, 9),
            (-8, 13),
            (-11, 13.5),
            (-14, 12),
            (-16, 8),
            (-23, 6),
            (-25, 12),
            (-31, 12),
            (-34, 0),
          ]
        ]
      )
    patch(label + " sill seal", rows, (side, 0.7, 0), CHANNEL, "Moulding", roll=0.85, depth=3)
  ks = intervals(0.01, (0.92, 30), (1.55, 24), (1.96, 24), (2.98, 42))
  outline = []
  for k in ks:
    x, h, z = reveal(k)
    outline.append(((x + 1) * side, h - 4, z))
  strip(
    "Door surround" + suffix(side),
    outline,
    (side, 0.45, 0),
    [(-7, -3), (-5, -1), (-2, 0.1), (1, 0.1), (3, -1), (4, -4)],
    CHANNEL,
    "Fold",
  )


def cowl():
  rows = []
  for q in span(-1, 1, 84):
    a = np.asarray(skin(q, tail(abs(q)))) - [0, 12, 7]
    b = screen(True, q, 0)
    rows.append(
      [
        mix(a, b, t) - [0, d, 0]
        for t, d in [
          (0, 3),
          (0.08, 4),
          (0.13, 10),
          (0.25, 14),
          (0.7, 12),
          (0.81, 11),
          (0.94, 6),
          (1.09, 6),
        ]
      ]
    )
  patch("Scuttle panel", rows, UP, SCUTTLE, "Moulding", roll=1.1, depth=12)
  for side in SIDES:
    field = []
    for t in span(0, 1, 18):
      a = edge(t * 0.075)
      b = screen(True, mix(0.952, 1, t), 0)
      field.append([mirrored(side, mix(a, b, d) - [0, 7.4, 0]) for d in span(0, 1, 7)])
    patch("Scuttle end" + suffix(side), field, UP, SCUTTLE, "Moulding")
    rows = []
    for t in span(0, 1, 18):
      q = 0.936 + 0.064 * t
      a = np.asarray(skin(q, tail(q))) - [0, 6, 11]
      b = edge(0.134 * (1 - t)) - [0, 6, 0]
      rows.append([mirrored(side, mix(a, b, r)) for r in span(0, 1, 8)])
    patch("Bonnet heel" + suffix(side), rows, UP, SCUTTLE, "Backing", roll=0.7, depth=7)


def assemble():
  for face in (True, False):
    rim(face)
  for side in SIDES:
    belt_seals(side)
    pillar(side)
  cowl()
