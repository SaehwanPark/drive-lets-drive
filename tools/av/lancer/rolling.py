"""CP9A 17 × 7½ JJ castings. Axial coordinates relative to the tyre centre."""

from math import cos, pi, sin, tau

from kit import block, lathe, material, mesh, mount, rail, sheet

from .section import ring, section, steps


def turn(s, h, r, angle, d=0):
  return s * h, r * cos(angle) - d * sin(angle), r * sin(angle) + d * cos(angle)


def rubber(spin, m, w):
  tag = w['label']
  root = mount('Tread' + tag, parent=spin)
  r = w['radius']
  edge = w['width'] / 2
  start = [
    (-0.101, 0.216),
    (-0.103, 0.222),
    (-0.106, 0.225),
    (-0.106, 0.23),
    (-0.105, 0.235),
    (-0.108, 0.242),
    (-0.112, 0.256),
    (-edge, 0.265),
    (-0.112, 0.276),
    (-0.109, 0.286),
    (-0.106, 0.295),
    (-0.103, 0.303),
    (-0.099, 0.309),
    (-0.094, 0.313),
    (-0.087, 0.316),
    (-0.081, r),
  ]
  profile = list(start)
  for x in (-0.063, -0.021, 0.021, 0.063):
    profile.extend(
      [
        (x - 0.005, r),
        (x - 0.004, r - 0.001),
        (x - 0.003, r - 0.007),
        (x + 0.003, r - 0.007),
        (x + 0.004, r - 0.001),
        (x + 0.005, r),
      ]
    )
  profile.extend([(-x, y) for x, y in reversed(start)])
  lathe('Tyre_' + tag, profile, m['tread'], spin, steps=96)
  for s in (-1, 1):
    for j, (x, y) in enumerate(((0.1075, 0.241), (0.1119, 0.257), (0.110, 0.284), (0.1045, 0.3))):
      lathe(
        'LetterRing' + tag + str(s) + str(j),
        [
          (s * (x + a), y + b)
          for a, b in [(0, -0.001), (0.001, -0.001), (0.001, 0.0005), (0, 0.001)]
        ],
        m['sidewall'],
        root,
        steps=80,
      )
    # Transverse shoulder cuts with a swept, staggered inner block.
    marks = []
    ind = []
    for i in range(62):
      theta = tau * (i + 0.29 * s) / 62
      for path in [
        [
          (0.102, 0.306, -0.019),
          (0.098, 0.312, -0.01),
          (0.093, 0.3145, -0.004),
          (0.086, 0.3168, 0),
          (0.077, r + 0.00026, 0.007),
          (0.068, r + 0.00026, 0.015),
        ],
        [(0.057, r + 0.00028, 0.022), (0.038, r + 0.00028, 0.032), (0.026, r + 0.00028, 0.05)],
      ]:
        k = len(marks)
        for x, y, a in path:
          marks.extend([turn(s, x, y, theta + a + b) for b in (-0.005, 0.005)])
        for j in range(k, len(marks) - 2, 2):
          ind.append((j, j + 2, j + 3, j + 1)[::s])
    mesh('Kerfs' + tag + str(s), marks, ind, m['groove'], root)


def flange(node, m, s, key):
  # A depressed mounting pad behind the annular web. Each lug sits
  # down a real hole, with an annular seat and a chamfered nut.
  for j in range(5):
    a = j * tau / 5
    rows = []
    for theta in steps(0, tau, 32):
      u, v = cos(theta), sin(theta)
      scale = 1 / max(abs(u), abs(v))
      trace = [
        turn(s, h, 0.05715 + u * r, a, v * r)
        for h, r in [
          (0.040, 0.015),
          (0.065, 0.0155),
          (0.067, 0.016),
          (0.069, 0.017),
          (0.070, 0.0185),
        ]
      ]
      trace.append(turn(s, 0.070, 0.05715 + 0.027 * scale * u, a + pi / 5 * scale * v))
      rows.append(trace)
    sheet('Recess' + key + str(j), rows, m['alloy'], node, flip=s < 0)
    pt = turn(s, 0, 0.05715, a)
    lathe(
      'Washer' + key + str(j),
      [(s * x, r) for x, r in ((0.037, 0.016), (0.046, 0.016), (0.047, 0.01), (0.037, 0.008))],
      m['dark'],
      node,
      center=pt,
      steps=22,
    )
    section(
      'Stud' + key + str(j),
      [
        [turn(s, h, 0.05715 + cos(t) * r, a, sin(t) * r) for t in steps(0, tau, 6)[:-1]]
        for h, r in ((0.043, 0.009), (0.046, 0.011), (0.058, 0.011), (0.061, 0.009))
      ],
      m['rim'],
      node,
      bevel=0.0006,
    )
  lathe(
    'Hub' + key,
    [
      (s * h, r)
      for h, r in [
        (0.038, 0.072),
        (0.038, 0.03),
        (0.058, 0.029),
        (0.07, 0.029),
        (0.07, 0.031),
        (0.045, 0.032),
        (0.045, 0.043),
        (0.042, 0.063),
      ]
    ],
    m['dark'],
    node,
    steps=60,
  )
  lathe(
    'CenterSeal' + key,
    [
      (s * h, r)
      for h, r in [
        (0.059, 0.03),
        (0.07, 0.0305),
        (0.071, 0.029),
        (0.071, 0.022),
        (0.067, 0.021),
        (0.059, 0.021),
      ]
    ],
    m['alloy'],
    node,
    steps=60,
  )
  lathe(
    'Button' + key,
    [
      (s * h, r)
      for h, r in [
        (0.063, 0.023),
        (0.069, 0.023),
        (0.071, 0.021),
        (0.073, 0.012),
        (0.073, 0.0008),
        (0.063, 0.0008),
      ]
    ],
    m['cooler'],
    node,
    steps=48,
  )


def casting(spin, m, s, key):
  root = mount('Foundry' + key, parent=spin)
  rim_profile = [
    (-0.101, 0.224),
    (-0.104, 0.221),
    (-0.104, 0.21),
    (-0.099, 0.205),
    (-0.027, 0.204),
    (0.018, 0.2),
    (0.063, 0.199),
    (0.079, 0.197),
    (0.09, 0.199),
    (0.096, 0.201),
    (0.099, 0.207),
    (0.101, 0.214),
    (0.103, 0.215),
    (0.103, 0.222),
    (0.101, 0.224),
    (0.092, 0.224),
    (0.092, 0.216),
    (-0.09, 0.216),
    (-0.094, 0.224),
  ]
  barrel = lathe('JJ' + key, [(s * x, r) for x, r in rim_profile], m['alloy'], root, steps=120)
  barrel.data.materials.append(m['barrel'])
  for face in barrel.data.polygons:
    if face.center.x * s < 0.082:
      face.material_index = 1
  lathe(
    'BeadSeat' + key,
    [
      (s * x, r)
      for x, r in [(0.098, 0.215), (0.104, 0.216), (0.104, 0.221), (0.103, 0.222), (0.098, 0.222)]
    ],
    m['foil'],
    root,
    steps=120,
  )
  lathe(
    'Dish' + key,
    [
      (s * x, r)
      for x, r in [
        (0.043, 0.078),
        (0.07, 0.081),
        (0.071, 0.084),
        (0.076, 0.088),
        (0.085, 0.092),
        (0.089, 0.097),
        (0.089, 0.1),
        (0.084, 0.103),
        (0.073, 0.103),
        (0.057, 0.095),
        (0.046, 0.093),
      ]
    ],
    m['alloy'],
    root,
    steps=90,
  )
  # Fifteen narrow spokes. The flared fillets follow the pressed dish
  # inboard and step back into the channel at the tyre bead.
  for j in range(15):
    a = tau * j / 15
    path = []
    for r, outer, inner, w in [
      (0.091, 0.083, 0.052, 0.018),
      (0.099, 0.089, 0.056, 0.015),
      (0.105, 0.092, 0.06, 0.011),
      (0.113, 0.094, 0.065, 0.0085),
      (0.128, 0.096, 0.069, 0.0076),
      (0.166, 0.097, 0.073, 0.0072),
      (0.184, 0.096, 0.074, 0.0077),
      (0.192, 0.096, 0.074, 0.0098),
      (0.198, 0.095, 0.072, 0.015),
      (0.205, 0.095, 0.071, 0.02),
    ]:
      path.append(
        [
          turn(s, mix, r, a, w * u)
          for u, mix in [
            (-0.83, inner),
            (-1, inner + 0.003),
            (-0.93, outer - 0.003),
            (-0.72, outer - 0.0004),
            (-0.49, outer),
            (0.49, outer),
            (0.72, outer - 0.0004),
            (0.93, outer - 0.003),
            (1, inner + 0.003),
            (0.83, inner),
          ]
        ]
      )
    section('Spoke' + key + str(j), path, m['alloy'], root, soft=True)
  flange(root, m, s, key)
  rail(
    'Valve' + key,
    [turn(s, 0.07, 0.202, pi), turn(s, 0.094, 0.19, pi), turn(s, 0.101, 0.189, pi)],
    0.0045,
    m['seal'],
    root,
    steps=8,
  )


def brakes(steer, spin, m, s, front, key):
  discs = mount('CastIron' + key, parent=spin)
  node = mount('Brembo' + key, parent=steer)
  r = 0.16 if front else 0.15
  thick = 0.016 if front else 0.011
  for n in (-1, 1):
    profile = [
      (s * n * h, y)
      for h, y in [
        (thick - 0.006, r - 0.054),
        (thick - 0.006, r),
        (thick - 0.001, r),
        (thick, r - 0.001),
        (thick, r - 0.048),
        (thick - 0.002, r - 0.053),
      ]
    ]
    lathe('Rotor' + key + str(n), profile, m['disc'], discs, steps=80)
  lathe(
    'Vanes' + key,
    [(0.008, r - 0.004), (0.008, 0.064), (-0.008, 0.064), (-0.008, r - 0.004)],
    m['dark'],
    discs,
    steps=68,
  )
  lathe(
    'Hat' + key,
    [
      (s * x, y)
      for x, y in [
        (-0.004, r - 0.043),
        (0.013, r - 0.045),
        (0.02, r - 0.063),
        (0.037, 0.081),
        (0.038, 0.074),
        (0.038, 0.019),
        (-0.025, 0.019),
      ]
    ],
    m['rim'],
    discs,
    steps=72,
  )
  rows = []
  sign = -1 if front else 1
  theta = 0.67 if front else 0.466
  for a in steps(-theta, theta, 20):
    scale = 1 - 0.32 * (abs(a) / theta) ** 5
    rows.append(
      [
        turn(s, x, r - 0.01 + y, sign * pi / 2 + a)
        for x, y in ring(0.052 * scale, 0.029 * scale, 0.012, 4)
      ]
    )
  section('RedCasting' + key, rows, m['caliper'], node, soft=True)
  for j, a in enumerate((-0.25, 0.25) if front else (0,)):
    _, y, z = turn(s, 0, r - 0.014, sign * pi / 2 + a)
    lathe(
      'Piston' + key + str(j),
      [
        (s * x, y1)
        for x, y1 in [
          (0.049, 0.023),
          (0.055, 0.022),
          (0.057, 0.019),
          (0.058, 0.001),
          (0.049, 0.001),
        ]
      ],
      m['caliper'],
      node,
      center=(0, y, z),
      steps=30,
    )
  block(
    'Bridge' + key,
    (s * 0.055, 0, sign * (r - 0.01)),
    (0.006, 0.082 if front else 0.056, 0.024),
    m['caliper'],
    node,
    0.0025,
  )


def build(spec, root, m):
  m.update(
    alloy=material('CastingSilver', 0xA7ACB0, 0.266, 0.767),
    sidewall=material('RubberRib', 0x24262A, 0.68),
    groove=material('Sipe', 0x0C1013, 0.95),
    caliper=material('RedAnodized', 0xBE2516, 0.292, 0.27),
  )
  m['barrel'] = material('Barrel', 0x36383C, 0.48, 0.51)
  disc = m['disc'].node_tree.nodes.get('Principled BSDF')
  disc.inputs['Base Color'].default_value = (0.119, 0.123, 0.131, 1)
  disc.inputs['Metallic'].default_value = 0.72
  disc.inputs['Roughness'].default_value = 0.388
  for w in spec['wheels']:
    key = w['label']
    side = 1 if key.endswith('R') else -1
    steer = mount('Steer_' + key, w['center'], root)
    spin = mount('Spin_' + key, parent=steer)
    rubber(spin, m, w)
    casting(spin, m, side, key)
    brakes(steer, spin, m, side, key.startswith('F'), key)
