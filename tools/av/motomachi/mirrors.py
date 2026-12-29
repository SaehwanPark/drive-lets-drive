"""Live silvering at the eye and the hinge pivots, with individual glass normals."""

from kit import block, material, rail, sheet
from mathutils import Vector
from profiles import closed, oval


def lens(cabin, door, eye, m, sgn):
  middle = sgn == 0
  if middle:
    key = 'Centre'
    pivot = eye
    origin = (0.012, 1.167, -0.277)
    aim = (0.006, -0.091, 0.995)
    w, h = 0.125, 0.035
    parent = cabin
    outer = m['temper']
  else:
    key = 'L' if sgn < 0 else 'R'
    pivot = (sgn * 0.849, 0.617, -0.709)
    origin = (sgn * 0.974, 0.982, -0.474)
    aim = (sgn * 0.126, -0.079, 0.989)
    w, h = 0.085, 0.05
    parent = door.parent
    outer = m['coat']
  center = Vector(origin) - Vector(pivot)
  ray = (Vector(eye) - Vector(origin)).normalized()
  axis = (ray + Vector(aim).normalized()).normalized()
  x = Vector((0, 1, 0)).cross(axis).normalized()
  y = axis.cross(x)

  def face(u, v, d):
    return center + x * u + y * v + axis * d

  perimeter = oval(56, 0.371 if middle else 0.536)

  # The side lenses have the same paraxial radius as the rear-view render.
  def pane(a, b):
    u = a * w
    v = b * h * (1 - 0.058 * a * sgn)
    return face(u, v, 0 if middle else -(u * u + v * v) / 2.47)

  sheet(
    'Mirror' + key,
    [
      [pane(a * r, b * r) for a, b in perimeter]
      for r in [1, 0.949, 0.82, 0.66, 0.522, 0.373, 0.23, 0.117, 0.03, 0.001]
    ],
    m['silver'],
    parent,
    wrap=True,
  )
  shell = (
    [
      (0.923, 0.918, -0.005),
      (1.036, 1.119, 0.002),
      (1.081, 1.19, 0.002),
      (1.092, 1.205, -0.006),
      (1.076, 1.159, -0.018),
      (0.996, 1.096, -0.028),
      (0.07, 0.07, -0.03),
    ]
    if middle
    else [
      (0.94, 0.92, -0.011),
      (1.005, 1.026, -0.005),
      (1.059, 1.077, 0.004),
      (1.114, 1.166, -0.003),
      (1.099, 1.159, -0.034),
      (1.017, 1.103, -0.062),
      (0.878, 0.946, -0.078),
      (0.59, 0.668, -0.093),
      (0.081, 0.115, -0.102),
    ]
  )
  closed(
    'MirrorCowl' + key,
    [
      [face(a * w * wr, b * h * hr * (1 - 0.053 * a * sgn), d) for a, b in perimeter]
      for wr, hr, d in shell
    ],
    outer,
    parent,
  )
  rail(
    'MirrorSeal' + key,
    [
      face(a * w * 1.001, b * h * (1 - 0.058 * a * sgn) * 1.01, -0.0006)
      for a, b in perimeter + [perimeter[0]]
    ],
    0.003,
    m['gasket'],
    parent,
    steps=7,
  )


def build(cabin, doors, trim, eye, m):
  m['silver'] = material('Silvering', 0x748492, 0.092, 0.719)
  lens(cabin, None, eye, m, 0)
  block(
    'MirrorFoot',
    (0.023, 1.235, -0.176),
    (0.056, 0.059, 0.048),
    m['seal'],
    trim,
    0.014,
    angles=(0.514, 0, 0),
  )
  rail(
    'MirrorNeck',
    [(0.017, 1.182, -0.294), (0.019, 1.218, -0.258), (0.022, 1.23, -0.172)],
    0.012,
    m['temper'],
    trim,
  )
  for key, s in [('L', -1), ('R', 1)]:
    door = doors[key]
    closed(
      'ArmGaiter' + key,
      [
        [(s * (x + w * u), y, z + d * v) for u, v in oval(34, 0.626)]
        for x, y, z, w, d in [
          (0.836, 0.841, -0.501, 0.031, 0.092),
          (0.863, 0.868, -0.519, 0.042, 0.097),
          (0.869, 0.882, -0.512, 0.037, 0.088),
        ]
      ],
      m['seal'],
      door,
    )
    closed(
      'ArmFin' + key,
      [
        [(s * (x + w * u), y, z + d * v) for u, v in oval(34, 0.682)]
        for x, y, z, w, d in [
          (0.853, 0.853, -0.509, 0.039, 0.086),
          (0.882, 0.877, -0.522, 0.038, 0.082),
          (0.9, 0.903, -0.539, 0.031, 0.06),
          (0.923, 0.934, -0.539, 0.038, 0.052),
          (0.934, 0.951, -0.531, 0.049, 0.048),
        ]
      ],
      m['coat'],
      door,
    )
    lens(cabin, door, eye, m, s)
