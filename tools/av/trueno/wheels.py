"""The small thirteen-inch barrel and four wide, cut faces on AT1/4/6."""

from math import cos, pi, sin, tau

from kit import block, lathe, mesh, mount, rail

from .sections import outline


def casing(label, spin, m, w):
  r = w['radius']
  half = w['width'] / 2
  # Lip, bead seat, the displaced sidewall at §802 width and a rounded
  # shoulder. Only the ribs in the footprint reach the unloaded radius.
  cheek = [
    (0.066, 0.164),
    (0.077, 0.166),
    (0.078, 0.178),
    (0.079, 0.182),
    (0.082, 0.1855),
    (0.082, 0.189),
    (0.081, 0.190),
    (0.088, 0.206),
    (0.091, 0.217),
    (0.0925, 0.233),
    (0.092, 0.243),
    (0.09, 0.252),
    (0.089, 0.254),
    (0.09, 0.256),
    (0.089, 0.258),
    (0.085, 0.266),
    (0.08, 0.276),
    (0.074, 0.285),
    (0.068, 0.290),
    (0.061, 0.2925),
    (0.055, r - 0.001),
  ]
  assert abs(half - 0.0925) < 1e-6
  crown = []
  for u in [-0.038, -0.013, 0.013, 0.038]:
    crown.extend(
      [
        (u - 0.004, r),
        (u - 0.003, r - 0.005),
        (u + 0.003, r - 0.005),
        (u + 0.004, r),
      ]
    )
  lathe(
    'Tyre_' + label,
    [(-x, t) for x, t in cheek] + crown + cheek[::-1],
    m['tread'],
    spin,
    steps=96,
  )
  # Narrow slant cuts across the shoulders. The ribs stay inside the
  # measured tyre and end before its rolling tangent.
  for s in (-1, 1):
    verts, faces = [], []
    for i in range(69):

      def cut(x, a, r, i=i, s=s):
        angle = (i + a) * tau / 69
        return (s * x, r * cos(angle), r * sin(angle))

      n = len(verts)
      for x, a, t in [
        (0.045, 0, 0.29415),
        (0.056, 0.11, 0.2937),
        (0.068, 0.25, 0.29035),
        (0.074, 0.39, 0.2854),
        (0.079, 0.52, 0.2785),
      ]:
        verts.extend([cut(x, a, t), cut(x, a + 0.108, t)])
      for j in range(n, n + 8, 2):
        f = (j, j + 1, j + 3, j + 2)
        faces.append(f if s > 0 else f[::-1])
    mesh('Sipes' + label + str(s), verts, faces, m['cove'], spin)


def brake(tag, s, pivot, spin, m):
  # JAF JA-084 §803. Two friction rings on the vented discs, one
  # solid rear disc. Carrier and sliding caliper follow steer only.
  front = tag[0] == 'F'
  radius = 0.117 if front else 0.1155

  def turn(name, path, key):
    lathe(name + tag, [(s * x, r) for x, r in path], m[key], spin, steps=56)

  if front:
    turn(
      'AirGap',
      [(-0.013, 0.076), (-0.013, 0.113), (-0.005, 0.113), (-0.005, 0.076)],
      'iron',
    )
    for i in range(29):
      a = tau * i / 29
      block(
        f'Fin{tag}{i}',
        (-s * 0.009, 0.111 * cos(a), 0.111 * sin(a)),
        (0.008, 0.01, 0.004),
        m['raw'],
        spin,
        0,
        (a, 0, 0),
      )
  for j, (a, b) in enumerate([(-0.018, -0.013), (-0.005, 0)] if front else [(-0.01, 0)]):
    turn(
      'Rotor' + str(j),
      [
        (a, 0.069),
        (a, radius - 0.001),
        (a + 0.001, radius),
        (b - 0.001, radius),
        (b, radius - 0.001),
        (b, 0.069),
      ],
      'disc',
    )
  turn(
    'Bell',
    [
      (-0.037, 0.026),
      (-0.019, 0.074),
      (-0.003, 0.075),
      (0.005, 0.068),
      (0.026, 0.063),
      (0.026, 0.022),
    ],
    'iron',
  )
  turn(
    'Score',
    [(-0.001, 0.103), (0.00024, 0.103), (0.00024, 0.104), (-0.001, 0.104)],
    'raw',
  )
  root = mount('Yoke' + tag, parent=pivot)
  root.rotation_euler[0] = 1.34 if front else -1.72
  outline(
    'Cast' + tag,
    [
      (s * -0.045, y, z)
      for y, z in [
        (0.083, -0.04),
        (0.091, -0.058),
        (0.11, -0.057),
        (0.127, -0.039),
        (0.13, 0.028),
        (0.118, 0.054),
        (0.097, 0.057),
        (0.084, 0.04),
      ]
    ],
    (s * 0.064, 0, 0),
    m['iron'],
    root,
    0.0055,
  )
  block(
    'Floating' + tag,
    (s * 0.018, 0.107, 0),
    (0.011, 0.027, 0.066),
    m['trim'],
    root,
    0.005,
  )
  for j in (-1, 1):
    block(
      f'Pad{tag}{j}',
      (s * 0.018, 0.106, j * 0.035),
      (0.012, 0.033, 0.012),
      m['raw'],
      root,
      0.004,
    )


def cast(tag, s, spin, m):
  # The rim is recessed at the spokes. The machined surface narrows
  # towards the four sockets, with a lower, charcoal-coloured return.
  def turned(name, p, key):
    lathe(name + tag, [(s * x, r) for x, r in p], m[key], spin)

  turned(
    'Drum',
    [
      (-0.073, 0.172),
      (-0.071, 0.176),
      (-0.067, 0.176),
      (-0.064, 0.165),
      (0.068, 0.165),
      (0.073, 0.171),
      (0.073, 0.155),
      (0.026, 0.152),
      (0.018, 0.145),
      (-0.051, 0.15),
      (-0.071, 0.157),
    ],
    'iron',
  )
  turned(
    'Bead',
    [
      (0.033, 0.152),
      (0.05, 0.153),
      (0.065, 0.158),
      (0.071, 0.164),
      (0.073, 0.174),
      (0.075, 0.18),
      (0.072, 0.181),
      (0.069, 0.181),
      (0.066, 0.179),
      (0.066, 0.166),
      (0.032, 0.162),
    ],
    'milk',
  )
  turned(
    'Edge',
    [
      (0.073, 0.173),
      (0.075, 0.174),
      (0.076, 0.177),
      (0.076, 0.18),
      (0.074, 0.181),
      (0.071, 0.179),
    ],
    'foil',
  )
  turned(
    'DiscSeat',
    [
      (0.022, 0.019),
      (0.022, 0.066),
      (0.038, 0.073),
      (0.061, 0.071),
      (0.07, 0.063),
      (0.071, 0.044),
      (0.067, 0.021),
    ],
    'milk',
  )
  turned(
    'HubBevel',
    [(0.057, 0.01), (0.067, 0.037), (0.073, 0.037), (0.075, 0.034), (0.075, 0.012)],
    'dark',
  )
  turned(
    'Dustcap',
    [
      (0.072, 0.002),
      (0.072, 0.029),
      (0.077, 0.029),
      (0.079, 0.027),
      (0.081, 0.01),
      (0.081, 0.002),
    ],
    'milk',
  )
  block(
    'CapMark' + tag,
    (s * 0.081, 0, 0),
    (0.002, 0.008, 0.035),
    m['brow'],
    spin,
    0.0008,
  )
  for i in range(4):
    idx = tag + str(i)
    a = pi / 4 + i * pi / 2

    def ray(x, r, z, a=a):
      return (x * s, r * cos(a) - z * sin(a), r * sin(a) + z * cos(a))

    # A tapered solid, with a small crease two-thirds out.
    rows = []
    for r, x, u in [
      (0.046, 0.069, 0.032),
      (0.068, 0.07, 0.038),
      (0.087, 0.066, 0.037),
      (0.118, 0.053, 0.05),
      (0.137, 0.042, 0.059),
      (0.149, 0.039, 0.061),
    ]:
      rows.append(
        [
          ray(x + v, r, u * w)
          for v, w in [
            (-0.03, -0.91),
            (-0.004, -1),
            (-0.001, -0.97),
            (0, -0.918),
            (0.00035, 0),
            (0, 0.918),
            (-0.001, 0.97),
            (-0.004, 1),
            (-0.03, 0.91),
          ]
        ]
      )
    vals = [p for row in rows for p in row]
    n = len(rows[0])
    faces = [tuple(range(n))[::-1], tuple(range(len(vals) - n, len(vals)))]
    for j in range(len(rows) - 1):
      for k in range(n):
        p, q = j * n + k, j * n + (k + 1) % n
        faces.append((p, q, q + n, p + n))
    mesh('Fan' + idx, vals, faces, m['milk'], spin, closed=True)
    for j in (0, -1):
      rail(
        'Spine' + idx + str(j),
        [e[j] for e in rows],
        0.002,
        m['iron'],
        spin,
        steps=6,
      )
    # Four recesses around the separate cap occupy the bases of the blades.
    for name, x, width, start, radius, mat, n in [
      ('Sink', 0.071, 0.003, 0.001, 0.013, 'cove', 24),
      ('Nut', 0.073, 0.009, 0.002, 0.0076, 'raw', 6),
    ]:
      lathe(
        name + idx,
        [
          (-width, start),
          (-width, radius),
          (0.002, radius),
          (0.003, 0.83 * radius),
          (0.003, start),
        ],
        m[mat],
        spin,
        center=ray(x, 0.053, 0),
        steps=n,
      )
  rail(
    'Stem' + tag,
    [(s * 0.047, -0.155, 0), (s * 0.059, -0.144, 0), (s * 0.069, -0.139, 0)],
    0.003,
    m['seal'],
    spin,
    steps=8,
  )


def rolling(spec, root, m):
  for w in spec['wheels']:
    label = w['label']
    s = -1 if label[1] == 'L' else 1
    pivot = mount('Steer_' + label, w['center'], root)
    spin = mount('Spin_' + label, parent=pivot)
    casing(label, spin, m, w)
    brake(label, s, pivot, spin, m)
    cast(label, s, spin, m)
