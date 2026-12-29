"""Articulated fireproof sleeves. Static pose and live rig share two spans."""

from math import cos, sin, tau

from kit import local, mount
from mathutils import Vector
from meuspath.form import boxpath, curve, molded, run, seam, xyz

from .surface import sides


def glove(s, k, hand, m):
  # Finger paths use the inclined plane of the wheel as local z=0.
  def point(x, y, z):
    a = -0.357
    return s * x, y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)

  palm = []
  for z in run(-15, 94, 23):
    x, y, w, h = curve(
      [
        (-15, 26, 6, 7, 39),
        (-5, 29, 6, 12, 44),
        (9, 28, 6, 15, 44),
        (20, 20, 6, 22, 44),
        (32, 11, 3, 32, 42),
        (52, 15, -8, 36, 37),
        (73, 18, -20, 37, 30),
        (94, 21, -29, 35, 31),
      ],
      z,
    )
    palm.append([point(u, v, z) for u, v in boxpath(x, y, w, h, 27, 23, 6)])
  molded('Hand' + k, palm, m['glove'], hand)
  cuff = point(21, -25, 86)
  mount('Cuff' + k, xyz(cuff), hand)
  for i, (h, width, mat) in enumerate(((94, 43, 'glove'), (89, 43, 'stripe'), (86, 42, 'belt'))):
    molded(
      'Band' + k + str(i),
      [
        [point(21 + width * cos(t), -25 + 35 * sin(t), z) for t in run(0, tau, 32)[:-1]]
        for z in (h - (9 if i == 0 else 3.6), h)
      ],
      m[mat],
      hand,
      smooth=False,
    )
  for i in range(3):
    seam(
      'Metacarpal' + k + str(i),
      [
        point(x, y - i * 17, z)
        for x, y, z in (
          (41, 27, -1),
          (42, 27, 8),
          (40, 26, 21),
          (40, 16, 34),
          (43, 11, 48),
          (47, 2, 63),
        )
      ],
      2.93,
      m['piping'],
      hand,
      7,
    )
  seam(
    'Bound' + k,
    [
      point(x, y, z)
      for x, y, z in (
        (23, 50, 0),
        (26, 49, 15),
        (27, 44, 29),
        (28, 34, 42),
        (32, 23, 55),
        (40, 7, 77),
      )
    ],
    2.34,
    m['stripe'],
    hand,
    8,
  )
  fingers = mount('Fingers' + k, parent=hand)
  for n in range(4):
    tag = k + str(n)
    y = (37, 15, -7, -27)[n]
    key = mount('Finger' + tag, parent=fingers)
    scale = (0.99, 1, 0.963, 0.894)[n]
    if n == 0:
      path = [
        (24, 1, 2),
        (22, 2, -14),
        (11, 3, -24),
        (-10, 3, -33),
        (-32, 4, -38),
        (-50, 5, -37),
        (-58, 6, -36),
      ]
    else:
      path = [
        (26, 0, 5),
        (24, 1, -13),
        (14, 1, -22),
        (2, 1, -26),
        (-16, 1, -25),
        (-26, 1, -19),
        (-30, 1, -9),
      ]
    path = [point(x * scale, v + y, z) for x, v, z in path]
    seam('PadFinger' + tag, path, 10.64 * scale, m['palm'], key, 12)
    seam(
      'HemFinger' + tag,
      [(x, v + 8.9 * scale, z - 4) for x, v, z in path[:5]],
      1.72,
      m['flash'],
      key,
      7,
    )
    finger = Vector(path[-1])
    back = Vector(path[-2])
    seam(
      'TipFinger' + tag,
      [finger, tuple(finger + (finger - back).normalized() * 3)],
      8.23 * scale,
      m['glove'],
      key,
      11,
    )
  arc = [
    point(x, y, z)
    for x, y, z in (
      (20, -11, 52),
      (7, 5, 43),
      (-6, 22, 37),
      (-18, 35, 31),
      (-28, 47, 28),
      (-41, 46, 19),
      (-44, 41, 10),
    )
  ]
  seam('Thumb' + k, arc, 14.7, m['glove'], hand, 16)
  seam(
    'InsideThumb' + k,
    [(x - s * 6, y + 1, z - 6) for x, y, z in arc[-5:]],
    10.1,
    m['palm'],
    hand,
    11,
  )
  seam(
    'ThumbBind' + k, [(x - s * 2, y + 11, z + 8) for x, y, z in arc[1:]], 2.7, m['stripe'], hand, 8
  )
  return Vector(xyz(cuff))


def sleeve(s, k, start, finish, upper, p, m):
  key = ('Upper' if upper else 'Lower') + k
  axis = mount(key, start, p)
  vector = finish - start
  a = vector.length * 1000
  axis['span'] = vector.length
  axis.rotation_mode = 'QUATERNION'
  axis.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(
    Vector(local(vector)).normalized()
  )
  radii = (
    [
      (-0.102, 33),
      (-0.032, 59),
      (0.12, 66),
      (0.24, 63),
      (0.47, 56),
      (0.56, 57),
      (0.66, 51),
      (0.89, 53),
      (1.04, 46),
      (1.11, 29),
    ]
    if upper
    else [
      (-0.11, 25),
      (-0.036, 44),
      (0.143, 52),
      (0.25, 55),
      (0.42, 53),
      (0.63, 48),
      (0.812, 44),
      (0.925, 39),
      (1.03, 34),
    ]
  )

  def xy(t, u):
    fold = sin(53 * u + sin(t * 3)) * sin(11 * u + 2 * t)
    w = curve(radii, u)[0] + 3.48 * fold
    return w * cos(t), w * 0.937 * sin(t), a * u

  rows = [[xy(t, u) for t in run(0, tau, 22)[:-1]] for u in run(radii[0][0], radii[-1][0], 33)]
  molded('Overalls' + key, rows, m['suit'], axis)
  for i, t in enumerate((0, 3.14159)):
    seam('Seam' + key + str(i), [xy(t, u) for u in run(0.04, 0.91, 32)], 2.81, m['piping'], axis, 6)
  # Limit the glove to the last section of the forearm.
  bands = (
    [(0.08, 0.28, 'stripe', 1.2), (0.3, 0.329, 'belt', 1.4)]
    if upper
    else [(0.613, 0.925, 'glove', 2.1), (0.64, 0.676, 'flash', 2.92), (0.7, 0.717, 'stripe', 2.81)]
  )
  for i, (lo, hi, mat, extra) in enumerate(bands):
    molded(
      'SuitBand' + key + str(i),
      [
        [
          (x + extra * cos(t), y + extra * sin(t), z)
          for t in run(0, tau, 24)[:-1]
          for x, y, z in (xy(t, u),)
        ]
        for u in run(lo, hi, 7)
      ],
      m[mat],
      axis,
    )


def arms(rig, cabin, m):
  col = next(child for child in cabin.children if child.name == 'Column')
  delta = col.location - rig.location
  wrist = Vector((delta.x, delta.z, -delta.y))
  for s, k in sides():
    pivot = wrist + Vector((s * 0.169, 0, 0))
    hand = mount('Grip' + k, pivot, rig)
    target = pivot + glove(s, k, hand, m)
    start = Vector((s * 0.173, 0.797, 0.155))
    d = (target - start).length
    a, b = 0.297, 0.259
    n = (target - start).normalized()
    pole = Vector((s * 0.393, -1, 0.13))
    pole = (pole - n * pole.dot(n)).normalized()
    along = (d * d + a * a - b * b) / (2 * d)
    joint = start + n * along + pole * (a * a - along * along) ** 0.5
    sleeve(s, k, start, joint, True, rig, m)
    sleeve(s, k, joint, target, False, rig, m)
