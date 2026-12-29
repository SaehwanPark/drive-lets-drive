"""Three rear views. Normals bisect the eye ray and the rearward field."""

from kit import block, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples

from .pressing import OX, OY, OZ, skin


def glass(parent, name, origin, pos, eye, m, side):
  direction = (Vector(pos) - Vector(eye)).normalized()
  rear = Vector((side * 0.111, -0.048, 1)).normalized()
  n = (rear - direction).normalized()
  horizontal = Vector((n.z, 0, -n.x)).normalized()
  vertical = n.cross(horizontal)

  def f(x, y, z=0):
    sag = (x * x + y * y) / (2 * 1.235) if side else 0
    return Vector(pos) - Vector(origin) + horizontal * x + vertical * y + n * (z - sag)

  w, h = (0.092, 0.053) if side else (0.111, 0.034)

  # A tilted outer edge, a slightly taller heel by the quarterlight.
  def xy(u, v):
    return w * (u + (side * 0.057 * v)), h * (v * (1 - 0.077 * side * u) + 0.039 * side * u)

  def rim(d, z):
    return [f(x * d, y * d, z) for x, y in [xy(u, v) for u, v in oval(56, 0.581 if side else 0.33)]]

  def row(v):
    return [
      f(*xy(u * (1 - abs(v) ** (3.44 if side else 6)) ** (0.29 if side else 0.166), v))
      for u in samples(-1, 1, 21)
    ]

  sheet('Mirror' + name, [row(v) for v in samples(-0.998, 0.998, 23)], m['argent'], parent)
  closed(
    'MirrorBody' + name,
    [
      rim(d, z)
      for d, z in (
        (0.67, -0.044 if side else -0.027),
        (0.99, -0.025),
        (1.097, -0.013),
        (1.114, -0.004),
        (1.048, -0.003),
      )
    ],
    m['seal'] if not side else m['gloss'],
    parent,
  )
  lip = rim(1.032, 0.001)
  rail('MirrorBead' + name, lip + lip[:1], 0.004, m['gasket'], parent)
  if side:

    def station(t, d, r):
      return [f(*xy(side * t, y * r + 0.04), d + r * z * 0.051) for y, z in oval(20, 0.857)]

    closed(
      'MirrorCap' + name,
      [
        station(t, d, r)
        for t, d, r in (
          (-1.033, -0.027, 0.276),
          (-0.863, -0.05, 0.752),
          (-0.48, -0.058, 1),
          (-0.006, -0.063, 1.064),
          (0.504, -0.057, 1.018),
          (0.94, -0.044, 0.744),
          (1.154, -0.033, 0.247),
        )
      ],
      m['gloss'],
      parent,
    )
    rail(
      'MirrorTell' + name,
      [
        f(*xy(side * t, -0.168), d)
        for t, d in (
          (-0.4, -0.111),
          (-0.104, -0.117),
          (0.333, -0.115),
          (0.703, -0.103),
          (0.962, -0.083),
          (1.106, -0.057),
          (1.142, -0.034),
        )
      ],
      0.0037,
      m['signal'],
      parent,
    )


def mirror_door(frame, hinge, side, key, origin, coach, m):
  glass(hinge, key, (OX * side, OY, OZ), (side * 0.964, 1.016, -0.493), origin, m, side)
  closed(
    'ArmFoot' + key,
    [
      [(side * (x + 0.013 * w), y + 0.031 * v, z) for w, v in oval(18, 0.509)]
      for z, x, y in (
        (-0.764, 0.824, 0.948),
        (-0.707, 0.835, 0.967),
        (-0.64, 0.837, 0.992),
        (-0.551, 0.833, 0.973),
        (-0.539, 0.831, 0.964),
      )
    ],
    m['seal'],
    frame,
  )
  closed(
    'ArmLink' + key,
    [
      [(x * side, y + 0.021 * u, z + 0.037 * v) for u, v in oval(18, 0.781)]
      for x, y, z in (
        (0.821, 0.964, -0.652),
        (0.863, 0.956, -0.612),
        (0.916, 0.964, -0.566),
        (0.963, 0.991, -0.545),
      )
    ],
    m['gloss'],
    frame,
  )
  # Bright insert on each fixed wing, carried just below the tooling crease.
  for index, (mat, dy, dx, left, right) in enumerate(
    [('foil', 0.023, 0.002, -1.108, -0.831), ('gloss', 0.015, 0.005, -1.047, -0.838)]
  ):
    closed(
      'FlashWing' + str(index) + key,
      [
        [(x + side * 0.0026 * u, y + dy * v * r, z) for u, v in oval(16, 0.412)]
        for f, r in ((0, 0.099), (0.264, 0.95), (0.944, 1), (1, 0.935))
        for x, y, z in [skin(side, left + (right - left) * f, 0.815, dx)]
      ],
      m[mat],
      coach,
    )


def overhead(cabin, trim, origin, m):
  glass(cabin, 'Centre', origin, (-0.018, 1.341, -0.206), origin, m, 0)
  block(
    'RainSensor', (0, 1.361, -0.254), (0.115, 0.022, 0.099), m['gasket'], trim, 0.011, (-0.37, 0, 0)
  )
  rail(
    'ArmCentre', [(0, 1.36, -0.268), (0, 1.342, -0.268), (0, 1.34, -0.221)], 0.012, m['seal'], trim
  )
