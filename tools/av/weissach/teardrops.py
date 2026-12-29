"""Aero mirrors with two different arm positions. B4, B11, B26, B55 and B56."""

from kit import block, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples

from .press import axis, over
from .roof import soffit


def optics(m, case, mount, base, origin, aim, k, s=0):
  point = Vector(base)
  n = Vector(aim).normalized()
  ex = Vector((0, 1, 0)).cross(n).normalized()
  ey = n.cross(ex)
  w, h = (0.084, 0.052) if s else (0.103, 0.029)

  def arc(a, b):
    return a * (1 - 0.5 * abs(b) ** power) ** (1 / power)

  def surface(a, b, d=0):
    # Crown at the inboard corner, flatter along the bottom. The exterior
    # mirror uses the 1.235 m radius of the live reflection projection.
    u = a * (1 - 0.083 * b) - s * 0.093 * b if s else a * (1 - 0.038 * b)
    v = b * (1 - 0.113 * s * a) - 0.103 * s * a
    return point + w * u * ex + h * v * ey + d * n

  def reflector(u, v):
    a = arc(u, v)
    b = arc(v, u)
    p = surface(a, b)
    sag = -(p - point).length_squared / (2 * 1.235) if s else 0
    return p + n * sag - Vector(origin)

  power = 2.47 if s else 5.57
  sheet(
    'MirrorGlass' + k,
    [[reflector(a, b) for a in samples(-1, 1, 26)] for b in samples(-1, 1, 17)],
    m['silver'],
    mount,
  )
  ring = oval(54, 2 / power)

  def layer(d, r, thick=1, offset=0, lift=0):
    return [surface(a * r + s * offset, b * r * thick + lift, d) for a, b in ring]

  if s:
    back = [
      layer(-0.114, 0.113, 0.92, -0.205, 0.012),
      layer(-0.11, 0.344, 1.04, -0.195, 0.016),
      layer(-0.096, 0.636, 1.04, -0.173, 0.033),
      layer(-0.072, 0.897, 1.067, -0.12, 0.046),
      layer(-0.047, 1.049, 1.073, -0.053, 0.053),
      layer(-0.026, 1.107, 1.06, -0.01, 0.044),
      layer(-0.006, 1.116, 1.031, 0, 0.018),
      layer(0.003, 1.112, 1.021),
      layer(0.007, 1.089, 1.028),
      layer(0.008, 1.061, 1.023),
    ]
  else:
    back = [
      layer(-0.036, 0.64, 0.796),
      layer(-0.033, 0.875, 0.914),
      layer(-0.026, 0.969, 1.018),
      layer(-0.014, 1.028, 1.05),
      layer(0.003, 1.026, 1.046),
      layer(0.005, 1.018, 1.044),
    ]
  # The back and rolled bead terminate on opposite sides of the pane.
  # The backing is closed *behind* the glass only.
  cap = layer(-0.009, 0.972)
  closed('MirrorShell' + k, back + [layer(-0.008, 1.013), cap], m['coat' if s else 'seal'], case)
  sheet(
    'MirrorSeal' + k,
    [
      layer(-0.009, 0.982),
      layer(0.003, 0.988),
      layer(0.006, 1.006),
      layer(0.007 if s else 0.005, 1.052 if s else 1.018, 1.03),
    ],
    m['gasket'],
    case,
    wrap=True,
    flip=True,
  )
  if s:
    line = layer(-0.002, 1.119, 1.035)
    rail('MirrorJoin' + k, [*line, line[0]], 0.00127, m['lug'], case, steps=6)


def inside(cabin, trim, m, origin, height):
  boss = soffit(height)(0, -0.216)
  x, y, z = boss
  closed(
    'MirrorGlue',
    [
      [
        (x + 0.017 * u, y - 0.836 * d + 0.549 * v * 0.019, z + 0.549 * d + 0.836 * v * 0.019)
        for u, v in oval(32)
      ]
      for d in (-0.002, 0.008)
    ],
    m['seal'],
    trim,
  )
  rail(
    'MirrorFork',
    [(x, y - 0.005, z), (x, y - 0.036, z + 0.014), (0, 1.132, -0.273), (-0.003, 1.125, -0.246)],
    0.0092,
    m['lug'],
    trim,
    steps=12,
  )
  optics(m, trim, cabin, (-0.004, 1.118, -0.224), origin, (-0.413, -0.032, 0.91), 'C')
  block(
    'MirrorLatch',
    (-0.006, 1.085, -0.228),
    (0.031, 0.011, 0.022),
    m['gasket'],
    trim,
    0.0047,
    angles=(0.375, -0.407, 0),
  )


def outside(leaf, m, k, s):
  # Further back on the passenger's side, necessary to clear the A-pillar
  # as seen across the cabin. Both move with their own door bearings.
  z = -0.497 if s < 0 else -0.365

  def section(x, y, r, f):
    return [
      (s * (x + 0.026 * u * r), y - 0.012 * u * r, z + 0.052 * v * r + f + 0.006 * u)
      for u, v in oval(28, 0.886)
    ]

  def skirt(height, r):
    rim = []
    for u, v in oval(28, 0.886):
      x, y, j = over(s, z + 0.054 * v * r + 0.006 * u, 0.424 - 0.137 * u * r)
      rim.append((x + s * 0.72 * height, y + 0.693 * height, j))
    return rim

  closed(
    'ArmPad' + k,
    [skirt(-0.004, 1), skirt(0.005, 1.04)],
    m['gasket'],
    leaf,
  )
  closed(
    'Arm' + k,
    [skirt(0.004, 0.984), skirt(0.009, 0.953)]
    + [
      section(*coords)
      for coords in [
        (0.791, 0.842, 0.884, -0.008),
        (0.796, 0.848, 0.799, -0.013),
        (0.812, 0.862, 0.78, -0.016),
        (0.832, 0.874, 0.749, -0.019),
        (0.842, 0.885, 0.733, -0.021),
        (0.851, 0.899, 0.681, -0.024),
      ]
    ],
    m['coat'],
    leaf,
  )
  bond = section(0.808, 0.859, 0.796, -0.015)
  rail('ArmGimbal' + k, bond + [bond[0]], 0.0019, m['lug'], leaf, steps=6)
  optics(
    m,
    leaf,
    leaf.parent,
    (s * 0.896, 0.912, z + 0.071),
    axis(s),
    (0.367, 0.134, 0.921) if s < 0 else (-0.524, 0.074, 0.849),
    k,
    s,
  )
