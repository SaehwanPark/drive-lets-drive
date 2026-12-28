"""Single-colour printing for faceplates and switches, made of fine polygon strokes."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np
from insignia import LETTERS
from metal import mesh
from stations import span

PRINT = {
  **LETTERS,
  "4": ("70 79 13 93",),
  "7": ("09 89 30",),
  "8": ("29 69 87 76 24 11 20 70 81 74 16 17 29",),
  "9": ("14 74 86 87 69 39 17 14", "86 81 70 30 11"),
  "F": ("89 19 10", "15 65"),
  "H": ("10 19", "80 89", "15 85"),
  "J": ("39 89 82 60 30 12",),
  "M": ("10 19 44 89 80",),
  "N": ("10 19 80 89",),
  "O": ("19 69 88 81 70 20 11 18 19",),
  "P": ("10 19 69 87 65 15",),
  "Q": ("39 69 88 81 70 30 11 18 39", "43 90"),
  "V": ("09 40 50 99",),
  "W": ("09 20 45 70 99",),
  "X": ("09 90", "00 99"),
  "Z": ("19 89 10 80",),
  "+": ("15 85", "42 48"),
  ".": ("40 41",),
  ":": ("42 43", "46 47"),
  "·": ("44 45",),
  "°": ("47 58 49 38 47",),
}


class Paint:
  def __init__(self, name, group, material):
    self.name, self.group, self.material = name, group, material
    self.vertices = []
    self.faces = []

  def stroke(self, frame, points, width):
    p = np.array(points, float)
    for a, b in pairwise(p):
      x, y = b - a
      length = np.hypot(x, y)
      if length < 0.00001:
        continue
      offset = np.array((y, -x)) * 0.5 * width / length
      tangent = (b - a) * 0.09 * width / length
      self.shape(
        frame,
        [a - tangent + offset, b + tangent + offset, b + tangent - offset, a - tangent - offset],
      )

  def shape(self, frame, points):
    index = len(self.vertices)
    q = np.array(points)
    delta = np.roll(q, -1, axis=0)
    if np.sum(q[:, 0] * delta[:, 1] - q[:, 1] * delta[:, 0]) * np.linalg.det(frame.axes) < 0:
      q = q[::-1]
    self.vertices.extend(frame(x, y, 0) for x, y in q)
    self.faces.append(tuple(range(index, index + len(q))))

  def ring(self, frame, r, width, start=0, stop=2 * pi):
    self.stroke(
      frame,
      [
        (r * cos(t), r * sin(t)) for t in span(start, stop, max(8, round(r * (stop - start) / 1.3)))
      ],
      width,
    )

  def text(self, frame, word, height, *, bold=0.123, aspect=0.893):
    pitch = height * aspect
    for i, glyph in enumerate(word):
      for segment in PRINT[glyph]:
        points = []
        for point in segment.split():
          x, y = map(int, point)
          points.append(
            (pitch * (i + 0.5 - len(word) * 0.5 + (x - 4.5) / 12), height * (y - 4.5) / 9)
          )
        self.stroke(frame, points, bold * height)

  def finish(self):
    if self.vertices:
      return mesh(self.name, self.vertices, self.faces, self.group, self.material, smooth=False)
