"""Common civil dimensions. The stamped face has no projection past X=0."""

from math import sin, cos, tau
from forms import Part


def safety():
  rail = Part('Rail')
  # Keep the full original 0..1.18 collision skin straight even between
  # the rolled shoulders. Recesses are represented by the enamel gradient.
  grad = [
    (0, 0x535858),
    (0.05, 0x7D817B),
    (0.154, 0x4D5457),
    (0.25, 0x6F7473),
    (0.294, 0xB5B8B0),
    (0.31, 0xE3DFCE),
    (0.35, 0xD7D6C9),
    (0.52, 0x969F9F),
    (0.555, 0x6B7175),
    (0.57, 0x9EA7A7),
    (0.594, 0xEDEEE4),
    (0.643, 0xE7E6D9),
    (0.786, 0xC5C7C0),
    (0.89, 0x888D8D),
    (0.94, 0xA6ABA9),
    (1.04, 0xE1E1D6),
    (1.07, 0xF8F8EB),
    (1.155, 0xE4E6DE),
    (1.18, 0x858B85),
  ]
  for j in range(len(grad) - 1):
    y, c = grad[j]
    hi = grad[j + 1][0]
    for z, z2, t in [(0, 0.055, 0.53), (0.055, 0.073, 1.2), (0.073, 3, 1)]:
      rail.plate((0, y, z), (0, y, z2), (0, hi, z2), (0, hi, z), c, t)
  for x, y, x2, y2, c in [
    (0, 1.18, 0.15, 1.18, 0xF3F1DC),
    (0.15, 1.18, 0.17, 1.12, 0xB5B6AC),
    (0.17, 1.12, 0.17, 0.23, 0x808884),
    (0.17, 0.23, 0, 0.19, 0x60645D),
  ]:
    rail.plate((x, y, 0), (x2, y2, 0), (x2, y2, 3), (x, y, 3), c)
  rail.rod((0.227, -0.56, 0.17), (0.227, 1.143, 0.17), 0.086, 0.086, 0xB5B9AF, 12, caps=True)
  rail.cuboid((0.215, 1.157, 0.17), (0.23, 0.028, 0.216), 0xBFC0AD)
  # A scar at the foot of the barrier and a ribbed gutter behind the posts.
  gutter = Part('Drain')
  for x, y, x2, y2, c in [
    (0.28, 0.04, 0.5, 0.04, 0x979684),
    (0.5, 0.04, 0.52, -0.18, 0x413D37),
    (0.52, -0.18, 0.83, -0.18, 0x253333),
    (0.83, -0.18, 0.86, 0.04, 0x514E43),
    (0.86, 0.04, 1.24, 0.08, 0x918E80),
  ]:
    gutter.plate((x, y, 0), (x, y, 3), (x2, y2, 3), (x2, y2, 0), c)
  for j in range(10):
    gutter.cuboid((0.68, 0.052, 0.05 + 0.077 * j), (0.42, 0.029, 0.034), 0x605F57)
  gutter.cuboid((0.856, 0.061, 0.392), (0.034, 0.032, 0.8), 0x85837A)
  for z in [0.03, 2.97]:
    gutter.cuboid((1.02, 0.08, z), (0.3, 0.05, 0.03), 0x4B514F)
  return [rail, gutter]


def reflector():
  steel = Part('Frame')
  aid = Part('Reflector')
  # Mirror centre shares the old cap at (0.51,3.02,0).
  steel.rod((0.62, -0.5, 0), (0.62, 3.25, 0), 0.057, 0.049, 0xF86B12, 14, caps=True)
  for k in range(4):
    y = 1.37 + k * 0.26
    aid.rod((0.62, y, 0), (0.62, y + 0.106, 0), 0.062, 0.061, 0xFFF4DB, 14)
  steel.rod((0.62, 2.55, 0), (0.78, 3.1, 0), 0.047, 0.047, 0x555E64, 10)
  steel.rod((0.765, 3.02, 0), (0.49, 3.02, 0), 0.176, 0.558, 0xCE4915, 48)
  steel.rod((0.57, 3.02, 0), (0.412, 3.02, 0), 0.582, 0.587, 0xF05816, 64)
  for i in range(64):
    point = lambda k, r, x: (x, 3.02 + cos(tau * k / 64) * r, sin(tau * k / 64) * r)
    for x, a, z, b, c in [
      (0.412, 0.587, 0.397, 0.551, 0xFF6C10),
      (0.397, 0.551, 0.411, 0.496, 0x262323),
      (0.411, 0.496, 0.47, 0.493, 0x101315),
    ]:
      steel.plate(point(i, a, x), point(i + 1, a, x), point(i + 1, b, z), point(i, b, z), c)
    if cos(tau * i / 64) > 0.26:
      steel.plate(
        point(i, 0.582, 0.41),
        point(i + 1, 0.582, 0.41),
        point(i + 1, 0.605, 0.385),
        point(i, 0.605, 0.385),
        0xF96517,
      )
    if i % 8 == 0:
      aid.rod(point(i, 0.566, 0.396), point(i, 0.566, 0.389), 0.012, 0.013, 0xFFCA87, 8, caps=True)
  return [steel, aid]
