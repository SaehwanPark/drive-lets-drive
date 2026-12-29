"""Individual driver, passenger and header mirrors with real panel vertices."""

from kit import block, mesh, rail, sheet
from mathutils import Vector

from .metal import SIDES, press, roll
from .quarters import CUT


def mirror(node, name, m, c, origin, width, tall, corner, look, door):
  center = Vector(c) - Vector(origin)
  normal = Vector(look).normalized()
  across = Vector((0, 1, 0)).cross(normal).normalized()
  up = normal.cross(across)
  shape = roll(width, tall, corner, 9)

  def p(x, y, h):
    return center + across * x + up * y + normal * h

  def plane(k):
    return [p(x * k, y * k, (-0.32 * (x * x + y * y) * k * k) if door else 0) for x, y in shape]

  rings = [plane(u) for u in [0.13, 0.39, 0.68, 0.86, 1]]
  n = len(shape)
  faces = [tuple(range(n))]
  for k in range(4):
    for j in range(n):
      lo = n * k + j
      hi = n * k + (j + 1) % n
      faces.append((lo, lo + n, hi + n, hi))
  mesh(
    'Mirror glass' + name,
    [q for ring in rings for q in ring],
    faces,
    m['argent'],
    node,
    smooth=True,
  )
  rows = []
  for h, w, t in (
    [
      (-0.003, 1.058, 1.13),
      (-0.013, 1.115, 1.20),
      (-0.027, 1.121, 1.24),
      (-0.054, 1.058, 1.164),
      (-0.083, 0.915, 0.968),
      (-0.104, 0.707, 0.682),
      (-0.123, 0.286, 0.317),
      (-0.125, 0.103, 0.144),
    ]
    if door
    else [
      (-0.001, 1.027, 1.095),
      (-0.005, 1.077, 1.175),
      (-0.016, 1.074, 1.176),
      (-0.031, 0.937, 1.02),
      (-0.034, 0.669, 0.803),
    ]
  ):
    rows.append([p(x * w, y * t, h - 0.56 * x * x) for x, y in shape])
  press('Mirror housing' + name, rows, m['coat' if door else 'crush'], node)
  sheet(
    'Mirror gasket' + name,
    [plane(1), [p(x * 1.044, y * 1.072, 0.002) for x, y in shape], rows[0]],
    m['cord'],
    node,
    wrap=True,
    flip=True,
  )
  rail('Mirror rim' + name, rows[1] + rows[1][:1], 0.0024, m['sill'], node, steps=7)


def backsight(cabin, doors, eye, m):
  for s, k in SIDES:
    offset = (s * 0.78, 0.768, CUT + 0.013)
    node = doors[k].parent
    center = (s * 0.904, 1.003, -0.499)
    normal = (-0.293, 0.153, 0.946) if s > 0 else (0.487, 0.106, 0.867)
    mirror(node, k, m, center, offset, 0.176, 0.097, 0.027, normal, True)
    door = doors[k]
    press(
      'Arm shoe' + k,
      [
        [
          (s * x, y, z)
          for y, z in [
            (0.907, -0.674),
            (0.931, -0.669),
            (1.034, -0.503),
            (0.939, -0.49),
            (0.911, -0.502),
          ]
        ]
        for x in [0.725, 0.752, 0.765]
      ],
      m['cord'],
      door,
    )
    rail(
      'Arm pedestal' + k,
      [(s * 0.754, 0.939, -0.559), (s * 0.804, 0.936, -0.565), (s * 0.862, 0.959, -0.561)],
      0.022,
      m['sill'],
      door,
    )
    block(
      'Mirror pivot' + k, (s * 0.809, 0.947, -0.553), (0.116, 0.036, 0.071), m['coat'], door, 0.015
    )
  mirror(
    cabin, 'Center', m, (0, 1.245, -0.412), eye, 0.239, 0.066, 0.014, (0.271, -0.004, 0.963), False
  )

  def rel(x, y, z):
    return (x - eye[0], y - eye[1], z - eye[2])

  rail(
    'Arm return',
    [rel(0, 1.35, -0.135), rel(0, 1.317, -0.198), rel(0, 1.296, -0.4), rel(0, 1.254, -0.443)],
    0.011,
    m['crush'],
    cabin,
  )
  block(
    'Mirror release', rel(0.006, 1.201, -0.425), (0.046, 0.014, 0.025), m['vinyl'], cabin, 0.005
  )
