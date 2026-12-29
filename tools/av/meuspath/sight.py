"""Three optical surfaces with the view-dependent offset required by rearViews."""

from math import cos, sin, sqrt

from kit import lathe

from .canopy import arc
from .form import boxpath, molded, run, seam, skin, xyz
from .grille import contour


def rearview(parent, m, origin, s, k):
  # Keep the silver vertices in hinge coordinates. The central glass must
  # live directly under Cabin in eye coordinates. Aim at the track behind.
  side = bool(s)
  yaw, pitch = (0.336, 0.042) if s < 0 else ((-0.505, 0.023) if s else (-0.355, -0.128))
  cs, ss, cp, sp = cos(yaw), sin(yaw), cos(pitch), sin(pitch)
  w, h = (78, 44) if side else (113, 31)
  center = [0 if side else -61, 937 if side else 1136, -425 if side else -147]

  def offset(a, b, d, sx=1, sy=1):
    rx, ry = (0.398, 0.694) if side else (0.136, 0.465)
    da = max(0, abs(a) + rx - 1) / rx
    db = max(0, abs(b) + ry - 1) / ry
    u = a + (1 if a > 0 else -1) * rx * da * (sqrt(1 - 0.5 * db * db) - 1)
    v = b + (1 if b > 0 else -1) * ry * db * (sqrt(1 - 0.5 * da * da) - 1)
    x = u * w * sx
    y = v * h * sy
    if side:
      y += 6 * u * s - 5.5 * max(-u * s, 0) ** 2 - 4 * u * u
      y *= 1 - 0.212 * u**2
      x += v * s
    z = d - (x * x + y * y) / 2470 if side else d
    return x * cs + ss * (cp * z - sp * y), cp * y + sp * z, -ss * x + cs * (cp * z - sp * y)

  ring = contour(21)
  sections = (
    [
      (-126, 0.23, 0.21),
      (-115, 0.49, 0.52),
      (-96, 0.732, 0.851),
      (-70, 0.953, 1.107),
      (-43, 1.066, 1.247),
      (-24, 1.123, 1.24),
      (-11, 1.12, 1.214),
      (-6, 1.105, 1.185),
    ]
    if side
    else [(-37, 0.817, 0.653), (-31, 0.954, 0.992), (-16, 1.057, 1.29), (-5, 1.064, 1.215)]
  )
  lip = [
    sections[-1],
    (-3, 1.122, 1.18),
    (3.7, 1.105, 1.136),
    (5, 1.044, 1.066),
    (1, 0.996, 1.006),
    (-3, 0.988, 0.96),
  ]

  def profile(u, v, row):
    d, a, b = row
    f = (-d / 130) ** 1.72 if d < 0 and side else 0
    x, y, z = offset(u, v, d, a, b)
    return x - s * 51 * f, y + 8 * f, z

  if side:
    span = max(s * profile(u, v, row)[0] for u, v in ring for row in sections + lip)
    center[0] = s * (989 - span)

  def mountpoint(vec):
    return tuple(c + v - 1000 * b for c, v, b in zip(center, vec, origin))

  def shell(row):
    return [mountpoint(profile(u, v, row)) for u, v in ring]

  molded('MirrorCase' + k, [shell(row) for row in sections], m['weave' if side else 'trim'], parent)
  skin(
    'MirrorLip' + k,
    [shell(row) for row in lip],
    m['gloss' if side else 'seal'],
    parent,
    False,
    True,
  )
  skin(
    'MirrorGlass' + k,
    [[mountpoint(offset(x, y, 0)) for x in run(-1, 1, 31)] for y in run(-1, 1, 18)],
    m['silver'],
    parent,
  )
  if not side:
    seam(
      'MirrorStalk',
      [mountpoint(v) for v in ((0, 5, -22), (0, 14, -42), (0, 27, -61), (0, 43, -57))],
      9,
      m['seal'],
      parent,
      16,
    )

    def socket(x, z, d):
      return tuple(p - b * 1000 for p, b in zip(arc(-208 + z, (x - 61) / 584, d), origin))

    molded(
      'MirrorFoot',
      [[socket(x, z, d) for x, z in boxpath(0, 0, 21, 36, 14)] for d in (-19, -3)],
      m['gasket'],
      parent,
    )
    return
  # The low bright bridge and the dark upper tine leave a window between
  # the door and the underside of the pod, seen clearly in B88.
  for i, leg in enumerate(
    (
      (
        (777, 797, -526, 24, 41),
        (783, 815, -519, 20, 39),
        (799, 826, -516, 15, 36),
        (827, 842, -503, 11, 37),
        (856, 860, -493, 9, 46),
        (896, 886, -482, 8, 44),
        (938, 899, -481, 7, 28),
      ),
      (
        (774, 809, -541, 18, 34),
        (779, 832, -548, 15, 30),
        (792, 863, -543, 11, 26),
        (808, 889, -531, 10, 24),
        (837, 918, -510, 14, 31),
      ),
    )
  ):
    strip = []
    for x, y, z, r, b in leg:
      strip.append(
        [
          tuple(a - 1000 * p for a, p in zip((s * (x + v), y - v, z + t), origin))
          for v, t in boxpath(0, 0, r, b, r * 0.87, b * 0.64)
        ]
      )
    molded('Arm' + k + str(i), strip, m['rim' if not i else 'weave'], parent, 1.5)


def wipers(parent, m):
  for k, left, mid, right, z in (
    ('L', -0.914, -0.525, -0.107, -688),
    ('R', -0.151, 0.321, 0.872, -713),
  ):

    def blade(f, dy, d=0, left=left, right=right, z=z):
      a = left + (right - left) * f
      return arc(z + d + 15 * (1 - f) ** 2, a, dy)

    seam('Elastic' + k, [blade(t, 3) for t in run(0, 1, 34)], 2.6, m['gasket'], parent)
    molded(
      'Sweep' + k,
      [
        [blade(t, u + 7, v) for u, v in boxpath(0, 0, 4.4, 7.4, 1.6)] for t in run(0.007, 0.993, 28)
      ],
      m['seal'],
      parent,
    )
    tip = arc(z + 4, mid, 13)
    base = arc(-766, mid + 0.368, 3)
    seam(
      'WiperCrank' + k,
      [
        base,
        (base[0], base[1] + 12, base[2] - 4),
        arc(z - 31, mid + 0.205, 15),
        arc(z - 14, mid + 0.079, 19),
        tip,
      ],
      5,
      m['dry'],
      parent,
    )
    lathe(
      'Spindle' + k,
      [(-0.007, 0.004), (-0.007, 0.015), (0.012, 0.014), (0.018, 0.011), (0.018, 0.004)],
      m['fast'],
      parent,
      1,
      xyz(base),
      steps=24,
    )
  for i in range(2):
    seam(
      'RainChannel' + str(i),
      [arc(-802 + 15 * i, x, 2) for x in run(-0.93, 0.93, 52)],
      3.1,
      m['seal'],
      parent,
    )
