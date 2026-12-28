"""Original Skycrest rising-peak motif and lettering. No third-party marks."""

import numpy as np
from bonnet import edge_width, skin
from deck import surface
from flank import outer
from metal import finish, normalized
from mould import STROKES
from stations import SIDES, suffix
from tail import lens_depth
from trimmed import panel, softened, trace
from wheel_frame import HUB, wheel_point

TRIM = "73 Skycrest trim"
LETTERS = {
  **STROKES,
  "C": ("87 69 29 17 12 30 60 82",),
  "G": ("87 69 29 17 12 30 70 81 84 54",),
  "3": ("19 79 88 86 64 34", "64 83 81 70 10"),
  "K": ("19 10", "89 14", "45 80"),
  "Y": ("09 45 89", "45 40"),
  "-": ("15 75",),
}


def relief(name, point, outline, height, material, bevel, collection=TRIM):
  towards = np.array(point(0, 0, 1)) - point(0, 0, 0)
  panel(
    name,
    trace(outline, 5),
    [],
    [],
    lambda x, h: point(x, h, height),
    towards,
    collection,
    material,
    hem=(bevel, height + 0.55),
  )


def lettering(name, text, point, width, height, weight, proud, material, italic=0.0):
  # Planar miter joins on the face, then bend the chromed cross-section
  # onto the panel. The raised edges catch grazing light above the boot trim.
  pitch = width / (len(text) - 0.22)
  for i, glyph in enumerate(text):
    for line in LETTERS[glyph]:
      path = []
      for part in line.split():
        x, h = map(int, part)
        y = (h / 9 - 0.5) * height
        path.append((pitch * (i + 0.5 - len(text) * 0.5 + (x - 4.5) / 12) + italic * y, y))
      p = np.array(path)
      along = normalized(np.diff(p, axis=0))
      across = np.column_stack((along[:, 1], -along[:, 0]))
      before, after = np.vstack((across[:1], across)), np.vstack((across, across[-1:]))
      n = normalized(before + after)
      n *= weight * 0.49 / np.maximum(0.52, np.sum(n * after, axis=1, keepdims=True))
      outline = np.vstack((p - n, (p + n)[::-1]))
      relief(name + " " + glyph, point, outline, proud, material, min(weight * 0.16, 0.71))


def peak(name, point, size, collection=TRIM):
  def outline(vertices):
    return np.array(vertices) * size / 2

  base = outline(
    [(-1, 0.46), (-0.28, 0.87), (0.92, 0.59), (0.81, -0.29), (0.09, -0.96), (-0.83, -0.44)]
  )
  relief(name + " rim", point, softened(base, size * 0.09), 2.3, "Bright nickel", 0.48, collection)
  relief(
    name + " face",
    point,
    softened(0.853 * base, size * 0.078),
    2.76,
    "Badge enamel",
    0.26,
    collection,
  )
  white = outline(
    [(-0.71, 0.19), (-0.26, 0.57), (0.43, 0.27), (0.03, 0.32), (-0.23, 0.25), (-0.66, -0.12)]
  )
  red = outline([(-0.38, -0.25), (0.29, 0.16), (0.67, 0.01), (0.22, -0.08), (-0.24, -0.43)])
  relief(name + " upper", point, white, 3.17, "Zinc", 0.17, collection)
  relief(name + " lower", point, red, 3.22, "Vermilion", 0.145, collection)


def medallion():
  def center(x, h, d):
    return wheel_point(74.4 + d * 0.32, h, -x)

  peak("Hub insert", center, 29, HUB)


def finishes():
  finish("Vermilion", (0.372, 0.011, 0.009), 0.342, 0.26, 0.65)
  finish("Inset lettering", (0.045, 0.048, 0.051), 0.531, 0.26, 0.23)
  finish("Ink", (0.007, 0.008, 0.009), 0.037, 0.376)


def assemble():
  def bridge(x, y, d):
    h = 711 + y
    return x, h, lens_depth(x, h) + 0.56 + d

  def boot(x, y, d):
    return surface(259 + x, y - 201) + [0, 0, d]

  def bonnet(x, y, d):
    s = 213 + y
    return np.array(skin(-x / edge_width(s), s)) + [0, d, 0]

  def front(x, y, d):
    return -x, 424 + y, -0.5195 + 0.283 * (81 - y) - d

  for side in SIDES:

    def wing(x, y, d, sign=side):
      s = 1451 - sign * x
      return sign * (outer(s, 602 + y) + d), 602 + y, s

    peak("Wing crest" + suffix(side), wing, 38)
  peak("Bonnet crest", bonnet, 41)
  lettering("Boot legend", "SKYCREST", bridge, 528, 26, 4.5, 1.14, "Inset lettering")
  lettering("Deck designation", "GT-32", boot, 122, 22, 3.96, 2.52, "Bright nickel", 0.142)
  lettering("Show plate", "GT-32", front, 222, 44, 7.76, 0.95, "Ink", 0.067)
