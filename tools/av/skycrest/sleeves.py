"""Cloth sleeves with independent shoulder, elbow and wrist pivots."""

from math import cos, exp, sin, sqrt, tau

import numpy as np
from driving_fit import SEAT, profile
from formed import welting
from metal import normalized, patch
from stations import span
from textiles import running_stitch

UPPER = 268.0
LOWER = 228.0


def bend(side, wrist):
  shoulder = np.array([SEAT + side * 174, 932, 2494])
  v = wrist - shoulder
  distance = np.linalg.norm(v)
  direction = v / distance
  pole = np.array([side * 0.29, -1, 0.13])
  axis = normalized(pole - direction * (pole @ direction))
  reach = (distance**2 + UPPER**2 - LOWER**2) / (2 * distance)
  elbow = shoulder + reach * direction + sqrt(UPPER**2 - reach**2) * axis
  return shoulder, elbow


def piece(side, group, start, end, upper):
  axis = normalized(end - start)
  u = normalized(np.cross(axis, (0, 1, 0)))
  v = np.cross(axis, u)
  if upper:
    # Round the shoulder cap and leave enough overlap for the compressed
    # fabric on the inside of the flexed joint.
    path = [
      (-66, 2, 4),
      (-60, 26, 32),
      (-41, 44, 51),
      (-17, 57, 59),
      (0, 61, 65),
      (43, 63, 65),
      (95, 55, 61),
      (143, 58, 59),
      (198, 52, 55),
      (250, 49, 51),
      (278, 52, 51),
      (303, 49, 44),
      (327, 34, 31),
      (338, 7, 9),
    ]
  else:
    path = [
      (-46, 9, 10),
      (-35, 32, 33),
      (-14, 46, 47),
      (5, 51, 52),
      (56, 51, 53),
      (107, 47, 48),
      (153, 44, 46),
      (194, 41, 43),
      (211, 45, 47),
      (223, 43, 44),
      (228, 38, 39),
      (231, 32, 34),
    ]
  scale = UPPER / 286 if upper else LOWER / 249

  def section(h, a, b, fold=0):
    row = []
    for t in span(0, tau, 40)[:-1]:
      dent = (
        1.23 * cos(0.066 * h + 3.6 * sin(t))
        + 0.78 * sin(0.153 * h + 3.61 * cos(t) + sin(t))
        - 4.9 * exp(-(((h - 172 + 22 * cos(t)) / 5.6) ** 2))
        - 2.25 * exp(-(((h - 94 + 16 * sin(t)) / 8) ** 2))
        + 2.7 * sin(h * 0.191 + 2.8 * sin(t)) * exp(-(((h - 201) / 42) ** 2))
      ) * fold
      row.append(start + axis * h * scale + u * (a + dent) * cos(t) + v * (b + dent) * sin(t))
    return np.array(row)

  rows = np.array([section(h, a, b, min(a / 30, 1)) for h, a, b in profile(path, 83)])
  patch("Jacket sleeve", rows, -u, group, "Twill", wrap=True, closed=True)
  seam = rows[5:-5, 14]
  n = normalized(seam - rows[5:-5].mean(axis=1))
  welting("French seam", seam, 1.31, n, group, "Rib")
  running_stitch("Seam line", seam + n * 1.32, n, group, "Trim edge", pitch=4.8, radius=0.38)
  if not upper:
    rows = [
      section(h, w, w * 1.08)
      for h, w in [
        (211, 32),
        (217, 42),
        (227, 42.7),
        (241, 41.9),
        (246, 41.5),
        (247, 40),
        (247, 26),
      ]
    ]
    patch("Ribbed cuff", rows, -u, group, "Rib", wrap=True, closed=True)
    for h in (230, 233, 236, 239, 242, 245):
      row = section(h, 42.7 - (h - 230) * 0.063, 46.2 - (h - 230) * 0.071)
      welting(
        "Rib", row, 0.62, normalized(row - row.mean(axis=0)), group, "Rib", loop=True, sides=5
      )
