"""Pressed steel wheels with full covers and 640 mm tyres, with separate unsprung parts."""

from math import cos, sin, tau

from kit import block, lathe, material, mesh, mount, rail

from .forms import ellipse, inset, profile, stamping


def wheel_point(axial, radius, angle):
  return axial, radius * cos(angle), radius * sin(angle)


def casing(key, roll, m):
  # The loaded game contact is defined by the rolling radius. Recess the
  # tread base and cut a narrow circumferential void between adjacent ribs.
  half = [
    (0, 0.314),
    (0.065, 0.312),
    (0.083, 0.309),
    (0.095, 0.298),
    (0.101, 0.282),
    (0.105, 0.252),
    (0.104, 0.233),
    (0.099, 0.213),
    (0.095, 0.200),
    (0.094, 0.185),
    (0.090, 0.178),
    (0.076, 0.174),
  ]
  profile = [(-x, r) for x, r in half[:0:-1]] + half
  lathe('Casing' + key, profile, m['tread'], roll, steps=108)
  vertices, faces = [], []
  for band, (x0, x1) in enumerate(
    [(-0.091, -0.055), (-0.049, -0.0185), (-0.0135, 0.0135), (0.0185, 0.049), (0.055, 0.091)]
  ):
    for i in range(58):
      phase = tau * (i + 0.13 * band + 0.054 * sin(0.62 * i)) / 58
      pitch = tau / 58
      base = len(vertices)
      # Four stages per block. The shoulder drops before the casing turns.
      for level, margin in [(-0.009, 0), (-0.0016, 0.0006), (-0.0003, 0.0012), (0, 0.002)]:
        for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
          x = x0 + margin if u == 0 else x1 - margin
          a = phase + (0.047 + margin * 3.0 + v * (pitch - 0.010 - margin * 6))
          a -= 0.8 * abs(x)
          r = 0.320 - 0.0022 * (x / 0.090) ** 2 - 0.0095 * (x / 0.091) ** 8
          vertices.append(wheel_point(x, r + level, a))
      for j in range(3):
        for k in range(4):
          a, b = base + j * 4 + k, base + j * 4 + (k + 1) % 4
          faces.append((a, a + 4, b + 4, b))
      faces.append(tuple(base + k for k in (12, 15, 14, 13)))
      faces.append(tuple(base + k for k in (0, 1, 2, 3)))
  mesh('Tread' + key, vertices, faces, m['contact'], roll, closed=True)


def decorations(key, h, roll, m):
  for idx, (r, x, w) in enumerate(
    [
      (0.209, 0.098, 0.0023),
      (0.222, 0.1025, 0.0014),
      (0.267, 0.104, 0.0018),
      (0.281, 0.1015, 0.0012),
    ]
  ):
    lathe(
      'Witness' + key + str(idx),
      [
        (h * (x - 0.002), r - w),
        (h * x, r - w),
        (h * (x + 0.001), r),
        (h * x, r + w),
        (h * (x - 0.002), r + w),
      ],
      m['sidewall'],
      roll,
      steps=92,
    )
  # Serrated bands and small raised datum lozenges around the sidewall.
  vertices, faces = [], []
  for sector in range(8):
    for i in range(11):
      a = sector * tau / 8 + 0.011 * i
      first = len(vertices)
      for cut, delta in [(-0.001, 0), (0.0011, 0.0018)]:
        for r, offset in [(0.230, 0), (0.258, 0.017), (0.258, 0.022), (0.230, 0.005)]:
          x = 0.1038 + 0.001 * (r - 0.23) / 0.028 + cut
          vertices.append(wheel_point(h * x, r + delta, a + offset))
      for k in range(4):
        p, q = first + k, first + (k + 1) % 4
        faces.append((p, q, q + 4, p + 4))
      faces += [tuple(first + k for k in indices) for indices in [(3, 2, 1, 0), (4, 5, 6, 7)]]
  mesh('Emboss' + key, vertices, faces, m['sidewall'], roll, closed=True)


def steel(key, h, roll, m):
  def ring(title, section, mat, n=80):
    lathe(title + key, [(h * x, r) for x, r in section], m[mat], roll, steps=n)

  ring(
    'Barrel',
    [
      (-0.087, 0.168),
      (-0.092, 0.181),
      (-0.089, 0.186),
      (0.082, 0.188),
      (0.093, 0.187),
      (0.097, 0.181),
      (0.094, 0.174),
      (0.087, 0.171),
      (0.067, 0.168),
      (0.064, 0.158),
      (-0.066, 0.157),
    ],
    'drum',
  )
  # The rolled flange tucks under the tyre bead, behind the silver cover.
  ring(
    'Heel',
    [(0.092, 0.186), (0.096, 0.186), (0.0985, 0.190), (0.098, 0.193), (0.093, 0.198)],
    'contact',
    96,
  )
  ring(
    'RolledLip',
    [(0.080, 0.171), (0.097, 0.180), (0.098, 0.184), (0.096, 0.186), (0.091, 0.186)],
    'drum',
    96,
  )
  ring('HubPlate', [(0.046, 0.018), (0.046, 0.062), (0.051, 0.062), (0.052, 0.018)], 'drum')
  # A separate stamped web between hub and barrel. The dark perforations
  # behind the decorative slots are an estimate, not a factory hole count.
  dish = profile((0.061, 0.050), (0.079, 0.065), (0.104, 0.071), (0.141, 0.062), (0.160, 0.036))
  for i in range(14):

    def web(u, v, depth, i=i):
      r = 0.061 + 0.099 * v
      return wheel_point(h * (dish(r) + depth), r, (i + 0.5 * u) * tau / 14)

    hole = (-0.56, 0.56, 0.49, 0.80)
    stamping(
      'SteelWeb' + key + str(i),
      web,
      [
        ((-1, 1, 0, 1), 0, 0),
        (inset(hole, -0.044), 2.2, 0),
        (hole, 2.2, -0.002),
        (inset(hole, 0.013), 2.2, -0.005),
      ],
      m['drum'],
      roll,
      (h, 0, 0),
      n=6,
    )


def full_cover(key, h, roll, m):
  # Five swept vents on a thin moulded face, curved out towards the rim.
  # The web and hub can be seen through the openings and the four wells.
  cap = mount('WheelCover' + key, parent=roll)
  dome = profile(
    (0.019, 0.091), (0.074, 0.093), (0.102, 0.096), (0.152, 0.089), (0.171, 0.096), (0.180, 0.099)
  )
  rect = (-1, 1, 0, 1)
  for i in range(5):

    def sector(u, v, depth, i=i):
      radius = 0.074 + v * 0.106
      angle = (i + u * 0.5 + 0.585 * (1 - v)) * tau / 5
      ridge = 0.006 * sin(tau * 0.5 * v) ** 1.15 * cos(tau * (0.5 * u + 0.13))
      return wheel_point(h * (dome(radius) + ridge + depth), radius, angle)

    vent = (-0.846, 0.659, 0.396, 0.883)
    stamping(
      'Swirl' + key + str(i),
      sector,
      [
        (rect, 0, 0),
        (inset(vent, -0.066), 2.11, -0.001),
        (inset(vent, -0.014), 2.11, -0.002),
        (vent, 2.11, -0.004),
        (inset(vent, 0.013), 2.11, -0.008),
      ],
      m['cover'],
      cap,
      (h, 0, 0),
      n=16,
    )
  lathe(
    'CoverEdge' + key,
    [
      (h * x, r)
      for x, r in [
        (0.095, 0.179),
        (0.099, 0.1796),
        (0.100, 0.181),
        (0.099, 0.182),
        (0.097, 0.183),
        (0.095, 0.183),
      ]
    ],
    m['cover'],
    cap,
    steps=108,
  )
  ellipse('Centre' + key, (h * 0.089, 0, 0), (0.003, 0.021, 0.021), m['cover'], cap)
  for i in range(4):
    a = tau * i / 4
    name = key + str(i)

    def socket(u, v, depth, a=a):
      radius = 0.019 + v * 0.055
      return wheel_point(h * (dome(radius) + depth), radius, a + u * tau / 8)

    pocket = (-0.421, 0.421, 0.255, 0.858)
    stamping(
      'LugWell' + name,
      socket,
      [
        (rect, 0, 0),
        (inset(pocket, -0.056), 2.0, -0.0008),
        (pocket, 2.0, -0.003),
        (inset(pocket, 0.016), 2.0, -0.009),
        (inset(pocket, 0.032), 2.0, -0.016),
      ],
      m['cover'],
      cap,
      (h, 0, 0),
      n=11,
    )
    x, y, z = wheel_point(0, 0.050, a)
    lathe(
      'Seat' + name,
      [
        (h * 0.052, 0.016),
        (h * 0.076, 0.017),
        (h * 0.077, 0.013),
        (h * 0.079, 0.010),
        (h * 0.054, 0.008),
      ],
      m['drum'],
      roll,
      center=(x, y, z),
      steps=24,
    )
    lathe(
      'Nut' + name,
      [
        (h * 0.074, 0.009),
        (h * 0.085, 0.0095),
        (h * 0.087, 0.0082),
        (h * 0.087, 0.0035),
        (h * 0.074, 0.003),
      ],
      m['polish'],
      roll,
      center=(x, y, z),
      steps=6,
    )
    ellipse(
      'Stud' + name, (h * 0.085, y, z), (0.0025, 0.005, 0.005), m['zinc'], roll, steps=12, rings=6
    )
  rail(
    'Valve' + key,
    [
      wheel_point(h * x, radius, 0.19)
      for x, radius in [(0.071, 0.171), (0.083, 0.164), (0.097, 0.162)]
    ],
    0.0036,
    m['seal'],
    roll,
  )


def braking(key, h, roll, pivot, m):
  front = key[0] == 'F'
  radius = 0.130 if front else 0.118
  planes = [0.020, 0.034] if front else [0.027]
  for i, x in enumerate(planes):
    lathe(
      'BrakeDisc' + key + str(i),
      [
        (h * q, r)
        for q, r in [
          (x - 0.004, 0.058),
          (x - 0.004, radius - 0.001),
          (x - 0.003, radius),
          (x + 0.003, radius),
          (x + 0.004, radius - 0.001),
          (x + 0.004, 0.058),
        ]
      ],
      m['disc'],
      roll,
      steps=84,
    )
  lathe(
    'Hub' + key,
    [(h * 0.013, 0.021), (h * 0.015, 0.062), (h * 0.046, 0.066), (h * 0.047, 0.020)],
    m['zinc'],
    roll,
    steps=48,
  )
  if front:
    for j in range(24):
      a = tau * j / 24
      block(
        'Vent' + key + str(j),
        wheel_point(h * 0.027, 0.103, a),
        (0.008, 0.048, 0.004),
        m['zinc'],
        roll,
        angles=(a, 0, 0),
      )
  for i, offset in enumerate([0, 0.023]):
    block(
      'Caliper' + key + str(i),
      (h * (0.023 + offset), 0.021, radius - 0.011),
      (0.053 if i == 0 else 0.016, 0.101 if i == 0 else 0.080, 0.046),
      m['iron'],
      pivot,
      0.006,
      angles=(-0.17, 0, 0),
    )
  for i in range(2):
    ellipse(
      'PadPin' + key + str(i),
      (h * 0.055, 0.022 + (i - 0.5) * 0.057, radius - 0.012),
      (0.0033, 0.0052, 0.0052),
      m['zinc'],
      pivot,
      steps=14,
      rings=6,
    )


def axles(spec, root, m):
  m.update(
    cover=material('Silver wheel trim', 0xADAFB1, 0.378, 0.285),
    drum=material('Pressed steel', 0x303138, 0.56, 0.54),
    polish=material('Diamond edge', 0xCBCFD4, 0.174, 0.82),
    iron=material('Oxide', 0x666565, 0.56, 0.53),
    contact=material('Tread blocks', 0x262527, 0.849, 0.01),
    sidewall=material('Letter rubber', 0x242428, 0.622, 0.02),
  )
  # Retain the Ground surface map contract on both swept rotor faces.
  disc = m['disc'].node_tree.nodes['Principled BSDF'].inputs
  disc['Base Color'].default_value = (0.080, 0.083, 0.088, 1)
  disc['Metallic'].default_value = 0.59
  for wheel in spec['wheels']:
    key = wheel['label']
    h = 1 if key[1] == 'R' else -1
    pivot = mount('Steer_' + key, wheel['center'], root)
    roll = mount('Spin_' + key, parent=pivot)
    casing(key, roll, m)
    decorations(key, h, roll, m)
    steel(key, h, roll, m)
    full_cover(key, h, roll, m)
    braking(key, h, roll, pivot, m)
