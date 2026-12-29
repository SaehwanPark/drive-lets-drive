"""Three live optical surfaces. Side mirrors move with the door hinges.

The renderer uses the actual pane vertices relative to the eye or hinge.
Only the glass is in that coordinate system. Housings use the sill datum.
"""

from math import cos, sin, sqrt, tau

from kit import block, mesh
from meuspath.form import boxpath, molded, run, seam, skin, xyz

from .surface import panel, sides


def mirror(s, k, reference, door, base, m):
  side = s != 0
  sign = s or 1
  pivot = (s * 822, 567, -694) if side else tuple(-1000 * q for q in reference)
  c = (s * 915, 970, -298) if side else (-21, 1148, -281)
  yaw = {-1: 0.398, 1: 0.604, 0: 0.345}[s]
  rise = {-1: -0.077, 1: -0.055, 0: 0.087}[s]

  # Use a short, swept housing with the convex pane sitting inside a lip.
  def point(u, v, h):
    x, y, z = c
    w = u * 86 if side else u * 117
    if side:
      dy = v * 53 * (1 - 0.079 * u * u) + u * 5
      depth = sqrt(1235**2 - w * w - dy * dy) - 1235
    else:
      dy = v * 32
      depth = 0
    return (x + sign * w, y + dy, z + depth + h + w * yaw + dy * rise)

  def coord(t):
    a = 0.589 if side else 0.298
    b = 0.667 if side else 0.343
    x, y = cos(t), sin(t)
    return (abs(x) ** a * (1 if x > 0 else -1), abs(y) ** b * (1 if y > 0 else -1))

  rim = [coord(t) for t in run(0, tau, 64)[:-1]]

  def ring(t, d, shift=0):
    return [point(t * u + shift, t * v, d) for u, v in rim]

  shell = (
    [
      (0.076, -118, -0.43),
      (0.42, -111, -0.342),
      (0.81, -83, -0.243),
      (0.987, -53, -0.086),
      (1.092, -29, 0),
      (1.121, -11, 0),
      (1.109, -8, 0),
    ]
    if side
    else [(0.774, -32, 0), (0.957, -27, 0), (1.03, -17, 0), (1.037, -7, 0)]
  )
  molded('MirrorBack' + k, [ring(*r) for r in shell], m['resin' if side else 'trim'], base)
  edge = 1.145 if side else 1.055
  skin(
    'MirrorLip' + k,
    [
      ring(edge - 0.026, -12),
      ring(edge, -6),
      ring(edge, 1),
      ring(edge - 0.037, 6),
      ring(1.015, 6),
      ring(0.985, 0.9),
      ring(0.957, -12),
    ],
    m['gasket'],
    base,
    flip=s < 0,
    wrap=True,
  )
  seam('MirrorBead' + k, ring(1.023, 4) + [ring(1.023, 4)[0]], 1.4, m['black'], base)

  def local(v):
    return xyz([p - t for p, t in zip(v, pivot)])

  vertices = [local(point(0, 0, 0))]
  faces = []
  n = len(rim)
  for i, r in enumerate([0.2, 0.37, 0.57, 0.74, 0.863, 0.95, 1]):
    vertices.extend(local(v) for v in ring(r, 0))
    for j in range(n):
      a = i * n + 1 + j
      b = i * n + 1 + (j + 1) % n
      faces.append((0, a, b) if i == 0 else (a - n, a, b, b - n))
  mesh(
    'MirrorPane' + k,
    vertices,
    [r[::-1] if s < 0 else r for r in faces],
    m['silver'],
    door.parent if side else door,
    smooth=True,
  )
  if not side:
    seam(
      'MirrorStem',
      [(-1, 1226, -243), (-11, 1199, -282), (-21, 1198, -331), (-21, 1155, -301)],
      14,
      m['seal'],
      base,
    )
    block(
      'MirrorBracket',
      (-0.002, 1.209, -0.252),
      (0.077, 0.039, 0.104),
      m['black'],
      base,
      0.014,
      (-0.474, 0, 0),
    )
    return
  support = []
  for t in run(0, 1, 16):
    support.append(
      [
        (s * (822 + 54 * t + w), 848 + 92 * t, -389 + 19 * t + d)
        for w, d in boxpath(0, 0, 22 + 14 * t**2, 48 - 13 * t, 13, 16, 4)
      ]
    )
  molded('ArmFoot' + k, support, m['coat'], base)
  shoe = []
  for z in run(-474, -319, 20):
    a = 1 - 0.833 * ((z + 396) / 78) ** 4
    x, y, _ = panel(s, 0.63, z)
    shoe.append([(x + s * (v * a + 2), y + (h - 7) * a, z) for v, h in boxpath(0, 0, 22, 20, 14)])
  molded('ArmSeal' + k, shoe, m['rubber'], base)
  seam(
    'ArmSpine' + k,
    [(s * 819, 842, -341), (s * 847, 886, -341), (s * 883, 923, -341)],
    7,
    m['cf'],
    base,
  )
  seam('MirrorSeparation' + k, ring(1.111, -12) + [ring(1.111, -12)[0]], 2.3, m['black'], base)


def mirrors(offset, cabin, doors, p, m):
  for s, k in sides():
    mirror(s, k, offset, doors[k], doors[k], m)
  mirror(0, 'C', offset, cabin, p, m)
