"""Visors, interior A-posts and the three rearward views in the eye frame."""

from math import pi, sin

from kit import block, material, mesh, rail, sheet
from mathutils import Vector

from .pavilion import glasspoint, head, rail_width, rear_head, tumble
from .sections import SIDES, loop, outline, point, softened, steps


def mirror(tag, at, toward, w, h, m, parent, origin, depth, radius=None):
  # Halfway vector between the eye and a road ray a little outboard.
  # Keep the centre reflector flat. The outer pair is spherical.
  n = ((origin - at).normalized() + Vector(toward).normalized()).normalized()
  right = Vector((n.z, 0, -n.x)).normalized()
  up = n.cross(right)
  location = Vector(parent['origin'])

  def p(a, b, d):
    return tuple(at - location + right * a + up * b + n * d)

  corners = softened([(-w, -h), (w, -h), (w, h), (-w, h)], h * 0.43, 7)
  rows = []
  for offset, scale, dy in [
    (-depth, 0.54, 0.59),
    (-depth * 0.907, 0.84, 0.825),
    (-depth * 0.621, 1.003, 1.041),
    (-depth * 0.342, 1.071, 1.147),
    (-0.002, 1.081, 1.157),
    (0.006, 1.066, 1.125),
    (0.007, 1.024, 1.047),
    (0.005, 1.01, 1.036),
    (-0.006, 0.97, 0.93),
  ]:
    rows.append([p(x * scale, y * dy, offset) for x, y in corners])
  sheet('MirrorCase' + tag, rows, m['cover'], parent, wrap=True)
  mesh('MirrorBack' + tag, rows[0], [tuple(range(len(corners)))[::-1]], m['brow'], parent)
  loop('MirrorSeal' + tag, rows[-2], 0.0025, m['belt'], parent)
  loop('MirrorRidge' + tag, rows[2], 0.0017, m['trim'], parent)
  points = [p(0, 0, 0.002)]
  faces = []
  size = len(corners)
  for i, v in enumerate(steps(8)[1:]):
    for j, (a, b) in enumerate(corners):
      x, y = a * v, b * v
      sag = (x * x + y * y) / (2 * radius) if radius else 0
      points.append(p(x, y, 0.002 - sag))
      u = 1 + i * size + j
      k = 1 + i * size + (j + 1) % size
      faces.append((0, u, k) if not i else (u - size, u, k, k - size))
  mesh('MirrorSilver' + tag, points, faces, m['silver'], parent, smooth=True)


def reflections(cabin, eye, doors, m, trim):
  eye = Vector(eye)
  m['silver'] = material('Silvering', 0x8196A1, 0.137, 0.843)
  cabin['origin'] = tuple(eye)
  road = Vector((0.011, 1.209, -0.397))
  mirror('Inside', road, (0, -0.045, 1), 0.111, 0.031, m, cabin, eye, 0.038)
  rail(
    'MirrorStay',
    [(0.01, 1.209, -0.415), (0.012, 1.233, -0.419), (0.012, 1.274, -0.316), (0.012, 1.282, -0.213)],
    0.008,
    m['brow'],
    trim,
  )
  block('MirrorFoot', (0.01, 1.274, -0.215), (0.057, 0.017, 0.053), m['cover'], trim, 0.006)
  block('MirrorTab', (0.012, 1.169, -0.402), (0.03, 0.012, 0.019), m['cover'], trim, 0.005)
  for s, side in SIDES:
    door = doors[side]
    pivot = door.parent
    # Pivot stays directly under Cabin, with an inverse path back to
    # road coordinates for the steel and door pad. The glass rotates
    # with the handle. rearViews uses the vertex positions at rest.
    origin = Vector((-door.location.x, -door.location.z, door.location.y))
    position = origin - eye
    pivot.parent = cabin
    pivot.location = (position.x, -position.z, position.y)
    pivot['origin'] = tuple(origin)
    pos = Vector((s * 0.852, 0.899, -0.483))
    mirror(side, pos, (s * 0.145, -0.014, 1), 0.091, 0.054, m, pivot, eye, 0.092, 1.235)
    points = [
      (s * (tumble(y, z) - 0.024), y, z)
      for y, z in [(0.819, -0.725), (0.965, -0.498), (0.831, -0.493)]
    ]
    outline('MirrorSail' + side, points, (s * 0.046, 0, 0), m['brow'], door, 0.009)
    rail(
      'Arm' + side,
      [
        (s * 0.703, 0.866, -0.586),
        (s * 0.754, 0.871, -0.564),
        (s * 0.802, 0.885, -0.547),
        (s * 0.853, 0.893, -0.528),
      ],
      0.022,
      m['cover'],
      door,
      steps=16,
    )


def lining(m, trim):
  m['pillar'] = material('Stone felt', 0x554540, 0.815, 0.012, 0x13110F)
  m['pillar'].use_backface_culling = False
  rows = []
  for t in steps(18):
    row = []
    for u in steps(38, -1, 1):
      _, y, z = point(head(u), rear_head(u), t)
      row.append(
        (
          (rail_width(z) - 0.031) * u,
          y - 0.009 + 0.024 * sin(pi * t) - 0.018 * u**8,
          z + 0.026 * (1 - 2 * t),
        )
      )
    rows.append(row)
  sheet('Headcloth', rows, m['pillar'], trim)
  rail(
    'WindscreenCap', [(x, y - 0.012, z) for x, y, z in rows[0]], 0.017, m['pillar'], trim, steps=16
  )
  rail(
    'HeadclothLip', [(x, y - 0.011, z) for x, y, z in rows[-1]], 0.016, m['pillar'], trim, steps=16
  )
  block('DomeLight', (0, 1.295, 0.423), (0.122, 0.021, 0.072), m['crown'], trim, 0.009)
  block('DomeLens', (0, 1.284, 0.423), (0.085, 0.007, 0.055), m['milk'], trim, 0.002)
  for s, side in SIDES:
    rail(
      'SideRail' + side, [r[0 if s < 0 else -1] for r in rows], 0.024, m['pillar'], trim, steps=16
    )
    block(
      'SunShade' + side,
      (s * 0.32, 1.273, 0.001),
      (0.395, 0.022, 0.157),
      m['pillar'],
      trim,
      0.009,
      (0, 0, -0.038 * s),
    )
    for i, x in enumerate([0.164, 0.474]):
      block(
        'Clip' + side + str(i),
        (s * x, 1.266, -0.073),
        (0.046, 0.02, 0.027),
        m['crown'],
        trim,
        0.009,
      )
    inner = []
    for v in steps(19):
      u, y, z = glasspoint(False, s * 0.995, v)
      h, t = point((0.803, -0.706), (1.276, -0.05), v)
      x = tumble(h, t)
      inner.append(
        [
          (u, y, z),
          (u - s * 0.029, y - 0.019, z + 0.024),
          (s * (x - 0.051), h - 0.021, t - 0.005),
          (s * (x - 0.037), h, t),
          (s * (x - 0.002), h, t),
        ]
      )
    sheet('AGarnish' + side, inner, m['pillar'], trim)
    rail('SideRubber' + side, [r[-2] for r in inner], 0.009, m['cover'], trim)
    rail('ASeal' + side, [r[1] for r in inner], 0.005, m['crown'], trim)
    rail(
      'BPad' + side,
      [
        (s * 0.641, 0.547, 0.709),
        (s * 0.653, 0.857, 0.697),
        (s * 0.604, 1.12, 0.64),
        (s * 0.565, 1.262, 0.572),
      ],
      0.034,
      m['pillar'],
      trim,
    )
    rail(
      'RearSeal' + side,
      [
        (s * (tumble(y, z) - 0.035), y, z)
        for y, z in [point((0.881, 1.776), (1.25, 0.916), u) for u in steps(23)]
      ],
      0.027,
      m['pillar'],
      trim,
    )
  # Wiper pivots and metal blades stop just above the black screen seal.
  for j, (start, mid, stop) in enumerate([(-0.131, -0.376, -0.833), (0.706, 0.392, -0.019)]):

    def p(x, v):
      x, y, z = glasspoint(False, x, v)
      return (x, y + 0.007, z - 0.007)

    rail(
      'Blade' + str(j),
      [p(x, 0.049 + j * 0.024) for x in steps(18, stop, mid + 0.237)],
      0.005,
      m['belt'],
      trim,
      steps=10,
    )
    rail(
      'Wiper' + str(j),
      [p(start, 0.016), p(start - 0.07, 0.045), p(mid, 0.065 + j * 0.023)],
      0.006,
      m['brow'],
      trim,
    )
    block('Stud' + str(j), p(start, 0.017), (0.024, 0.025, 0.028), m['brow'], trim, 0.008)
