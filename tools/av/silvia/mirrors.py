"""Aero cases on the sliding glass gussets. Emit eye-relative coordinates
directly under Cabin or the moving pin, as required by the reflected views."""

from kit import block, material, mesh, rail
from mathutils import Vector
from profiles import closed, oval, samples

from .greenhouse import glass, jamb


def silver(cabin, parent, ref, c, sight, span, height, mat, name, convex):
  c = Vector(c)
  n = ((Vector(ref) - c).normalized() + Vector(sight).normalized()).normalized()
  x = Vector((0, 1, 0)).cross(n).normalized()
  y = n.cross(x)
  origin = Vector(ref)
  if parent is not cabin:
    offset = parent.location
    origin += Vector((offset.x, offset.z, -offset.y))

  def local(a, b, d):
    u = span * a
    v = height * b
    bend = (u * u + v * v) / 2.47 if convex else 0
    return c - origin + x * u + y * v + n * (d - bend)

  shape = oval(48, 0.57 if convex else 0.339)
  vertices = [local(0, 0, 0)]
  for q in samples(0.25, 1, 3):
    vertices.extend(local(a * q, b * q, 0) for a, b in shape)
  faces = []
  for i in range(len(shape)):
    k = (i + 1) % len(shape)
    faces.append((0, i + 1, k + 1))
    for j in range(3):
      a = 1 + j * len(shape)
      b = a + len(shape)
      faces.append((a + i, b + i, b + k, a + k))
  mesh('Mirror' + name, vertices, faces, mat['silver'], parent, smooth=True)
  rail(
    'MirrorGasket' + name,
    [local(a, b, 0) for a, b in shape + shape[:1]],
    0.0048,
    mat['seal'],
    parent,
  )

  def casing(label, stops, key):
    closed(
      'Mirror' + label + name,
      [[local(a * w, b * h + shift, d) for a, b in shape] for d, w, h, shift in stops],
      mat[key],
      parent,
    )

  casing(
    'Rim',
    [(-0.023, 1.046, 1.098, 0), (-0.009, 1.074, 1.132, 0), (-0.004, 1.035, 1.059, 0)],
    'gasket',
  )
  if convex:
    casing(
      'Bowl',
      [
        (-0.123, 0.293, 0.282, 0.161),
        (-0.118, 0.443, 0.499, 0.134),
        (-0.1, 0.733, 0.803, 0.113),
        (-0.066, 0.976, 1.101, 0.076),
        (-0.033, 1.09, 1.174, 0.035),
        (-0.014, 1.081, 1.166, 0.027),
        (-0.011, 1.072, 1.127, 0.01),
      ],
      'coat',
    )
  else:
    casing(
      'Case',
      [
        (-0.041, 0.87, 0.848, 0),
        (-0.035, 0.946, 0.969, 0),
        (-0.024, 1.047, 1.132, 0),
        (-0.013, 1.059, 1.179, 0),
        (-0.008, 1.043, 1.105, 0),
      ],
      'grain',
    )


def build(cabin, leaves, trim, ref, m):
  m['silver'] = material('Silvering', 0x7E9299, 0.094, 0.804)
  for a, s in [('L', -1), ('R', 1)]:
    arm = leaves[a]
    closed(
      'MirrorTriangle' + a,
      [
        [
          jamb(s, z, y, d)
          for z, y in [
            (-0.691, 0.862),
            (-0.525, 0.865),
            (-0.512, 0.903),
            (-0.547, 0.965),
            (-0.587, 0.948),
            (-0.679, 0.889),
          ]
        ]
        for d in [-0.037, 0.009]
      ],
      m['gasket'],
      arm,
      soft=False,
    )
    closed(
      'MirrorInner' + a,
      [
        [(s * (x + u * w), y, z + v * h) for u, v in oval(32, 0.42)]
        for x, y, z, w, h in [
          (0.778, 0.819, -0.574, 0.058, 0.119),
          (0.774, 0.872, -0.581, 0.055, 0.116),
          (0.776, 0.901, -0.577, 0.054, 0.099),
          (0.769, 0.937, -0.564, 0.047, 0.068),
          (0.759, 0.965, -0.542, 0.032, 0.03),
        ]
      ],
      m['gasket'],
      arm,
    )
    closed(
      'ArmStalk' + a,
      [
        [(s * x, y + b * h, z + u * w) for b, u in oval(24, 0.637)]
        for x, y, z, h, w in [
          (0.772, 0.897, -0.568, 0.038, 0.08),
          (0.824, 0.898, -0.567, 0.034, 0.074),
          (0.853, 0.902, -0.551, 0.029, 0.067),
          (0.882, 0.905, -0.534, 0.027, 0.056),
          (0.917, 0.922, -0.524, 0.038, 0.047),
        ]
      ],
      m['coat'],
      arm,
    )
    silver(
      cabin,
      arm.parent,
      ref,
      (s * 0.936, 0.939, -0.469),
      (s * 0.167, -0.042, 1),
      0.097,
      0.057,
      m,
      a,
      True,
    )
  rail(
    'MirrorSupport',
    [
      glass(False, 0, 0.942),
      (0.002, 1.224, -0.235),
      (0.002, 1.207, -0.233),
      (0.002, 1.192, -0.226),
    ],
    0.011,
    m['gasket'],
    trim,
  )
  block(
    'MirrorFoot', (0, 1.242, -0.231), (0.044, 0.028, 0.034), m['grain'], trim, 0.009, (-0.435, 0, 0)
  )
  silver(cabin, cabin, ref, (0, 1.189, -0.199), (0, -0.081, 1), 0.11, 0.029, m, 'Centre', False)
