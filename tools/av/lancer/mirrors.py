"""Make the optical surface in its hinge frame so it survives door motion."""

from kit import block, material, mesh, mount, rail, sheet
from mathutils import Vector

from .section import SIDES, ring, section


def housing(key, root, m, origin, location, normal, width, height):
  center = key == 'Center'
  n = Vector(normal).normalized()
  u = Vector((n.z, 0, -n.x)).normalized()
  v = n.cross(u)
  rim = ring(width, height, 0.012 if center else 0.023, 9)

  def surface(a, b, d):
    if not center:
      a *= 1 - 1.2 * b
      b -= 0.047 * a * a / 0.09
      d -= (a * a + b * b) / (2 * 1.235)
    return Vector(location) + u * a + v * b + n * d

  def loop(scale, d):
    return [tuple(surface(a * scale, b * scale, d) - Vector(origin)) for a, b in rim]

  group = mount('MirrorCase' + key, parent=root)
  # Recessed rubber, rolled paint, then the convex front of the cap.
  if center:
    profile = [(1.10, 0.002), (1.135, -0.006), (1.104, -0.018), (0.952, -0.03)]
  else:
    profile = [
      (1.066, 0.001),
      (1.155, 0.001),
      (1.205, -0.004),
      (1.227, -0.018),
      (1.22, -0.04),
      (1.175, -0.06),
      (1.068, -0.079),
      (0.859, -0.094),
      (0.617, -0.101),
      (0.252, -0.107),
    ]
  mat = m['trim' if center else 'coat']
  shell = [loop(f, d) for f, d in profile]
  sheet('MirrorCasing' + key, shell, mat, group, wrap=True, flip=True)
  mesh('MirrorTip' + key, shell[-1], [tuple(reversed(range(len(rim))))], mat, group)
  sheet(
    'MirrorSeal' + key,
    [
      loop(f, d)
      for f, d in [(0.99, -0.004), (0.996, 0.004), (1.046, 0.006), (1.105, 0.001), (1.121, -0.005)]
    ],
    m['seal'],
    group,
    wrap=True,
    flip=True,
  )
  triangles = []
  points = [tuple(Vector(location) - Vector(origin))]
  count = len(rim)
  for j, k in enumerate((0.21, 0.479, 0.715, 0.908, 1.003)):
    base = len(points)
    points.extend(loop(k, 0.0007))
    for i in range(count):
      a = base + i
      b = base + (i + 1) % count
      triangles.append((0, a, b) if j == 0 else (a - count, a, b, b - count))
  mesh('Mirror' + key, points, triangles, m['silver'], root, smooth=True)


def build(cabin, trim, ref, hinges, doors, m):
  m['silver'] = material('Silvering', 0x94A7AF, 0.078, 0.824)
  for key, s in SIDES:
    px, pz, py = hinges[key].location
    offset = (px + ref[0], py + ref[1], -pz + ref[2])
    pivot = (s * 0.858, 0.998, -0.538)
    node = doors[key]
    section(
      'ArmStem' + key,
      [
        [(s * x, y + a, z + b) for a, b in ring(h, l, 0.009, 5)]
        for x, y, z, h, l in [
          (0.712, 0.946, -0.668, 0.038, 0.091),
          (0.741, 0.946, -0.662, 0.031, 0.086),
          (0.774, 0.945, -0.648, 0.023, 0.068),
          (0.811, 0.944, -0.631, 0.023, 0.054),
          (0.84, 0.957, -0.620, 0.026, 0.052),
        ]
      ],
      m['coat'],
      node,
      soft=True,
    )
    rail(
      'ArmSeal' + key,
      [(s * 0.755, 0.951 + a, -0.659 + b) for a, b in ring(0.031, 0.084, 0.02, 6)],
      0.003,
      m['seal'],
      node,
    )
    normal = (-0.228, 0.119, 0.966) if s > 0 else (0.456, 0.078, 0.886)
    housing(key, hinges[key], m, offset, pivot, normal, 0.084, 0.049)
  housing('Center', cabin, m, ref, (0.055, 1.248, -0.156), (0.348, -0.025, 0.937), 0.104, 0.031)
  rail(
    'MirrorStay',
    [
      (0, 1.353, -0.037),
      (0, 1.322, -0.072),
      (0.018, 1.317, -0.093),
      (0.052, 1.287, -0.153),
      (0.052, 1.252, -0.171),
    ],
    0.009,
    m['trim'],
    trim,
  )
  block('MirrorBase', (0, 1.358, -0.037), (0.092, 0.024, 0.076), m['trim'], trim, 0.008)
