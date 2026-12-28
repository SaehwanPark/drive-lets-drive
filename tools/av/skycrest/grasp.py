"""Driver's leather gloves, built around the existing rim in its own frame."""

from math import cos, sin, sqrt, tau

import numpy as np
from driving_fit import profile
from formed import Frame, welting
from handwheel import BASE, R
from metal import normalized, patch
from stations import span
from textiles import running_stitch

# Radians above the diameter at rest. Each hand has a separate pivot coaxial
# with the wheel. The back of the driver's glove faces the observer.
READY = 0.425
WRIST = np.array((R + 15, -40, 87))


def curve(y):
  return sqrt(R * R - min(y * y, R * R)) - R


def placement(k):
  hub = BASE.rotated(k * READY)
  return Frame(hub(k * R, 0, 0), k * hub.axes[0], hub.axes[1], hub.axes[2])


def shaft(frame, group, name, centres, start, material, ridge=0):
  # Sections normal to the centreline follow the knuckle, middle phalanx
  # and curled tip. Parallel transport avoids a visible jump at the bend.
  rows = []
  points = np.array([p[:3] for p in centres])
  t = np.r_[0, np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
  rows0 = np.array(list(profile([(d, *p) for p, d in zip(centres, t)], 38)))
  centres = rows0[:, 1:4]
  along = normalized(np.gradient(centres, axis=0))
  normal = np.array(start, dtype=float)
  for p, axis, a, b in zip(centres, along, rows0[:, 4], rows0[:, 5]):
    normal = normalized(normal - axis * (normal @ axis))
    out = np.cross(axis, normal)
    row = []
    for v in span(0, tau, 19)[:-1]:
      c, s = cos(v), sin(v)
      q = p + normal * (c * a) + out * (s * b)
      row.append(frame(*q))
    rows.append(row)
  mid = len(rows) // 2
  n = rows[mid][len(row) // 2] - frame(*centres[mid])
  patch(name, rows, n, group, material, wrap=True, closed=True)
  if ridge:
    for i in (-1, 1):
      pts = np.array([row[0 if i == 1 else 9] for row in rows])
      welting(
        name + " rolled edge", pts[3:-2], ridge, frame.axes[2], group, "Glove piping", sides=6
      )


def glove(side):
  group = "116 Left grip" if side < 0 else "117 Right grip"
  frame = placement(side)
  # y at the four knuckles, grip radius, distance from palm, finger half width.
  for i, (y, r, w, reach) in enumerate(
    [
      (32, 26.1, 11.47, 0.0),
      (10.8, 26.6, 11.23, 4.6),
      (-10, 25.8, 10.8, 1.7),
      (-29, 24.9, 9.71, -7.1),
    ]
  ):
    base = curve(y)
    centre = y * (1 - 0.034 * i)
    path = [
      (base + 5, centre - 2, 36, w * 0.75, 8),
      (base + 17, centre, 25, w * 1.06, 12.9),
      (base + 26, centre + 1, 10, w, 10.92),
      (base + r - 1, y, -3, w * 0.923, 9.38),
      (base + r + 0.25, y, -9, w * 0.938, 10.34),
      (base + r - 4.5, y + 0.2, -19, w * 0.922, 10.41),
      (base + 8, y, -25.3, w * 0.846, 9.46),
      (base - 5 - reach * 0.5, y + 0.52, -25.5, w * 0.84, 9.12),
      (base - 12.4 - reach * 0.67, y + 0.99, -21.8, w * 0.75, 8.15),
      (base - 16.7 - reach * 0.73, y + 0.8, -18.7, 4.67, 5.44),
      (base - 18.1 - reach * 0.74, y + 0.6, -17.6, 0.68, 0.67),
    ]
    shaft(frame, group, "Finger " + str(i + 1), path, (0, 1, 0), "Glove back", 0.62)
  # The heel of the hand continues to a thin leather gauntlet. A bias in
  # the transverse sections joins each finger at a different height.
  rows = []
  sections = [
    (16, 15, 1, 9, 32),
    (23, 11, -0.8, 18, 40),
    (31, 5, -2, 24, 45),
    (42, 5, -5, 25.7, 44.1),
    (54, 7, -10, 24, 42),
    (69, 11, -20, 22, 38),
    (85, 14, -32, 23, 35),
    (98, 15, -39, 24, 35),
    (106, 16, -42, 26, 36),
    (108, 16, -42.4, 25.8, 35.7),
    (112, 15, -44, 24.9, 34),
    (115, 15, -44.9, 23, 32),
    (118, 15, -45.7, 17, 25),
  ]
  for z, x, y, wx, wy in profile(sections, 48):
    row = []
    for a in span(0, tau, 48)[:-1]:
      s, c = sin(a), cos(a)
      ripple = (0.84 * sin(0.41 * z + 3 * s) + 0.33 * cos(z * 0.653 - 4 * s)) * c * c
      u = x + wx * c + curve(wy * s) * 0.59 + ripple
      row.append(frame(u, y + wy * s, z + 3.7 * s))
    rows.append(row)
  patch("Back of hand", rows, -frame.axes[0], group, "Glove back", wrap=True, closed=True)
  shaft(
    frame,
    group,
    "Thumb",
    [
      (0, -10, 64, 11, 15),
      (-10, 1, 54, 17.8, 20),
      (-15, 14, 37, 17, 16),
      (-18, 26, 24.7, 14.7, 14.28),
      (-22, 31, 18.1, 12.4, 11.89),
      (-25, 34, 14, 12.4, 12.7),
      (-31, 43, 4.2, 11.9, 11.57),
      (-32, 50, -2.1, 10.8, 10.3),
      (-32, 55.3, -6.3, 7.7, 6.8),
      (-31, 57.8, -8.4, 0.85, 0.66),
    ],
    (1, 0, 0),
    "Palm",
    0.64,
  )
  # Raised piped seams and subdued stitching across the cuff.
  for i in (9, 34):
    pts = np.array([row[i] for row in rows[8:36]])
    welting("Gusset", pts, 0.85, frame.axes[0], group, "Palm")
  for ix in [30, 34]:
    path = np.asarray(rows[ix])
    normal = normalized(path - path.mean(axis=0))
    welting("Cuff edge", path, 0.86, normal, group, "Palm", loop=True)
    if ix == 34:
      running_stitch(
        "Cuff seam", path - 1.9 * frame.axes[2], normal, group, "Seam", pitch=3.22, radius=0.34
      )
  # A run of small perforations across the curved, outward-facing panel.
  for i in range(16, 37, 4):
    for j in range(-4, 6, 2):
      p = rows[i][j]
      along = normalized(rows[i + 1][j] - rows[i - 1][j])
      n = normalized(np.cross(rows[i][j + 1] - rows[i][j - 1], along)) * side
      Frame(p, along, np.cross(n, along), n).turn(
        "Perforation",
        [(1.09, -0.34), (1.03, 0.12), (0.71, 0.29), (0.57, 0.17), (0.02, 0.1)],
        group,
        "Vent",
        9,
      )
  return frame(WRIST[0] - R, WRIST[1], WRIST[2])
