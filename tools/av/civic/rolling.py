"""Four-stud cast wheels and 640 mm tyres, with separate unsprung parts."""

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


def casting(key, h, roll, m):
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
    'cast',
  )
  ring(
    'Bead',
    [
      (0.087, 0.183),
      (0.094, 0.187),
      (0.098, 0.186),
      (0.098, 0.182),
      (0.095, 0.180),
      (0.092, 0.179),
    ],
    'polish',
    96,
  )
  dome = profile((0.069, 0.095), (0.100, 0.092), (0.151, 0.087), (0.171, 0.081))
  for i in range(5):
    phase = i * tau / 5

    def sector(u, v, depth, phase=phase):
      radius = 0.068 + v * 0.103
      angle = phase + (u * 0.5 + 0.162 * (1 - v)) * tau / 5
      return wheel_point(h * (dome(radius) + depth), radius, angle)

    # An open, swept port through the casting. The caliper behind the
    # aperture stays on the stationary steering knuckle as the wheel spins.
    rect = (-1, 1, 0, 1)
    port = (-0.70, 0.61, 0.135, 0.858)
    name = 'Port' + key + str(i)
    stamping(
      name,
      sector,
      [
        (rect, 0, 0),
        (inset(port, -0.067), 2.42, -0.0006),
        (inset(port, -0.016), 2.42, -0.002),
        (port, 2.42, -0.005),
        (inset(port, 0.026), 2.42, -0.013),
        (inset(port, 0.030), 2.42, -0.027),
      ],
      m['cast'],
      roll,
      (h, 0, 0),
      n=12,
    )
  ring(
    'Centre',
    [
      (0.042, 0.017),
      (0.044, 0.067),
      (0.061, 0.071),
      (0.090, 0.072),
      (0.095, 0.069),
      (0.089, 0.063),
      (0.086, 0.059),
      (0.086, 0.018),
    ],
    'cast',
  )
  ring(
    'Cup',
    [
      (0.081, 0.031),
      (0.089, 0.035),
      (0.095, 0.034),
      (0.096, 0.031),
      (0.095, 0.028),
      (0.084, 0.026),
    ],
    'polish',
  )
  ellipse('DustCap' + key, (h * 0.091, 0, 0), (0.006, 0.031, 0.031), m['cast'], roll)
  for i in range(4):
    a = tau * (i + 0.5) / 4
    name = key + str(i)
    x, y, z = wheel_point(0, 0.050, a)
    lathe(
      'Seat' + name,
      [
        (h * 0.085, 0.0125),
        (h * 0.088, 0.013),
        (h * 0.090, 0.011),
        (h * 0.089, 0.007),
        (h * 0.085, 0.006),
      ],
      m['dark'],
      roll,
      center=(x, y, z),
      steps=24,
    )
    lathe(
      'Nut' + name,
      [
        (h * 0.086, 0.009),
        (h * 0.096, 0.0095),
        (h * 0.098, 0.0082),
        (h * 0.098, 0.0035),
        (h * 0.086, 0.003),
      ],
      m['polish'],
      roll,
      center=(x, y, z),
      steps=6,
    )
    ellipse(
      'Stud' + name, (h * 0.096, y, z), (0.0025, 0.005, 0.005), m['zinc'], roll, steps=12, rings=6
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
    cast=material('Cast silver', 0xC5C5C1, 0.319, 0.63),
    polish=material('Diamond edge', 0xCBCFD4, 0.174, 0.82),
    iron=material('Oxide', 0x666565, 0.56, 0.53),
    contact=material('Tread blocks', 0x262527, 0.849, 0.01),
    sidewall=material('Letter rubber', 0x242428, 0.622, 0.02),
  )
  for wheel in spec['wheels']:
    key = wheel['label']
    h = 1 if key[1] == 'R' else -1
    pivot = mount('Steer_' + key, wheel['center'], root)
    roll = mount('Spin_' + key, parent=pivot)
    casing(key, roll, m)
    decorations(key, h, roll, m)
    casting(key, h, roll, m)
    braking(key, h, roll, pivot, m)
