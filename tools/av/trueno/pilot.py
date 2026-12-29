"""A helmeted hill driver. Directions and bone lengths are in the eye frame."""

from math import cos, sin, tau

from kit import block, lathe, material, mesh, mount, rail, sheet
from mathutils import Matrix, Vector

from .sections import SIDES, loop, steps


def skin(name, rings, mat, root):
  mat.use_backface_culling = False
  sheet(name, rings, mat, root, wrap=True)
  for i, r in enumerate((rings[0], rings[-1])):
    mesh(name + 'Closure' + str(i), r, [tuple(range(len(r)))], mat, root)


def contour(name, rows, mat, root):
  rings = []
  for x, y, z, w, d in rows:
    rings.append([(x + w * cos(a), y, z + d * sin(a)) for a in steps(36, 0, tau)[:-1]])
  skin(name, rings, mat, root)


def cloth(name, start, end, profile, material, node):
  vector = Vector(end) - Vector(start)
  direction = vector.normalized()
  up = direction.orthogonal().normalized()
  cross = direction.cross(up)
  rings = []
  for t, r in profile:
    row = []
    for a in steps(20, 0, tau)[:-1]:
      rad = r * (1 + 0.031 * cos(6 * a + 1.3 * t) + 0.019 * sin(a * 3 - t))
      p = vector * t + rad * (up * cos(a) + cross * sin(a))
      row.append(tuple(p))
    rings.append(row)
  skin(name, rings, material, node)


def helmet(hip, m):
  head = mount('Look', (0, -0.125, 0.024), hip)

  def volume(y, w, d, offset):
    return [(w * cos(a), y, offset + d * sin(a)) for a in steps(52, 0, tau)[:-1]]

  rings = [
    volume(*r)
    for r in [
      (-0.019, 0.066, 0.116, -0.034),
      (-0.012, 0.087, 0.131, -0.035),
      (0.012, 0.099, 0.142, -0.035),
      (0.058, 0.11, 0.145, -0.019),
      (0.141, 0.116, 0.131, -0.008),
      (0.177, 0.099, 0.116, 0),
      (0.202, 0.078, 0.092, 0),
      (0.219, 0.046, 0.053, 0),
      (0.223, 0.015, 0.024, 0),
    ]
  ]
  skin('Helmet', rings, m['shell'], head)
  loop('NeckSeal', rings[1], 0.007, m['belt'], head)
  for i, y in enumerate((0.032, 0.042)):
    loop('SpeedRing' + str(i), volume(y, 0.11, 0.145, -0.024), 0.0027, m['brick'], head)
  rows = []
  for t in steps(10):
    row = []
    for a in steps(32, -1.377, 1.377):
      row.append(
        (
          (0.119 - 0.009 * t) * sin(a),
          0.071 + 0.091 * t + 0.009 * a * a,
          -0.007 - (0.17 - 0.022 * t) * cos(a),
        )
      )
    rows.append(row)
  m['shield'].use_backface_culling = False
  sheet('Shield', rows, m['shield'], head)
  for j, row in enumerate([rows[0], rows[-1]]):
    rail('VisorEdge' + str(j), row, 0.0047, m['brow'], head)
  for s, side in SIDES:
    lathe(
      'VisorPost' + side,
      [(-0.011, 0.002), (-0.01, 0.019), (0.008, 0.021), (0.012, 0.018), (0.012, 0.002)],
      m['dark'],
      head,
      center=(s * 0.109, 0.133, -0.035),
      steps=24,
    )
    block('Click' + side, (s * 0.122, 0.133, -0.035), (0.005, 0.021, 0.008), m['raw'], head, 0.002)
  for j in range(5):
    block(
      'Chin' + str(j),
      ((j - 2) * 0.011, 0.015, -0.177),
      (0.005, 0.016, 0.009),
      m['belt'],
      head,
      0.002,
    )


def torso(pilot, m):
  hip = mount('Hip', parent=pilot)
  # The head and jacket are present only outside. Wrist, steering
  # wheel, seat and shifter all remain in the driver's view.
  contour(
    'Suit',
    [
      (0, -0.706, 0.015, 0.15, 0.098),
      (0, -0.631, -0.009, 0.173, 0.112),
      (0, -0.544, -0.054, 0.152, 0.11),
      (0, -0.449, -0.067, 0.143, 0.128),
      (0, -0.436, -0.063, 0.145, 0.127),
      (0, -0.403, -0.061, 0.143, 0.126),
      (0, -0.314, -0.046, 0.158, 0.124),
      (0, -0.249, -0.032, 0.197, 0.105),
      (0, -0.211, -0.024, 0.207, 0.092),
      (0, -0.181, -0.024, 0.165, 0.077),
      (0, -0.156, -0.017, 0.082, 0.073),
      (0, -0.114, -0.018, 0.058, 0.052),
    ],
    m['uniform'],
    hip,
  )
  rail(
    'Zip',
    [
      (0, -0.566, -0.162),
      (0, -0.466, -0.197),
      (0, -0.309, -0.168),
      (0, -0.211, -0.119),
      (0, -0.157, -0.091),
    ],
    0.004,
    m['cover'],
    hip,
  )
  for s, side in SIDES:
    rail(
      'SuitLine' + side,
      [(s * 0.069, -0.155, -0.049), (s * 0.11, -0.175, -0.072), (s * 0.168, -0.206, -0.079)],
      0.007,
      m['panel'],
      hip,
    )
    hip0 = (s * 0.103, -0.634, -0.011)
    knee = (s * 0.117, -0.566, -0.412)
    ankle = (s * 0.132, -0.827, -0.711)
    clothed = mount('Knee' + side, knee, hip)
    cloth(
      'Thigh' + side,
      knee,
      hip0,
      [(-0.09, 0.054), (0.04, 0.074), (0.39, 0.083), (0.91, 0.092), (1, 0.065)],
      m['uniform'],
      clothed,
    )
    cloth(
      'Shin' + side,
      knee,
      ankle,
      [(-0.066, 0.056), (0.107, 0.069), (0.4, 0.06), (0.82, 0.046), (0.97, 0.044)],
      m['uniform'],
      clothed,
    )
    block(
      'Shoes' + side, ankle, (0.094, 0.127, 0.181), m['seat'], hip, 0.038, (0.427, 0, -s * 0.145)
    )
  belt = [
    (0.27, -0.082, 0.195),
    (0.193, -0.172, 0.005),
    (0.155, -0.195, -0.085),
    (0.057, -0.294, -0.165),
    (-0.043, -0.423, -0.194),
    (-0.129, -0.571, -0.148),
    (-0.219, -0.723, -0.036),
  ]
  sheet(
    'Restraint',
    [[(x - 0.021, y + 0.012, z), (x + 0.021, y - 0.012, z)] for x, y, z in belt],
    m['seat'],
    hip,
  )
  lathe(
    'Neck',
    [
      (-0.175, 0.012),
      (-0.175, 0.056),
      (-0.151, 0.061),
      (-0.124, 0.063),
      (-0.11, 0.045),
      (-0.11, 0.008),
    ],
    m['seat'],
    hip,
    axis=1,
    center=(0, 0, 0.008),
    steps=28,
  )
  helmet(hip, m)


def glove(s, side, m, grip):
  # Palm faces the rim. The thumb wraps to the inside and four jointed
  # fingers close on the outside return, away from the horizontal spoke.
  contour(
    'Palm' + side,
    [
      (s * 0.029, -0.052, 0.069, 0.025, 0.02),
      (s * 0.024, -0.043, 0.056, 0.032, 0.025),
      (s * 0.017, -0.019, 0.043, 0.038, 0.028),
      (s * 0.012, 0.022, 0.037, 0.042, 0.023),
      (s * 0.013, 0.039, 0.032, 0.035, 0.021),
      (s * 0.014, 0.044, 0.027, 0.027, 0.015),
      (s * 0.014, 0.046, 0.026, 0.016, 0.009),
    ],
    m['hide'],
    grip,
  )
  contour(
    'Backpatch' + side,
    [
      (s * 0.021, -0.025, 0.064, 0.018, 0.007),
      (s * 0.02, -0.018, 0.066, 0.027, 0.007),
      (s * 0.016, 0.014, 0.059, 0.027, 0.008),
      (s * 0.011, 0.024, 0.053, 0.022, 0.008),
      (s * 0.009, 0.03, 0.05, 0.013, 0.006),
      (s * 0.008, 0.032, 0.048, 0.008, 0.003),
    ],
    m['panel'],
    grip,
  )
  rail(
    'Braid' + side,
    [(s * 0.028, -0.031, 0.073), (s * 0.02, -0.008, 0.073), (s * 0.01, 0.024, 0.062)],
    0.0024,
    m['stripe'],
    grip,
  )
  fingers = mount('Fold' + side, (s * 0.036, 0, 0.03), grip)
  for i, (h, l) in enumerate([(0.032, 0.044), (0.012, 0.049), (-0.008, 0.046), (-0.026, 0.036)]):
    k = side + str(i)
    a = [
      (s * 0.002, h, 0.006),
      (s * 0.006, h, -0.002),
      (s * 0.005, h, -0.026),
      (-s * 0.002, h, -l),
      (-s * 0.018, h, -l - 0.008),
      (-s * 0.028, h, -l - 0.007),
    ]
    rail('Finger' + k, a, 0.0101 - 0.00035 * i, m['hide'], fingers, steps=14)
    block('Nail' + k, (-s * 0.027, h, -l - 0.007), (0.021, 0.017, 0.017), m['pad'], fingers, 0.007)
    rail(
      'Break' + k,
      [(s * 0.014, h - 0.005, -0.006), (s * 0.015, h + 0.005, -0.007)],
      0.0013,
      m['panel'],
      fingers,
      steps=6,
    )
  rail(
    'GloveThumb' + side,
    [
      (-s * 0.008, 0.003, 0.045),
      (-s * 0.023, 0.012, 0.032),
      (-s * 0.023, 0.034, 0.021),
      (-s * 0.023, 0.045, 0.005),
      (-s * 0.017, 0.051, -0.006),
    ],
    0.013,
    m['pad'],
    grip,
    steps=14,
  )
  rail(
    'ThumbSeam' + side,
    [(-s * 0.012, 0.004, 0.057), (-s * 0.022, 0.014, 0.046), (-s * 0.027, 0.041, 0.026)],
    0.0018,
    m['hide'],
    grip,
    steps=7,
  )
  for i in range(4):
    block(
      'Eyelet' + side + str(i),
      (s * 0.0415, 0.018 - i * 0.009, 0.051 + i * 0.0024),
      (0.004, 0.004, 0.003),
      m['belt'],
      grip,
      0.0014,
    )
  for j, d in enumerate([-0.017, 0.017]):
    rail(
      'PipingGlove' + side + str(j),
      [
        (s * (0.023 + d), -0.027, 0.071),
        (s * (0.021 + d), -0.014, 0.073),
        (s * (0.012 + d), 0.013, 0.065),
        (s * (0.012 + 0.79 * d), 0.023, 0.06),
        (s * (0.01 + 0.63 * d), 0.027, 0.055),
      ],
      0.0012,
      m['pad'],
      grip,
      steps=7,
    )
    for i in range(5):
      block(
        'Saddle' + side + str(j) + str(i),
        (s * (0.021 + d - i * 0.002), -0.015 + i * 0.007, 0.0735 - i * 0.00185),
        (0.0014, 0.0041, 0.0016),
        m['hide'],
        grip,
        0,
        (-0.31, 0, 0.227 * s),
      )
  return mount('Wrist' + side, (s * 0.026, -0.035, 0.064), grip)


def driver(cabin, spec, m):
  pilot = mount('Pilot', parent=cabin)
  m.update(
    uniform=material('Bottle green', 0x243339, 0.784, 0.013, 0x0F1519),
    shell=material('Helmet lacquer', 0x8C8274, 0.274, 0.218, 0x1E1C18),
    shield=material('Black visor', 0x222734, 0.153, 0.588, 0x0E1114),
    hide=material('Buckskin', 0x887359, 0.701, 0.014, 0x423322),
    panel=material('Shoulder', 0x324249, 0.708, 0.021, 0x1F2C30),
    stripe=material('Ecru', 0xC1B39D, 0.616, 0.059, 0x584522),
    pad=material('Goat hide', 0x77604D, 0.624, 0.018, 0x41291C),
  )
  torso(pilot, m)
  rake = mount('ArmHub', (0, -spec['drop'], -0.405), pilot)
  rake.rotation_euler[0] = -0.302
  for s, side in SIDES:
    angle = 0.357
    center = Vector((s * spec['rim'] * cos(angle), spec['rim'] * sin(angle), 0))
    grip = mount('Grip' + side, center, rake)
    grip.rotation_euler[1] = -s * angle
    wrist = glove(s, side, m, grip)
    # Unit-length rotations on each bone at rest. Solve the other poses
    # from the exported joint centres rather than fitting the model to a pose.
    v = Vector((wrist.location.x, wrist.location.z, -wrist.location.y))
    v.rotate(Matrix.Rotation(s * angle, 3, 'Z'))
    v += center
    v.rotate(Matrix.Rotation(-0.302, 3, 'X'))
    v += Vector((0, -spec['drop'], -0.405))
    shoulder = (s * 0.173, -0.231, -0.011)
    elbow = (s * 0.247, -0.489, -0.09)
    upper = mount('Upper' + side, shoulder, pilot)
    fore = mount('Fore' + side, elbow, pilot)
    cloth(
      'Bicep' + side,
      shoulder,
      elbow,
      [
        (-0.184, 0.04),
        (-0.122, 0.066),
        (0.085, 0.083),
        (0.248, 0.08),
        (0.528, 0.067),
        (0.693, 0.064),
        (0.708, 0.067),
        (0.834, 0.058),
        (0.91, 0.063),
        (1.06, 0.044),
        (1.087, 0.026),
      ],
      m['uniform'],
      upper,
    )
    cloth('ArmStripe' + side, shoulder, elbow, [(0.12, 0.084), (0.22, 0.083)], m['panel'], upper)
    cloth(
      'Sleeve' + side,
      elbow,
      v,
      [
        (-0.124, 0.031),
        (-0.064, 0.052),
        (0.132, 0.067),
        (0.311, 0.064),
        (0.47, 0.057),
        (0.656, 0.051),
        (0.714, 0.052),
        (0.757, 0.047),
        (0.8, 0.051),
        (0.93, 0.04),
        (1.02, 0.032),
      ],
      m['uniform'],
      fore,
    )
    cloth(
      'Cuff' + side,
      elbow,
      v,
      [
        (0.792, 0.047),
        (0.815, 0.051),
        (0.828, 0.052),
        (0.91, 0.049),
        (0.923, 0.047),
        (0.931, 0.044),
        (0.943, 0.046),
        (0.96, 0.044),
        (0.967, 0.042),
        (0.977, 0.043),
        (1.013, 0.036),
        (1.023, 0.032),
      ],
      m['panel'],
      fore,
    )
    cloth('CuffBraid' + side, elbow, v, [(0.859, 0.052), (0.887, 0.051)], m['stripe'], fore)
  return pilot
