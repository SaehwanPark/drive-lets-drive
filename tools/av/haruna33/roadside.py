"""Recessed backing plates, rubber rims and ceramic line hardware."""

from math import cos, pi, sin, tau

from forms import Part


def signs():
  beam, arrow = Part("ArrowBack"), Part("Arrow")
  beam.rod((0.85, -0.88, 0), (0.85, 1.52, 0), 0.037, 0.031, 0xACB2B3, 10, caps=True)
  for y in [1.176, 1.479]:
    beam.cuboid((0.85, y, 0.029), (0.379, 0.033, 0.032), 0x858A8C)
    beam.rod((0.85, y - 0.027, 0), (0.85, y + 0.027, 0), 0.041, 0.041, 0x787C78, 10, caps=True)
  beam.cuboid((0.85, 1.32, 0.048), (0.426, 0.671, 0.018), 0x707775)
  beam.cuboid((0.85, 1.32, 0.059), (0.403, 0.651, 0.006), 0x2F342E)
  arrow.plate(
    (0.654, 1.002, 0.063),
    (1.046, 1.002, 0.063),
    (1.046, 1.638, 0.063),
    (0.654, 1.638, 0.063),
    0xCADD51,
  )
  for s in [-1, 1]:
    arrow.plate(
      (0.683, 1.32, 0.066),
      (0.835, 1.32, 0.066),
      (1.023, 1.32 + s * 0.29, 0.066),
      (0.879, 1.32 + s * 0.29, 0.066),
      0xCC341B,
    )
  return [beam, arrow]


def marker33():
  post, face = Part("RouteBack"), Part("RouteFace")
  post.rod((1.2, -0.43, 0), (1.2, 2.92, 0), 0.044, 0.039, 0x9BA3A0, 12, caps=True)
  post.rod((1.2, -0.32, 0), (1.2, 0.117, 0), 0.122, 0.114, 0x817B69, 12, caps=True)
  for h in [2.37, 2.68]:
    post.cuboid((1.2, h, 0), (0.51, 0.039, 0.107), 0x747D7D)

  def shield(r, z):
    return [(1.2 + r * sin(tau * i / 6), 2.53 + r * cos(tau * i / 6), z) for i in range(6)]

  for s in [-1, 1]:
    post.face(shield(0.399, s * 0.056), 0x5B6364)
    face.face(shield(0.391, s * 0.058), 0xE9E6D8)
    face.face(shield(0.373, s * 0.061), 0x1755A7)
    # Two curved numerals, with a shared waist and narrower upper bowl.
    for x in [-0.091, 0.091]:
      center = 1.2 + s * x
      face.plate(
        (center - 0.021 * s, 2.513, 0.066 * s),
        (center + 0.041 * s, 2.513, 0.066 * s),
        (center + 0.041 * s, 2.553, 0.066 * s),
        (center - 0.021 * s, 2.553, 0.066 * s),
        0xF0EEE6,
      )

      def digit(j, r, y, h, x=x, s=s):
        angle = (-1.09 + 4.39 * j / 17) if y > 0 else (-0.19 + 4.44 * j / 17)
        return (1.2 + (x + r * sin(angle)) * s, 2.53 + y + (r + h) * cos(angle), s * 0.065)

      for y, h in [(0.064, -0.009), (-0.062, 0.003)]:
        for j in range(17):
          face.plate(
            digit(j, 0.079, y, h),
            digit(j + 1, 0.079, y, h),
            digit(j + 1, 0.041, y, h),
            digit(j, 0.041, y, h),
            0xF0EEE6,
          )
  return [post, face]


def pole():
  mast = Part("Pole")
  mast.rod((0, -1.65, 0), (0, 10.63, 0), 0.187, 0.092, 0xA09E94, 17, caps=True)
  for y in [0.41, 0.85, 3.7, 5.48, 7.01, 7.54, 8.52, 9.58, 10.22]:
    radius = 0.174 - 0.0069 * y + 0.014
    mast.rod((0, y, 0), (0, y + 0.058, 0), radius, radius, 0x595D5C, 14, caps=True)
  for i in range(9):
    y = 2.15 + i * 0.56
    s = 1 if i % 2 else -1
    mast.rod((0, y, 0), (0, y, 0.351 * s), 0.014, 0.014, 0x4A4B46, 6, caps=True)
    mast.rod((0, y, 0.349 * s), (0, y + 0.028, 0.349 * s), 0.02, 0.02, 0x494946, 6, caps=True)
  mast.cuboid((-0.171, 1.76, 0), (0.017, 0.278, 0.145), 0x304051)
  for y in [1.67, 1.708, 1.756, 1.8, 1.829]:
    mast.cuboid((-0.182, y, 0), (0.005, 0.012, 0.111 if y < 1.8 else 0.058), 0xE2E5DB)
  for y in [6.9, 9.61]:
    span = 0.8 if y < 8 else 1.41
    mast.cuboid((0, y, 0.166), (span * 2, 0.12, 0.096), 0x686A65)
    mast.cuboid((0, y + 0.066, 0.163), (span * 2, 0.012, 0.134), 0x97998D)
    for s in [-1, 1]:
      mast.rod(
        (s * 0.09, y - 0.887, 0.117),
        (s * span * 0.78, y - 0.071, 0.165),
        0.027,
        0.027,
        0x494E4F,
        6,
        caps=True,
      )
      mast.rod((s * 0.19, y, 0.268), (s * 0.19, y, -0.16), 0.019, 0.021, 0x666864, 7, caps=True)
      x = s * (span - 0.15)
      mast.rod((x, y + 0.069, 0.16), (x, y + 0.411, 0.16), 0.031, 0.034, 0x42484A, 7, caps=True)
      for j in range(4):
        h = y + 0.121 + j * 0.059
        mast.rod((x, h, 0.16), (x, h + 0.036, 0.16), 0.079, 0.05, 0xB6B5A7, 11, caps=True)
      mast.rod((x, y + 0.359, 0.16), (x, y + 0.4, 0.16), 0.067, 0.058, 0x5F635F, 8, caps=True)
  mast.rod((0, 10.61, 0), (0, 10.919, 0), 0.037, 0.049, 0x676966, 9, caps=True)
  for j in range(3):
    h = 10.65 + j * 0.061
    mast.rod((0, h, 0), (0, h + 0.037, 0), 0.081, 0.064, 0xBFBFB0, 10, caps=True)
  # A separate lower communications bracket with wrapped service loops.
  mast.cuboid((0.254, 5.53, 0), (0.376, 0.076, 0.128), 0x4C5152)
  mast.rod((0.47, 5.37, -0.25), (0.47, 5.37, 0.25), 0.08, 0.08, 0x2C3133, 9, caps=True)
  for i in range(16):

    def coil(j):
      return (0.38, 5.16 + 0.274 * cos(j * pi / 8), 0.274 * sin(j * pi / 8))

    mast.rod(coil(i), coil(i + 1), 0.021, 0.021, 0x262626, 6)
  return [mast]
