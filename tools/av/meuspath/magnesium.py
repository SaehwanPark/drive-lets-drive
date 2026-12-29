"""Seven split ribs, rear discs and staggered centre locks, B131/133 and K10."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount, rail

from .form import boxpath, envelope, run


def polar(x, r, a):
  return x, r * cos(a), r * sin(a)


def cup(tag, parent, m, s, h, r):
  # The soft wall turns under the bead. Wider outboard shoulder, asymmetric
  # water channels, and a witness rib separate the tyre and the barrel.
  q = [
    (-h + 0.013, r - 0.008),
    (-h + 0.004, r + 0.004),
    (-h, r + 0.023),
    (-h + 0.002, 0.321),
    (-h + 0.009, 0.34),
    (-h + 0.015, 0.348),
    (-h + 0.023, 0.3535),
    (-h + 0.037, 0.3556),
  ]
  for f, w in ((-0.53, 0.0042), (-0.195, 0.005), (0.211, 0.0039)):
    c = h * f
    q.extend(
      (
        (c - w - 0.003, 0.356),
        (c - w, 0.3555),
        (c - w + 0.001, 0.351),
        (c + w - 0.001, 0.351),
        (c + w, 0.3557),
        (c + w + 0.003, 0.356),
      )
    )
  q.extend(
    [
      (h - 0.043, 0.356),
      (h - 0.031, 0.355),
      (h - 0.018, 0.352),
      (h - 0.01, 0.348),
      (h - 0.006, 0.342),
      (h - 0.003, 0.333),
      (h - 0.001, 0.323),
      (h, 0.308),
      (h - 0.001, r + 0.020),
      (h - 0.002, r + 0.013),
      (h, r + 0.007),
      (h - 0.002, r - 0.001),
      (h - 0.006, r - 0.009),
    ]
  )
  tyre = lathe('Tyre_' + tag, [(x * s, y) for x, y in q], m['apex'], parent, steps=120)
  tyre.data.materials.append(m['channel'])
  tyre.data.materials.append(m['tread'])
  for face in tyre.data.polygons:
    x = face.center.x * s
    if any(abs(x - h * f) < w for f, w in ((-0.53, 0.0042), (-0.195, 0.005), (0.211, 0.0039))):
      face.material_index = 1
    elif abs(x) > h - 0.017:
      face.material_index = 2
  # Alternate long shoulder cuts and short returns on both edges.
  v, f = [], []
  for d in (-1, 1):
    for i in range(52):
      a = tau * (i + 0.17 * d) / 52
      first = len(v)
      for offset, rad in (
        (0.009, 0.3493),
        (0.018, 0.3528),
        (0.031, 0.35541),
        (0.042, 0.35621),
        (0.052 if i % 2 else 0.068, 0.35632),
      ):
        for k in (-1, 1):
          v.append(
            polar(s * d * (h - offset), rad, a + (0.074 * offset + 0.0007) * k + 0.69 * offset * d)
          )
      for n in range(4):
        u = first + 2 * n
        t = (u, u + 1, u + 3, u + 2)
        f.append(t if d * s < 0 else t[::-1])
  mesh('ShoulderCut' + tag, v, f, m['channel'], parent)
  for j, (z, b) in enumerate(((r + 0.008, h), (0.316, h - 0.0004), (0.327, h - 0.0015))):
    lathe(
      'Bead' + tag + str(j),
      [
        (s * x, y)
        for x, y in [
          (b - 0.002, z - 0.0008),
          (b + 0.0006, z - 0.00075),
          (b + 0.0006, z + 0.0007),
          (b - 0.002, z + 0.0008),
        ]
      ],
      m['stone'],
      parent,
      steps=100,
    )
  v, f = [], []
  for i in range(110):
    a = i * tau / 110
    if (i % 55) > 9 and (i % 55) < 43:
      continue
    for j in (0, 1):
      u = len(v)
      for t, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
        v.append(
          polar(s * (h + 0.00047), 0.300 + 0.0069 * (w + j), a + 0.024 * (t + 0.92 * j + 0.19 * w))
        )
      f.append((u, u + 1, u + 2, u + 3)[::-s])
  mesh('Flags' + tag, v, f, m['stone'], parent)


def spokes(tag, parent, m, s, h, r, back):
  # One fillet from the bolt collar into both tapering spokes. The rear
  # face is recessed to keep the dished aero shield inside the sidewall.
  face = h - (0.0225 if back else 0.008)
  root = face - (0.031 if back else 0.021)

  def spin(name, path, mat, steps=104):
    return lathe(name + tag, [(s * x, y) for x, y in path], m[mat], parent, steps=steps)

  spin(
    'Drum',
    [
      (-h + 0.012, r - 0.022),
      (-h + 0.015, r - 0.009),
      (-h + 0.035, r - 0.006),
      (h - 0.019, r - 0.004),
      (h - 0.006, r + 0.003),
      (h - 0.003, r + 0.002),
      (h - 0.002, r - 0.004),
      (h - 0.004, r - 0.011),
      (h - 0.01, r - 0.012),
      (face - 0.036, r - 0.012),
      (face - 0.048, r - 0.019),
      (-h + 0.034, r - 0.018),
    ],
    'rim',
  )
  # Leave a dark stepped land between the forged face and the barrel.
  spin(
    'BarrelSeat',
    [
      (-h + 0.014, r - 0.022),
      (-h + 0.025, r - 0.023),
      (face - 0.034, r - 0.018),
      (face - 0.022, r - 0.016),
      (face - 0.020, r - 0.012),
      (-h + 0.013, r - 0.012),
    ],
    'fast',
  )
  spin(
    'RolledLip',
    [
      (h - 0.0038, r - 0.007),
      (h - 0.0022, r - 0.004),
      (h - 0.002, r - 0.0026),
      (h - 0.004, r - 0.003),
    ],
    'forged',
  )
  spin(
    'Spider',
    [
      (root - 0.035, 0.039),
      (root - 0.023, 0.065),
      (root - 0.005, 0.07),
      (root, 0.067),
      (root + 0.004, 0.055),
      (root + 0.003, 0.049),
      (root - 0.006, 0.041),
    ],
    'rim',
  )
  for i in range(7):
    a = tau * (i + 0.07) / 7

    def p(x, y, z, a=a):
      return x * s, y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)

    arch = []
    for radial, outer, half, lip in (
      (0.052, root - 0.002, 0.027, 0.006),
      (0.067, root + 0.004, 0.026, 0.006),
      (0.075, root + 0.005, 0.025, 0.005),
      (0.086, root + 0.006, 0.023, 0.0035),
    ):
      arch.append(
        [p(x, radial, w) for x, w in boxpath(outer - 0.014, 0, 0.014, half, lip, steps=3)]
      )
    envelope('Yoke' + tag + str(i), arch, m['rim'], parent)
    for t in (-1, 1):
      arm = []
      for y, x, z, u, b, curve in (
        (0.074, root + 0.004, 0.0119, 0.0134, 0.0139, -0.001),
        (0.081, root + 0.006, 0.012, 0.013, 0.013, 0.001),
        (0.091, root + 0.007, 0.015, 0.011, 0.011, 0.002),
        (0.107, root + 0.008, 0.02, 0.0085, 0.011, 0.002),
        (0.159, face - 0.005, 0.036, 0.0069, 0.012, 0.004),
        (r - 0.041, face - 0.003, 0.054, 0.0056, 0.012, 0.005),
        (r - 0.022, face, 0.060, 0.0053, 0.014, 0.005),
        (r - 0.014, face - 0.001, 0.062, 0.0057, 0.022, 0.004),
      ):
        arm.append(
          [
            p(u0, y, t * (v + curve * (u0 - x) / b))
            for u0, v in boxpath(x - b, z, b, u, 0.0037, 0.003, steps=3)
          ]
        )
      envelope('Ribbon' + tag + str(i) + ('A' if t == 1 else 'B'), arm, m['rim'], parent)
  # Nut is a separate service part with 12 machined facets.
  disk = h - 0.017 if back else root + 0.009
  spin(
    'Ring',
    [(root - 0.009, 0.046), (root - 0.009, 0.053), (disk, 0.05), (disk + 0.001, 0.043)],
    'fast',
  )
  spin(
    'Lock',
    [
      (root - 0.016, 0.027),
      (root - 0.016, 0.044),
      (disk + 0.004, 0.044),
      (disk + 0.008, 0.039),
      (disk + 0.008, 0.027),
    ],
    'fast',
    12,
  )
  spin(
    'Seat',
    [(disk + 0.002, 0.025), (disk + 0.008, 0.029), (disk + 0.0083, 0.031), (disk + 0.007, 0.032)],
    'forged',
    56,
  )
  spin(
    'Cap',
    [
      (disk, 0.001),
      (disk, 0.029),
      (disk + 0.008, 0.028),
      (disk + 0.009, 0.024),
      (disk + 0.009, 0.001),
    ],
    'gloss',
    56,
  )
  for i in range(2):
    rail(
      'CapMark' + tag + str(i),
      [
        (s * (disk + 0.010), y, z)
        for y, z in (
          (0.005 - i * 0.010, -0.013),
          (0.009 - i * 0.010, 0.002),
          (0.004 - i * 0.010, 0.013),
        )
      ],
      0.0011,
      m['foil'],
      parent,
      steps=6,
    )
  if back:
    spin(
      'AeroDisc',
      [
        (root, 0.046),
        (disk - 0.002, 0.046),
        (disk + 0.001, 0.052),
        (h - 0.010, 0.072),
        (h - 0.006, 0.101),
        (h - 0.001, 0.171),
        (h - 0.001, 0.18),
        (h - 0.003, 0.184),
        (h - 0.008, 0.184),
        (h - 0.009, 0.134),
        (h - 0.014, 0.084),
        (root - 0.008, 0.058),
      ],
      'weave',
      124,
    )
    spin(
      'DiscBevel',
      [(h - 0.002, 0.181), (h - 0.001, 0.181), (h - 0.002, 0.183), (h - 0.004, 0.183)],
      'dry',
      124,
    )


def ceramic(tag, spin, steer, m, s, h, front):
  r = 0.205 if front else 0.195
  x = h - (0.087 if front else 0.111)

  def band(part, profile, k, n=84):
    lathe(part + tag, [(s * (x + o), y) for o, y in profile], m[k], spin, steps=n)

  band(
    'Bell',
    [
      (-0.027, 0.024),
      (-0.027, 0.117),
      (0.005, 0.115),
      (0.009, 0.104),
      (0.017, 0.089),
      (0.039, 0.073),
      (0.039, 0.029),
    ],
    'fast',
  )
  band(
    'Rotor',
    [
      (-0.027, 0.099),
      (-0.028, r - 0.002),
      (-0.026, r),
      (-0.021, r),
      (-0.021, r - 0.013),
      (-0.008, r - 0.013),
      (-0.008, r),
      (-0.001, r),
      (0, r - 0.002),
      (0, 0.106),
      (-0.005, 0.097),
    ],
    'paper',
  )
  band('HatSeat', [(-0.002, 0.099), (0.003, 0.103), (0.005, 0.107), (0.001, 0.122)], 'ti')
  band('Latch', [(0.008, 0.079), (0.019, 0.082), (0.02, 0.086), (0.009, 0.089)], 'disc')
  v, f = [], []
  for i in range(28):
    for j in range(4):
      a = (i + j * 0.123 + (i % 2) * 0.07) * tau / 28
      d = r - 0.0119 - j * 0.0168 - (i % 2) * 0.004
      u = len(v)
      for k in range(9):
        t = k * tau / 9
        v.append((s * (x + 0.00036), d * cos(a) + 0.0031 * cos(t), d * sin(a) + 0.0031 * sin(t)))
      f.append(tuple(range(u, u + 9))[::s])
  mesh('PCCBDrill' + tag, v, f, m['throat'], spin)
  for i in range(10):
    q = polar((x + 0.004) * s, 0.112, tau * i / 10)
    lathe(
      'Key' + tag + str(i),
      [(-0.004, 0.001), (-0.004, 0.009), (0.005, 0.009), (0.005, 0.001)],
      m['ti'],
      spin,
      center=q,
      steps=8,
    )
  # Front callipers trail, rear ones lead. These remain on the steer carrier.
  d = 1 if front else -1
  q = mount('Monobloc' + tag, parent=steer)
  sections = []
  for j in run(-1, 1, 18):
    a = j * (0.635 if front else 0.54)
    l = 1 - j**8
    sections.append(
      [
        (s * (x + u), sin(a) * r0, d * cos(a) * r0)
        for u, r0 in boxpath(
          -0.012, r - 0.021, 0.031 + 0.018 * l, 0.019 + 0.019 * l, 0.009, 0.011, 4
        )
      ]
    )
  envelope('Casting' + tag, sections, m['pad'], q)
  for i in range(3 if front else 2):
    angle = (i - (1 if front else 0.5)) * 0.313
    block(
      'Bridge' + tag + str(i),
      (s * (x - 0.019), r * sin(angle), d * (r + 0.004) * cos(angle)),
      (0.076, 0.05, 0.031),
      m['pad'],
      q,
      0.009,
      (-d * angle, 0, 0),
    )
  for t in (-1, 1):
    for k in range(2):
      a = (0.418 if front else 0.346) * t
      o = (s * (x + 0.034), sin(a) * (r - 0.009 - k * 0.029), d * cos(a) * (r - 0.009 - k * 0.029))
      lathe(
        'Socket' + tag + str(k) + str(t),
        [(-0.006, 0.002), (-0.006, 0.011), (0.006, 0.011), (0.006, 0.006)],
        m['fast'],
        q,
        center=o,
        steps=14,
      )
      lathe(
        'Plug' + tag + str(k) + str(t),
        [(-0.005, 0.001), (-0.005, 0.006), (0.006, 0.006), (0.006, 0.001)],
        m['ti'],
        q,
        center=o,
        steps=6,
      )
  for j in range(5):
    y = 0.012 * (j - 2)
    block(
      'Inscription' + tag + str(j),
      (s * (x + 0.03742), y, d * (r - 0.026)),
      (0.0012, 0.0032, 0.015 - (j % 3) * 0.001),
      m['fast'],
      q,
      0.0004,
    )


def corners(spec, root, m):
  for w in spec['wheels']:
    tag = w['label']
    front = tag[0] == 'F'
    h = w['width'] * 0.5
    s = 1 if tag[-1] == 'R' else -1
    pivot = mount('Steer_' + tag, w['center'], root)
    spin = mount('Spin_' + tag, parent=pivot)
    r = 0.263 if front else 0.276
    cup(tag, spin, m, s, h, r)
    spokes(tag, spin, m, s, h, r, not front)
    ceramic(tag, spin, pivot, m, s, h, front)
    suspension(tag, pivot, m, s, front)


def suspension(tag, parent, m, s, front):
  # Pivot follows steering. Attachment offsets are visual estimates.
  d = 0.186 if front else 0.213

  def point(h, z=0):
    return -s * (d + h * 0.147), h, z + (0.019 * h if front else -0.036)

  rail('Damper' + tag, [point(-0.082), point(0.261)], 0.024, m['fast'], parent)
  rail('Rod' + tag, [point(0.248), point(0.364)], 0.012, m['ti'], parent)
  for j, h in enumerate((0.116, 0.129, 0.341)):
    rail(
      'Preload' + tag + str(j),
      [point(h), point(h + 0.011)],
      0.053,
      m['fast' if j == 1 else 'ti'],
      parent,
    )
  spring = []
  for a in run(0, 6.25 * tau, 132):
    x, y, z = point(0.137 + 0.201 * a / (6.25 * tau))
    spring.append((x + 0.044 * cos(a), y, z + 0.044 * sin(a)))
  rail('Coil' + tag, spring, 0.0068, m['acid'], parent, steps=7)
  for j, u in enumerate((-0.129, 0.153)):
    rail(
      'Link' + tag + str(j),
      [(-s * 0.076, -0.092, 0), (-s * 0.219, -0.119, 0.23 * u), (-s * 0.476, -0.147, u)],
      0.022,
      m['ti'],
      parent,
    )
  rail('Carrier' + tag, [(-s * 0.063, 0, 0), point(0)], 0.053, m['fast'], parent)
  if not front:
    rail('Halfshaft' + tag, [point(0), (-s * 0.69, 0.036, -0.075)], 0.021, m['forged'], parent)
    for j in range(5):
      a = 0.231 + 0.011 * j
      rail(
        'Bellows' + tag + str(j),
        [(-s * a, 0, -0.027), (-s * (a + 0.009), 0, -0.027)],
        0.052 - 0.0049 * j,
        m['seal'],
        parent,
      )
  rail(
    'Hydraulic' + tag,
    [
      (-s * 0.117, 0.06, 0.172 if front else -0.154),
      point(0.09),
      point(0.244, 0.069),
      point(0.32, 0.123),
    ],
    0.005,
    m['trim'],
    parent,
    steps=7,
  )
