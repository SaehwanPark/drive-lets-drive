"""LED repeaters in the lower third of the swept door cases. The actual
reflecting meshes belong directly to the hinge or to the driver's eye."""

from kit import block, material, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples


def glass(tag, s, origin, eye, centre, parent, m):
  direction = Vector((0.146 * s, -0.049 if s else -0.025, 1)).normalized()
  c = Vector(centre)
  normal = (direction - (c - Vector(eye)).normalized()).normalized()
  span = Vector((normal.z, 0, -normal.x)).normalized()
  up = normal.cross(span)
  offset = c - Vector(origin)
  a, b = (0.092, 0.051) if s else (0.1145, 0.0286)

  def ring(u, v, d):
    x = u * a * (1 - 0.038 * v if s else 1)
    y = v * b + (0.005 * u * s if s else 0)
    return offset + span * x + up * y + normal * (d - (x * x + y * y) / 2.47 if s else d)

  def ellipse(r, d):
    return [ring(r * u, r * v, d) for u, v in oval(56, 0.515 if s else 0.269)]

  # Decreasing radii give a consistently outward normal in the glass plane.
  sheet(
    'Mirror' + tag, [ellipse(r, 0) for r in samples(1, 0.001, 14)], m['silver'], parent, wrap=True
  )
  rail(
    'MirrorFrame' + tag,
    ellipse(1.016, -0.001) + ellipse(1.016, -0.001)[:1],
    0.004,
    m['gasket'],
    parent,
  )
  if s:
    border = [(1.04, 0.003), (1.08, 0.002), (1.113, -0.003), (1.137, -0.008), (1.169, -0.027)]
    cap = [
      (1.177, -0.024),
      (1.201, -0.038),
      (1.182, -0.055),
      (1.09, -0.084),
      (0.927, -0.105),
      (0.68, -0.124),
      (0.41, -0.131),
      (0.045, -0.135),
    ]
    sheet(
      'MirrorSkirt' + tag,
      [ellipse(r, d) for r, d in border],
      m['seal'],
      parent,
      flip=True,
      wrap=True,
    )
    shell = []
    for radius, d in cap:
      shell.append(
        [
          ring(radius * u + s * d * 0.58, radius * v - 0.12 * radius * min(0, v), d)
          for u, v in oval(56, 0.543)
        ]
      )
    sheet('MirrorShell' + tag, [row[:31] for row in shell], m['coat'], parent, flip=True)
    sheet('MirrorBelt' + tag, [row[30:] + row[:1] for row in shell], m['seal'], parent, flip=True)
    closed(
      'MirrorBack' + tag,
      [
        [ring(u * r + s * d * 0.58, v * r, d) for u, v in oval(22, 0.52)]
        for r, d in [(0.19, -0.132), (0.05, -0.135), (0.012, -0.1351)]
      ],
      m['coat'],
      parent,
    )
  else:
    shape = [
      (1.02, 0.001),
      (1.081, 0.001),
      (1.113, -0.003),
      (1.125, -0.009),
      (1.084, -0.022),
      (0.716, -0.034),
      (0.28, -0.038),
      (0.001, -0.038),
    ]
    sheet(
      'MirrorShellCentre',
      [ellipse(r, d) for r, d in shape],
      m['seal'],
      parent,
      flip=True,
      wrap=True,
    )
  return ring


def build(cabin, ref, leaves, trim, m):
  m['silver'] = material('Silvering', 0xB3C0C7, 0.078, 0.91)
  for tag, s in [('L', -1), ('R', 1)]:
    node = leaves[tag]
    pin = (s * 0.873, 0.673, -0.945)
    target = (s * 0.975, 1.044, -0.668)
    ring = glass(tag, s, pin, ref, target, node.parent, m)
    stem = [
      (0.788, 0.974, -0.869, 0.044, 0.062),
      (0.835, 0.987, -0.834, 0.051, 0.073),
      (0.881, 1.001, -0.786, 0.029, 0.049),
      (0.927, 1.005, -0.757, 0.031, 0.053),
      (0.97, 1.006, -0.731, 0.027, 0.049),
    ]
    closed(
      'ArmFoot' + tag,
      [[(s * x, y + u * w, z + v * h) for u, v in oval(32, 0.68)] for x, y, z, w, h in stem],
      m['black'],
      node,
    )

    # K11 shows three bright cells behind a continuous narrow band.
    def stripe(v, d, *, ring=ring, s=s):
      line = []
      for r, h in [
        (0.41, -0.131),
        (0.68, -0.124),
        (0.927, -0.105),
        (1.09, -0.084),
        (1.182, -0.055),
        (1.201, -0.038),
        (1.177, -0.024),
      ]:
        y = (v - 0.219) * min(1, r * 1.58)
        x = r * (1 - (abs(y) / (0.88 * r)) ** (2 / 0.543)) ** (0.543 / 2)
        line.append(ring(s * (x + h * 0.58 - d / 0.092), y, h + d))
      return line

    for title, span, d, mat in [
      ('Sleeve', 0.148, -0.0015, 'gasket'),
      ('Repeater', 0.106, -0.0024, 'graphite'),
      ('Plastic', 0.122, -0.0075, 'prism'),
    ]:
      sheet(
        'Mirror' + title + tag,
        [stripe(v, d) for v in samples(-span, span, 6)],
        m[mat],
        node.parent,
        flip=s > 0,
      )
    for j in [1, 2, 3]:
      pos = stripe(0, -0.0048)[j]
      block(
        f'MirrorLED{tag}{j}', tuple(pos), (0.006, 0.006, 0.006), m['signal'], node.parent, 0.002
      )
  glass('Centre', 0, ref, ref, (0.018, 1.333, -0.251), cabin, m)
  rail(
    'MirrorArm',
    [(0.01, 1.38, -0.333), (0.012, 1.368, -0.343), (0.023, 1.343, -0.327), (0.027, 1.33, -0.279)],
    0.0087,
    m['grain'],
    trim,
  )
  block(
    'MirrorPeg',
    (0.009, 1.385, -0.329),
    (0.047, 0.012, 0.05),
    m['seal'],
    trim,
    0.004,
    (-0.418, 0, 0),
  )
