"""Tall fixed shoulder pad and separate head cushion over two harness openings."""

from kit import block, material, mount, rail, sheet

from .section import SIDES, at, mix, ring, section, steps


def cushion(root, m, key):
  center = mount('Cushion' + key, parent=root)
  for i, s in SIDES:
    block(
      'SeatTrack' + i + key, (s * 0.169, 0.317, 0.135), (0.043, 0.051, 0.51), m['dark'], root, 0.007
    )
    block(
      'Runner' + i + key, (s * 0.169, 0.346, 0.095), (0.036, 0.035, 0.476), m['rim'], root, 0.009
    )
  block(
    'Squab' + key,
    (0, 0.379, 0.114),
    (0.469, 0.085, 0.524),
    m['seat'],
    center,
    0.047,
    (-0.046, 0, 0),
  )
  rows = []
  for z, y, w in [
    (-0.154, 0.454, 0.152),
    (-0.148, 0.478, 0.164),
    (-0.123, 0.493, 0.172),
    (-0.04, 0.487, 0.175),
    (0.014, 0.472, 0.174),
    (0.082, 0.461, 0.162),
    (0.195, 0.452, 0.156),
    (0.286, 0.455, 0.15),
    (0.328, 0.467, 0.154),
  ]:
    rows.append([(w * u, y - 0.017 * (1 - u * u), z) for u in steps(-1, 1, 20)])
  sheet('Thigh' + key, rows, m['insert'], center, flip=True)
  for j, s in SIDES:
    tag = key + j
    shape = []
    for z, x, w, h, base in [
      (-0.146, 0.19, 0.042, 0.486, 0.407),
      (-0.128, 0.207, 0.054, 0.524, 0.394),
      (-0.076, 0.211, 0.065, 0.553, 0.384),
      (0.03, 0.207, 0.067, 0.558, 0.379),
      (0.183, 0.204, 0.063, 0.523, 0.372),
      (0.253, 0.209, 0.058, 0.512, 0.369),
      (0.325, 0.192, 0.061, 0.535, 0.374),
      (0.348, 0.177, 0.053, 0.5, 0.383),
    ]:
      shape.append(
        [
          (s * (x + w * k), mix(base, h, v), z)
          for k, v in [
            (-1, 0.214),
            (-0.92, 0.523),
            (-0.764, 0.747),
            (-0.401, 0.931),
            (-0.155, 0.994),
            (0.14, 1),
            (0.517, 0.95),
            (0.789, 0.803),
            (0.936, 0.466),
            (1, 0.208),
            (0.821, 0.05),
            (0.474, 0),
            (-0.463, 0.024),
          ]
        ]
      )
    section('ThighBolster' + tag, shape, m['blue'], center, soft=True)
    rail('SquabPiping' + tag, [r[3] for r in shape], 0.00165, m['cord'], center)
    for n in range(3):
      z = -0.017 + n * 0.171
      rail(
        'Quilt' + tag + str(n),
        [
          (s * x, 0.488 - z * 0.144 - 0.017 * (1 - (x / 0.17) ** 2), z)
          for x in steps(0.115, 0.183, 9)
        ],
        0.0013,
        m['trim'],
        center,
      )


BACK = [
  (0.425, 0.328, 0.183),
  (0.53, 0.315, 0.201),
  (0.636, 0.324, 0.207),
  (0.768, 0.349, 0.201),
  (0.853, 0.368, 0.196),
  (0.92, 0.385, 0.201),
  (0.982, 0.407, 0.174),
  (1.033, 0.415, 0.149),
  (1.129, 0.439, 0.132),
  (1.191, 0.458, 0.109),
  (1.228, 0.469, 0.069),
  (1.235, 0.474, 0.034),
]


def back(root, m, key):
  rows = []
  for h in steps(0.428, 1.235, 42):
    z, w = at(h, BACK)
    rows.append(
      [
        (x * w, h, z + v)
        for x, v in [
          (0, 0.076),
          (0.743, 0.068),
          (0.929, 0.055),
          (1, 0.023),
          (0.94, -0.016),
          (0.722, -0.035),
          (0, -0.023),
          (-0.722, -0.035),
          (-0.94, -0.016),
          (-1, 0.023),
          (-0.929, 0.055),
          (-0.743, 0.068),
        ]
      ]
    )
  # Three padded sections leave an actual belt passage under the headrest.
  section('Shoulder' + key, rows[:30], m['blue'], root, soft=True)
  section('Headrest' + key, rows[33:], m['blue'], root, soft=True)
  block('NeckPad' + key, (0, 0.986, 0.421), (0.247, 0.031, 0.101), m['blue'], root, 0.012)
  block('UpperPad' + key, (0, 1.061, 0.44), (0.225, 0.032, 0.103), m['blue'], root, 0.012)
  block(
    'BeltPost' + key,
    (0, 1.024, 0.437),
    (0.025, 0.097, 0.107),
    m['seat'],
    root,
    0.011,
    (-0.16, 0, 0),
  )
  for name, s in SIDES:
    ident = key + name
    block(
      'Neck' + ident,
      (s * 0.123, 1.025, 0.43),
      (0.056, 0.105, 0.111),
      m['blue'],
      root,
      0.027,
      (-0.18, 0, 0.186 * s),
    )
    # Rounded overmould around the pair of slots, including a return
    # surface visible at an oblique angle through the rear door.
    edge = ring(0.046, 0.028, 0.023, 7)
    loops = [
      [
        (s * 0.056 + x, 1.024 + y * f, 0.43 + 0.21 * y + q)
        for x, y in [(x * f, y) for x, y in edge]
      ]
      for f, q in [
        (1.26, -0.053),
        (1.196, -0.066),
        (1.02, -0.064),
        (1, -0.05),
        (1, 0.061),
        (1.22, 0.065),
      ]
    ]
    sheet('BeltLip' + ident, loops, m['trim'], root, wrap=True)
    rail('Harness' + ident, loops[1] + loops[1][:1], 0.003, m['seal'], root)
    wing = []
    for h, x, w, z, e in [
      (0.445, 0.195, 0.027, 0.303, 0.061),
      (0.49, 0.213, 0.053, 0.284, 0.093),
      (0.595, 0.212, 0.063, 0.25, 0.121),
      (0.684, 0.219, 0.061, 0.229, 0.116),
      (0.762, 0.223, 0.064, 0.247, 0.119),
      (0.846, 0.209, 0.08, 0.281, 0.113),
      (0.906, 0.197, 0.072, 0.319, 0.103),
      (0.976, 0.168, 0.058, 0.369, 0.084),
      (1.034, 0.121, 0.036, 0.414, 0.044),
    ]:
      wing.append(
        [
          (s * (x + w * k), h, z + e * v)
          for k, v in [
            (-0.95, 0.607),
            (-0.84, -0.27),
            (-0.59, -0.65),
            (-0.283, -0.844),
            (0.044, -0.863),
            (0.439, -0.745),
            (0.789, -0.418),
            (1, 0.031),
            (0.903, 0.79),
            (0.67, 1.249),
            (0.143, 1.436),
            (-0.526, 1.154),
          ]
        ]
      )
    section('ChestPad' + ident, wing, m['blue'], root, soft=True)
    rail('Braid' + ident, [r[4] for r in wing], 0.002, m['cord'], root)
    rail('OuterSeam' + ident, [r[8] for r in wing], 0.0017, m['trim'], root)
    rail(
      'ShoulderSeam' + ident,
      [(s * (w * 0.85), h, z - 0.026) for h, z, w in BACK[6:]],
      0.00125,
      m['cord'],
      root,
    )
  rows = []
  for h in steps(0.453, 0.97, 32):
    z, w = at(h, BACK)
    rows.append([(u * w * 0.87, h, z - 0.026 - 0.023 * u * u) for u in steps(-1, 1, 22)])
  sheet('SuedePad' + key, rows, m['insert'], root, flip=True)
  for i in (5, 14, 26, 31):
    rail('BarTack' + key + str(i), rows[i], 0.0023, m['seat'], root)
  for i, h in enumerate((0.804, 0.893, 0.91)):
    z, w = at(h, BACK)
    rail(
      'CushionSeam' + key + str(i),
      [(w * u, h, z - 0.026 - 0.029 * u * u) for u in steps(-0.845, 0.845, 22)],
      0.0015,
      m['trim'],
      root,
    )


def rear(room, m):
  root = mount('RearSeat', parent=room)
  for i, (x, w, mat) in enumerate(
    [
      (-0.529, 0.062, 'blue'),
      (-0.368, 0.272, 'insert'),
      (0, 0.471, 'blue'),
      (0.368, 0.272, 'insert'),
      (0.529, 0.062, 'blue'),
    ]
  ):
    key = str(i)
    profile = []
    for z, h in [
      (0.67, 0.428),
      (0.699, 0.471),
      (0.757, 0.49),
      (0.917, 0.466),
      (1.024, 0.476),
      (1.138, 0.463),
    ]:
      profile.append(
        [(x + a, h + y - 0.052, z) for a, y in ring(w * 0.505, 0.066, min(0.043, w * 0.29), 5)]
      )
    section('Bench' + key, profile, m[mat], root, soft=True)
    block(
      'BenchBack' + key,
      (x, 0.745, 1.162),
      (w * 1.023, 0.632, 0.188),
      m[mat],
      root,
      min(w * 0.34, 0.032),
      (0.355, 0, 0),
    )
  for key, s in SIDES:
    block(
      'Rest' + key,
      (s * 0.398, 1.033, 1.285),
      (0.231, 0.175, 0.149),
      m['blue'],
      root,
      0.05,
      (0.243, 0, 0),
    )
    rail(
      'Latch' + key, [(s * 0.192, 0.437, 0.957), (s * 0.177, 0.494, 0.943)], 0.012, m['trim'], root
    )
    block('Socket' + key, (s * 0.177, 0.493, 0.943), (0.044, 0.042, 0.055), m['seal'], root, 0.012)
    block('Release' + key, (s * 0.177, 0.515, 0.943), (0.024, 0.003, 0.022), m['caliper'], root)
    sheet(
      'Belt' + key,
      [
        [(x - 0.021, y, z), (x + 0.021, y, z)]
        for x, y, z in [
          (s * 0.216, 0.49, 0.925),
          (s * 0.329, 0.705, 1.03),
          (s * 0.507, 0.93, 1.115),
          (s * 0.546, 1.063, 1.179),
          (s * 0.546, 1.079, 1.259),
          (s * 0.555, 0.988, 1.431),
        ]
      ],
      m['seal'],
      root,
      flip=True,
    )
  block('Parcel', (0, 0.968, 1.47), (1.29, 0.062, 0.42), m['seat'], root, 0.021)


def build(room, m):
  m.update(
    blue=material('Weave', 0x374789, 0.856, 0.024, 0x060917),
    insert=material('GraphiteVelour', 0x3D455C, 0.917, 0.01, 0x08090E),
    cord=material('Thread', 0x697FB5, 0.795),
  )
  root = mount('Buckets', parent=room)
  for key, s in SIDES:
    frame = mount('Recliner' + key, (s * 0.348, 0, 0), root)
    cushion(frame, m, key)
    back(frame, m, key)
  rear(room, m)
