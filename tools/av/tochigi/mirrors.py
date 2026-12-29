"""Door glasses relative to the hinge pin, centre plane relative to the driver's eye."""

from kit import block, material, mesh, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples


def pane(name, root, origin, ref, center, out, w, h, m, flat=False):
  p = Vector(center)
  n = (Vector(out).normalized() - (p - Vector(ref)).normalized()).normalized()
  right = Vector((n.z, 0, -n.x)).normalized()
  up = n.cross(right)
  base = p - Vector(origin)

  def point(x, y, d):
    u = x * w
    v = y * h
    return base + right * u + up * v + n * (d if flat else d - (u * u + v * v) / 2.47)

  rim = oval(44, 0.30 if flat else 0.633)

  def loop(r, d):
    return [point(x * r, y * r, d) for x, y in rim]

  # Equal rings approximate the convex reflected rays used by rearViews.
  verts = [base]
  faces = []
  count = len(rim)
  for k, r in enumerate(samples(0.143, 1, 6)):
    start = len(verts)
    verts.extend(loop(r, 0))
    for j in range(count):
      a = start + j
      b = start + (j + 1) % count
      faces.append((0, a, b) if k == 0 else (a - count, a, b, b - count))
  mesh('Mirror' + name, verts, faces, m['silver'], root, smooth=True)
  rail('MirrorRing' + name, loop(1.015, -0.001) + loop(1.015, -0.001)[:1], 0.0044, m['seal'], root)
  shell = [
    (1.02, 0.001),
    (1.07, 0),
    (1.11, -0.005),
    (1.14, -0.011),
    (1.148, -0.019),
    (1.12, -0.036),
    (0.995, -0.06),
    (0.767, -0.088),
    (0.402, -0.106),
    (0.107, -0.11),
  ]
  if flat:
    shell = [
      (1.022, 0.002),
      (1.096, 0.002),
      (1.124, -0.004),
      (1.116, -0.01),
      (0.987, -0.031),
      (0.345, -0.044),
    ]
  sheet(
    'MirrorCover' + name,
    [loop(r, d) for r, d in shell],
    m['seal'] if flat else m['coat'],
    root,
    flip=True,
    wrap=True,
  )
  mesh(
    'MirrorCap' + name,
    loop(*shell[-1]),
    [tuple(reversed(range(count)))],
    m['seal'] if flat else m['coat'],
    root,
  )


def build(cabin, ref, trim, doors, m):
  m['silver'] = material('Silvering', 0x9BAEB5, 0.092, 0.816)
  for lab, s in [('L', -1), ('R', 1)]:
    door = doors[lab]
    p = (s * 0.794, 0.54, -0.779)
    pane(
      lab, door.parent, p, ref, (s * 0.905, 0.838, -0.513), (s * 0.167, -0.054, 1), 0.087, 0.049, m
    )
    closed(
      'Arm' + lab,
      [
        [(s * (x + 0.037 * a), y, z + 0.052 * b) for a, b in oval(18, 0.727)]
        for x, y, z in [
          (0.742, 0.742, -0.574),
          (0.789, 0.777, -0.559),
          (0.853, 0.802, -0.557),
          (0.869, 0.823, -0.56),
        ]
      ],
      m['coat'],
      door,
    )
    block(
      'ArmPad' + lab,
      (s * 0.78, 0.768, -0.579),
      (0.086, 0.019, 0.121),
      m['black'],
      door,
      0.007,
      (0, 0.141 * s, -0.27 * s),
    )
  pane('Centre', cabin, ref, ref, (0.058, 1.033, -0.498), (0.009, -0.032, 1), 0.108, 0.027, m, True)
  rail(
    'MirrorSupport',
    [
      (0.046, 1.084, -0.424),
      (0.046, 1.078, -0.466),
      (0.049, 1.057, -0.525),
      (0.058, 1.043, -0.537),
    ],
    0.009,
    m['dark'],
    trim,
  )
  block(
    'MirrorFoot',
    (0.046, 1.085, -0.424),
    (0.049, 0.017, 0.053),
    m['seal'],
    trim,
    0.006,
    (-0.348, 0, 0),
  )
