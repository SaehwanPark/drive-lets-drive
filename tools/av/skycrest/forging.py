"""One dished wheel face with rolled, open windows and tapered counterbores."""

from math import atan2, cos, hypot, pi, sin, tau

import numpy as np
from fittings import turn
from metal import connect, mesh, normalized
from stations import OUT, Line, span
from trimmed import triangulate
from wheel_frame import (
  ALLOY,
  CENTRE,
  CLOCK,
  OFFSET,
  PCD,
  PITCH,
  bowl,
  centres,
  circle,
  polar,
  wheel_point,
)

# Begin inside the well, leaving the flat mounting land at +30.
back = Line(
  (29, OFFSET, 0),
  (65, OFFSET, 0),
  (81, 40, 1.0),
  (102, 59.5, 0.54),
  (127, 66, 0.052),
  (177, 65, -0.13),
  (191, 58, -0.55),
)


def window(angle):
  """The wide end follows the barrel. A long fillet blends the two roots."""

  def segment(a, b, c, d, n):
    p = np.array((a, b, c, d))
    return [
      np.array(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)) @ p
      for t in span(0, 1, n)[:-1]
    ]

  beta = 0.408
  r = 198.4
  stop = np.array(polar(r, beta))
  tangent = np.array(polar(9, beta + pi / 2))
  half = segment((73.9, 0), (73.9, 18.8), (89, 35.9), (114, 53.4), 18)
  half += segment((114, 53.4), (131, 65.3), (147.5, 77.6), (159, 83.4), 12)
  half += segment((159, 83.4), (169, 88.4), stop + tangent, stop, 9)
  points = half + [polar(r, a) for a in span(beta, -beta, 30)]
  points.extend((u, -v) for u, v in half[:0:-1])
  return np.array(points) @ [[cos(angle), sin(angle)], [-sin(angle), cos(angle)]]


def face(y, z):
  r = hypot(y, z)
  # Subtle transverse crown across each arm, flattening at the two junctions.
  k = sin((atan2(z, y) - CLOCK) * 2.5)
  return bowl(r) - 5.4 * k * k * max(0, 1 - ((r - 122) / 87) ** 2) ** 2


def normal(y, z):
  return (0.2, face(y - 0.1, z) - face(y + 0.1, z), face(y, z - 0.1) - face(y, z + 0.1))


def cut_edges(points, ring, radius, verts, normals, faces):
  """Wrap metal into the opening. Preserve the smooth radial sheen on the face."""
  p = points[ring]
  tangent = normalized(np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0))
  inside = np.stack([-tangent[:, 1], tangent[:, 0]], axis=-1)
  a = np.asarray([normal(*q) for q in p])
  walls = np.column_stack((np.zeros(len(p)), inside))
  prev = ring
  for theta in (0.24, 0.49, 0.76, 1.04, 1.32, pi / 2):
    xy = p + inside * radius * sin(theta)
    d = np.array([face(*q) for q in xy]) - radius * (1 - cos(theta))
    row = list(range(len(verts), len(verts) + len(ring)))
    verts.extend([wheel_point(x, *q) for x, q in zip(d, xy)])
    normals.extend(normalized(a * cos(theta) + 0.2 * sin(theta) * walls))
    faces.extend(connect(prev, row))
    prev = row
  # Side of the casting, the small radius at the back and the contact face.
  for gap, lift, bevel in ((0, 4, 0), (-0.32, 1, 0), (-1, 0.15, 0.68), (-radius, 0, 1)):
    xy = p + inside * (radius + gap)
    row = list(range(len(verts), len(verts) + len(ring)))
    verts.extend([wheel_point(back(hypot(*q)) + lift, *q) for q in xy])
    normals.extend(normalized((1 - bevel) * walls - np.array([bevel, 0, 0])))
    faces.extend(connect(prev, row))
    prev = row
  return prev


def casting():
  cutouts = [circle(31.8, 96)]
  cutouts += [circle(19.8, 48, polar(PCD / 2, a)) for a in centres()]
  cutouts += [window(a + PITCH / 2) for a in centres()]
  samples = []
  for r in (
    35,
    40,
    44,
    50,
    57.15,
    63,
    69,
    73,
    77,
    81,
    86,
    91,
    96,
    102,
    109,
    118,
    128,
    139,
    151,
    161,
    169,
    175,
    179,
    182,
    185,
    188,
    190,
    193,
    196,
  ):
    samples.extend(circle(r, 5 * int(tau * r / 23)))
  uv, faces, rims = triangulate(circle(200, 240), cutouts, samples)
  verts = [wheel_point(face(*p), *p) for p in uv]
  normals = list(normalized(np.array([normal(*p) for p in uv])))
  back_faces = [f[::-1] for f in faces]
  back_ids = {}
  for i, ring in enumerate(rims[1:]):
    radius = 1.5 if i == 0 else (5.0 if i <= 5 else 10.8)
    back_ids.update(zip(ring, cut_edges(uv, ring, radius, verts, normals, faces)))
  for i, p in enumerate(uv):
    if i in back_ids:
      continue
    back_ids[i] = len(verts)
    verts.append(wheel_point(back(hypot(*p)), *p))
    normals.append((-1, 0, 0))
  faces.extend([[back_ids[i] for i in f] for f in back_faces])
  faces.extend(connect([back_ids[i] for i in rims[0]], rims[0]))
  ob = mesh("Five spoke forging", verts, faces, ALLOY, "Pewter")
  n = np.array(normals)[:, [0, 2, 1]] * [1, -1, 1]
  ob.data.normals_split_custom_set_from_vertices(n.tolist())


def barrel():
  # Inner lip, inset well, bead seat, rolled outside lip and a stepped outer face.
  profile = [
    (192, -105),
    (193, -109),
    (201, -111.7),
    (215, -111.7),
    (219, -110),
    (219.3, -108),
    (218.8, -105),
    (215.8, -103),
    (207, -102),
    (203.2, -101.6),
    (203.2, -74),
    (201.3, -57),
    (199.6, -46),
    (198, -40),
    (194, -32),
    (190.6, -27),
    (189.8, -23),
    (189.8, 40),
    (191, 52),
    (201.7, 70),
    (203.2, 78),
    (203.2, 101.6),
    (215.2, 102.5),
    (218.6, 104),
    (220, 106.4),
    (220.1, 108),
    (219.2, 109.6),
    (217, 110.8),
    (213.2, 111.1),
    (205, 111.1),
    (202.8, 110.3),
    (201.6, 109.2),
    (201.2, 104),
    (200.8, 103),
    (199.4, 102.2),
    (197.7, 102.1),
    (196, 102.5),
    (195.2, 104.6),
    (194.5, 105.2),
    (192.2, 105.2),
    (190.8, 104.3),
    (190, 100),
    (189.8, 94),
    (188.5, 91),
    (186.3, 89.1),
    (177, 87.2),
    (175, 86),
    (174, 84.7),
    (174.2, 81.5),
    (177.5, 65),
    (177.8, 34),
    (177.8, -21),
    (179, -28),
    (182, -33),
    (189, -51),
    (191.8, -67),
    (192, -105),
  ]
  turn("Rolled rim", CENTRE, OUT, profile, ALLOY, "Pewter", 240)


def assemble():
  casting()
  barrel()
