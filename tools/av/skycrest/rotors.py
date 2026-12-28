"""Two vented iron rotors with a separate bell and unslotted swept paths."""

from math import cos, sin, tau

import numpy as np
from fittings import turn
from metal import connect, mesh
from stations import OUT
from trimmed import triangulate
from wheel_frame import CENTRE, ROTOR, centres, circle, polar, wheel_point

FACE = 22


def cheek(front, outboard):
  """B12 and F5405 plate V/W show face perforations. Pitch and count are inferred."""
  edge, inner, thickness = (148, 97, 7) if front else (148.5, 111, 5.1)
  depth = FACE if outboard else FACE - (32 if front else 18)
  side = 1 if outboard else -1
  start = inner - 1
  holes = [circle(start, 192)]
  n = 16 if front else 32
  bands = (103.4, 115.4, 127.4, 139.4) if front else (118.0, 137.2)
  for i in range(n):
    for j, r in enumerate(bands):
      angle = (i + 0.1667 + (j - 1.5) * 0.024 if front else i + 0.25 + 0.5 * j) * tau / n
      holes.append(circle(2.72 if front else 2.23, 16, polar(r, angle)))
  samples = []
  for r in (inner, inner + 1.5, *bands, edge - 2.8, edge - 1, edge - 0.55):
    samples.extend(circle(r, 192))
  uv, faces, rings = triangulate(circle(edge, 192), holes, samples)
  r = np.linalg.norm(uv, axis=1)
  lip = np.clip((r + 0.55 - edge) / 0.55, 0, 1)
  wear = np.clip(edge - r - 0.95, 0, 1) * np.clip(r - inner + 0.3, 0, 1)
  front_depth = depth - side * (0.6 * lip + 0.12 * wear)
  reverse_depth = depth - side * (thickness - 0.5 * lip)
  coords = [wheel_point(x, *p) for x, p in zip(front_depth, uv)]
  l = len(coords)
  coords.extend(wheel_point(x, *p) for x, p in zip(reverse_depth, uv))
  faces += [[i + l for i in f[::-1]] for f in faces]
  # Subtle concentric changes of surface normal along the rubbed band.
  slope = (0.019 * np.cos(1.49 * r) + 0.014 * np.sin(r * 1.84)) * wear + 0.67 * lip
  normals = [(side, y * k, t * k) for (y, t), k in zip(uv, slope / r)]
  normals.extend([(-side, 0, 0)] * len(uv))
  for i, row in enumerate(rings):
    if i == 0:
      row = row[::-1]
    points = uv[row]
    to_edge = points - points.mean(axis=0)
    to_edge /= np.linalg.norm(to_edge, axis=1, keepdims=True)
    if i:
      to_edge *= -1
    prev = row
    for drop, bevel, weight in ((0.22, 0.29, 0.72), (0.48, 0.34, 1), (thickness - 0.29, 0.34, 1)):
      new = list(range(len(coords), len(coords) + len(row)))
      xy = points + bevel * to_edge if i else points
      gap = drop if i else max(0.6 + drop * 0.36, drop - 0.42)
      coords.extend(wheel_point(depth - side * gap, *p) for p in xy)
      normals.extend([(side * (1 - weight), weight * y, weight * t) for y, t in to_edge])
      faces.extend(connect(prev, new))
      prev = new
    faces.extend(connect(prev, [j + l for j in row]))
  if side < 0:
    faces = [f[::-1] for f in faces]
  ob = mesh("Disc " + ("outer" if outboard else "inner"), coords, faces, ROTOR, "Rotating steel")
  normals = np.array(normals)[:, [0, 2, 1]] * [1, -1, 1]
  normals /= np.linalg.norm(normals, axis=1, keepdims=True)
  ob.data.normals_split_custom_set_from_vertices(normals.tolist())
  turn(
    "Inner collar",
    CENTRE,
    OUT,
    [
      (inner - 14, depth - 1.4),
      (inner - 2, depth - 0.7),
      (inner - 0.88, depth - 0.37),
      (inner - 0.73, depth - 1.42),
      (inner - 2, depth - 3),
      (inner - 14, depth - 4.8),
    ],
    ROTOR,
    "Hub iron",
    144,
  )


def vanes(front):
  # Radial channels leave a sight line through the edge of each ventilated disc.
  rear, inner, outer, n = (-4, 96, 147, 48) if front else (8, 110, 147.2, 64)
  vertices, faces = [], []
  for i in range(n):
    a = tau * i / n
    p = len(vertices)
    for depth in (rear, 16 if front else 17.5):
      for u, v in ((inner, -2), (outer, -2.55), (outer, 2.55), (inner, 2)):
        vertices.append(wheel_point(depth, u * cos(a) - v * sin(a), u * sin(a) + v * cos(a)))
    for j in range(4):
      k = (j + 1) % 4
      faces.append((p + j, p + k, p + 4 + k, p + 4 + j))
  mesh("Vented core", vertices, faces, ROTOR, "Hub iron", smooth=False)


def bell(front):
  radius = 95.5 if front else 110.0
  profile = [
    (31.5, 29),
    (31.5, 21),
    (45, 20),
    (61, 18),
    (67, 8),
    (radius - 10, 3),
    (radius - 6, -6),
    (radius, -6),
    (radius + 1, 16),
    (radius + 1, 20.5),
    (radius - 4, 21),
    (radius - 10, 22),
    (70, 23),
    (67, 26),
    (65, 29.5),
    (64.5, 30),
    (31.5, 30),
    (31.5, 29),
  ]
  turn("Bell", CENTRE, OUT, profile, ROTOR, "Hub iron", 96)
  for i, a in enumerate(centres()):
    turn(
      "Stud " + str(i + 1),
      wheel_point(0, *polar(57.15, a)),
      OUT,
      [
        (6, 14),
        (6, 30),
        *[
          (r, 30.5 + j * 1.25 + gap)
          for j in range(12)
          for r, gap in ((5.43, 0.0), (5.96, 0.4), (6, 0.71), (5.42, 1.22))
        ],
        (5.5, 46),
        (5.12, 46.96),
        (4.71, 47.16),
        (0.024, 47.16),
      ],
      ROTOR,
      "Zinc",
      24,
    )


def assemble(front):
  bell(front)
  vanes(front)
  for outboard in (True, False):
    cheek(front, outboard)
