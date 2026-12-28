"""Plain moulded tyre-size marks and wear pointers. No artwork, brand or copied type."""

from itertools import pairwise
from math import ceil, pi, tau

import numpy as np
from metal import connect, mesh, normalized
from tyres import wall
from wheel_frame import RUBBER, polar, wheel_point

# Each pair is a pen position in tenths of the cap height.
STROKES = {
  "0": ("39 69 88 81 70 30 11 18 39",),
  "1": ("16 49 40", "10 70"),
  "2": ("17 28 39 69 88 87 86 11 10 90",),
  "5": ("89 19 15 65 84 81 70 20 11",),
  "6": ("88 69 49 28 16 12 30 60 82 84 75 55 15",),
  "/": ("00 89",),
  "R": ("10 19 69 88 86 65 15", "45 80"),
  "A": ("00 39 59 90", "22 72"),
  "D": ("10 19 59 78 86 83 71 50 10",),
  "I": ("10 80", "49 40", "19 89"),
  "L": ("19 10 80",),
  "T": ("09 89", "49 40"),
  "U": ("19 12 20 70 82 89",),
  "B": ("10 19 69 88 76 55 15", "55 74 83 82 70 10"),
  "E": ("89 19 10 80", "15 65"),
  "S": ("88 69 29 18 17 26 74 83 82 70 30 11",),
  " ": (),
}


class Marks:
  def __init__(self):
    self.points = []
    self.faces = []

  def strip(self, angle, radius, coords, width, relief):
    points = []
    for a, b in pairwise(np.asarray(coords, dtype=float)):
      count = max(1, ceil(np.linalg.norm(b - a) / 3.6))
      points.extend(np.linspace(a, b, count, endpoint=False))
    closed = coords[0] == coords[-1]
    if not closed:
      points.append(coords[-1])
    p = np.array(points)
    along = normalized(np.roll(p, -1, axis=0) - p)
    left = np.stack([-along[:, 1], along[:, 0]], axis=1)
    before = np.roll(left, 1, axis=0)
    if not closed:
      before[0] = left[0]
      left[-1] = left[-2]
    cross = normalized(before + left)
    cross /= np.maximum(0.57, (left * cross).sum(axis=1, keepdims=True))
    sections = []
    for q, n in zip(p, cross):
      section = []
      for u, t in (
        (-0.6, -0.42),
        (-0.53, 0.4),
        (-0.29, 0.9),
        (0.23, 1),
        (0.52, 0.44),
        (0.61, -0.38),
      ):
        a, b = q + u * width * n
        r = radius + b
        section.append(len(self.points))
        self.points.append(wheel_point(wall(r) + relief * t, *polar(r, angle - a / radius)))
      if sections:
        self.faces.extend(connect(section, sections[-1], loop=False))
      sections.append(section)
    if closed:
      self.faces.extend(connect(sections[0], sections[-1], loop=False))
    else:
      self.faces.extend([sections[0], sections[-1][::-1]])

  def text(self, label, angle, h, scale):
    width = 11.9
    half = (len(label) - 1) * width / 2 + 4.5
    for i, glyph in enumerate(label):
      for line in STROKES[glyph]:
        p = []
        for xy in line.split():
          x, y = map(int, xy)
          p.append(((x + i * width - half + 0.13 * y) * scale, (y - 4.5) * scale))
        self.strip(angle, h, p, 1.53 * scale, min(0.49, 0.38 * scale))

  def build(self):
    self.text("225/50 R16", -0.14, 262.4, 1.62)
    self.text("RADIAL", pi - 0.07, 262, 1.96)
    self.text("TUBELESS", pi / 2, 255.4, 0.93)
    self.text("225/50 R16", -pi / 2 + 0.13, 255.4, 0.91)
    for centre in (0.62, -0.85, 2.31, -2.49):
      for i in range(35):
        x = i * 1.61
        height = 4.2 + (i % 6) * 0.58 + (10 if 12 < i < 21 else 0.078 * i)
        self.strip(centre, 271, [(x - 3, 6), (x, 6 - height)], 0.68, 0.276)
    for i in range(6):
      a = tau * i / 6
      self.strip(a, 289.4, [(-4.3, -2.7), (4.3, -2.7), (0, 2.15), (-4.3, -2.7)], 1.15, 0.37)
      for j in range(1, 10):
        b = a + tau * j / 60
        self.strip(b, 289.3, [(-7, 2.45), (6, 2.45), (7, -1.13)], 1.04, 0.269)
    mesh("Size and mould ridges", self.points, self.faces, RUBBER, "Emboss")
