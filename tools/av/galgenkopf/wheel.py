"""Nine forged radial webs, lipped 19/20-inch seats and handed cooling scoops."""

from math import cos, pi, sin, tau

from flugplatz.form import print_on
from kit import lathe, mesh, mount
from meuspath.form import boxpath, molded, run, skin, xyz


def polar(sign, a, x, r, q=0):
  return sign * x, r * cos(a) - q * sin(a), r * sin(a) + q * cos(a)


def spun(name, s, profile, mat, obj, n=92, off=(0, 0)):
  return lathe(
    name, [(s * x * 0.001, y * 0.001) for x, y in profile], mat, obj, steps=n, center=xyz((0, *off))
  )


def casing(s, k, spin, m, b, h, seat):
  # A rounded shoulder and a broad outer dry land. The two inner water
  # channels and shallow broken outboard sipes sit below the rolling datum.
  section = [
    (-b + 7, seat),
    (-b - 6, seat + 5),
    (-h + 4, seat + 19),
    (-h, 302),
    (-h, 316),
    (-h + 2, 323),
    (-h + 5, 331),
    (-h + 12, 339),
    (-h + 23, 345),
    (-h + 34, 347.5),
  ]
  for x, r, w in [(-0.54, 341.2, 7), (-0.11, 341.5, 6.3), (0.33, 344.8, 4.2)]:
    c = x * h
    section += [
      (c - w - 1, 348),
      (c - w, 347.5),
      (c - w + 2, r + 0.7),
      (c - w + 3, r),
      (c + w - 3, r),
      (c + w - 2, r + 0.7),
      (c + w, 347.5),
      (c + w + 1, 348),
    ]
  section += [
    (h - 34, 347.8),
    (h - 25, 346.1),
    (h - 17, 343.5),
    (h - 10, 339),
    (h - 4, 332.5),
    (h - 2, 326),
    (h - 1.4, 324),
    (h - 1.2, 322),
    (h, 313),
    (h, 297),
    (h - 1, seat + 29),
    (h - 3, seat + 21),
    (b + 6, seat + 12),
    (b + 6, seat + 4),
    (b + 1, seat),
  ]
  spun('Tyre_' + k, s, section, m['rubber'], spin, 128)
  for i, (x, r) in enumerate([(h - 1.4, 322), (h - 0.65, 319), (h - 2, seat + 26)]):
    spun(
      'Flash' + k + str(i),
      s,
      [(x - 2, r - 1), (x + 0.5, r - 0.5), (x + 0.7, r + 0.5), (x - 2, r + 1)],
      m['rubber'],
      spin,
      100,
    )
  verts = []
  faces = []
  for j in range(42):
    t = tau * j / 42
    for side in (-1, 1):
      start = len(verts)
      for x, r in [
        (h - 37, 348.0),
        (h - 25, 346.6),
        (h - 17, 344.0),
        (h - 10.3, 339.7),
        (h - 5.7, 335),
      ]:
        a = t + s * side * (0.003 * (x - h) + 0.00004 * (x - h) ** 2)
        for q in [-1.9, 1.9]:
          verts.append(xyz(polar(s, a, side * x, r, q)))
        if len(verts) > start + 2:
          n = len(verts)
          faces.append((n - 4, n - 3, n - 1, n - 2))
  mesh('ShoulderGrooves' + k, verts, faces, m['darken'], spin)
  m['darken'].use_backface_culling = False
  size = '285/35 ZR 19' if k.startswith('F') else '335/30 ZR 20'
  for i, (word, theta, ht) in enumerate(
    [('STRAHL', 0.48, 24), ('RS 2', -0.53, 17), ('CIRCUIT', pi + 0.45, 21), (size, pi - 0.5, 13)]
  ):

    def ink(u, v, t=theta):
      r = 302 + v
      return polar(s, t - s * u / 302, h + 0.54 - 0.04 * max(0, 293 - r), r)

    print_on('Mould' + k + str(i), word, ink, ht, m['letters'], spin, 0.175, 0.176)


def rim(s, k, spin, m, b, seat):
  spun(
    'BeadSeat' + k,
    s,
    [
      (-b - 6, seat + 9),
      (-b - 8, seat + 5),
      (-b - 8, seat - 4),
      (-b + 8, seat - 10),
      (b - 49, seat - 10),
      (b - 12, seat - 22),
      (b, seat - 22),
      (b + 6, seat - 14),
      (b + 9, seat + 4),
      (b + 8, seat + 9),
      (b + 3, seat + 10),
      (b - 4, seat),
      (-b + 3, seat),
      (-b - 1, seat + 9),
    ],
    m['tray'],
    spin,
  )
  spun(
    'Lip' + k,
    s,
    [
      (b + 6, seat + 7),
      (b + 8, seat + 7),
      (b + 10, seat + 9),
      (b + 9, seat + 11),
      (b + 5, seat + 11),
    ],
    m['mach'],
    spin,
  )
  cap = mount('Scoops' + k, parent=spin)
  # Vanes ramp down from a thick leading edge to a thin trailing lip.
  # Leave an opening to the brake, a separate rib and the return into the rim.
  for i in range(9):
    a = tau * i / 9
    tag = k + str(i)
    loops = []
    for r, x, t, w in [
      (32, b - 49, 14, 15),
      (52, b - 46, 15, 16),
      (79, b - 35, 13, 11),
      (127, b - 21, 11, 6.6),
      (151, b - 12, 10, 5.8),
      (seat - 37, b - 1, 8, 5.3),
      (seat - 23, b, 8, 7),
      (seat - 17, b - 1, 9, 12),
    ]:
      loops.append([polar(s, a, z, r, f) for z, f in boxpath(x, w * 0.06, t, w, 3, 2.3, 3)])
    molded('Rib' + tag, loops, m['mg'], spin)
    loops = []
    for r, x, q, w in [
      (48, b - 44, 12, 7),
      (62, b - 40, 17, 6),
      (82, b - 34, 14, 4),
      (125, b - 21, 8, 3),
      (151, b - 15, 6, 1.5),
    ]:
      loops.append([polar(s, a, z, r, t) for z, t in boxpath(x, q, 8, w, 3, 2, 3)])
    molded('OffsetWeb' + tag, loops, m['core'], spin)
    molded(
      'WebReturn' + tag,
      [
        [polar(s, a, x, r, q) for x, q in boxpath(u, -v, 9, y, 3, 2.5)]
        for r, u, v, y in [
          (39, b - 51, 9, 6),
          (52, b - 42, 16, 9),
          (65, b - 37, 17, 7),
          (92, b - 29, 12, 5),
          (131, b - 20, 8, 4),
          (153, b - 14, 6, 2),
        ]
      ],
      m['core'],
      spin,
    )
    vane = []
    for u in run(0.022, 0.54, 12):
      t = a + s * u
      p = b + 7.5 - 30 * (u / 0.58) ** 2
      vane.append(
        [
          polar(s, t, p + off, r)
          for r, off in [
            (seat * 0.586, -7),
            (seat * 0.577, -1),
            (seat * 0.582, 0),
            (seat * 0.61, 1.8),
            (seat * 0.773, 2.6),
            (seat * 0.867, -1.2),
            (seat * 0.88, -3.1),
            (seat * 0.875, -10),
            (seat * 0.849, -8.7),
            (seat * 0.739, -4.1),
            (seat * 0.602, -5.3),
          ]
        ]
      )
    molded('Scoop' + tag, vane, m['carbon'], cap)
    # A folded chute leaves its inboard end open over the disc.
    chute = []
    for u in run(0.512, 0.69, 7):
      t = a + s * u
      x = b - 15.7 - 169 * (u - 0.512)
      chute.append(
        [polar(s, t, x + q, r * seat) for q, r in [(-2, 0.585), (0, 0.612), (4, 0.812), (1, 0.871)]]
      )
    skin('VentWell' + tag, chute, m['under'], cap, both=True)
    for j, r in enumerate([0.601, 0.858]):
      skin(
        'VentWall' + tag + str(j),
        [
          [polar(s, a + s * u, b + x, r * seat) for x in [-12 - 160 * (u - 0.512), -6]]
          for u in run(0.53, 0.688, 5)
        ],
        m['tray'],
        cap,
        both=True,
      )
    # Separate the nine blades around the forged spokes.
    tie = []
    for r in [seat * 0.568, seat * 0.623, seat * 0.849, seat * 0.886]:
      tie.append([polar(s, a, x, r, q) for x, q in boxpath(b + 3, 0, 7, 6.5, 3.2)])
    molded('ScoopFlange' + tag, tie, m['carbon'], cap)
  spun(
    'Throat' + k,
    s,
    [
      (b - 8, seat * 0.57),
      (b + 7, seat * 0.57),
      (b + 8, seat * 0.583),
      (b + 5, seat * 0.6),
      (b - 0.5, seat * 0.596),
      (b - 6, seat * 0.584),
    ],
    m['carbon'],
    cap,
  )
  t = pi / 9 + s * 0.007
  valve = (cos(t) * (seat - 22), sin(t) * (seat - 22))
  spun(
    'Valve' + k,
    s,
    [(b - 16, 2), (b - 9, 7), (b + 10, 6), (b + 16, 4), (b + 16, 2)],
    m['seal'],
    spin,
    18,
    valve,
  )
  spun(
    'ValveStem' + k,
    s,
    [(b + 12, 1), (b + 12, 4.8), (b + 19, 4.8), (b + 20, 1)],
    m['foil'],
    spin,
    16,
    valve,
  )


def lock(s, k, spin, m, b):
  spun(
    'Boss' + k,
    s,
    [
      (26, 15),
      (26, 38),
      (b - 62, 46),
      (b - 37, 52),
      (b - 26, 46),
      (b - 26, 36),
      (b - 35, 32),
      (b - 35, 14),
    ],
    m['mg'],
    spin,
  )
  spun(
    'Clamp' + k,
    s,
    [(b - 34, 28), (b - 34, 43), (b - 17, 43), (b - 14, 39), (b - 15, 29)],
    m['hub'],
    spin,
  )
  for j in range(18):
    t = tau * j / 18
    molded(
      'NutTab' + k + str(j),
      [[polar(s, t, x, r, q) for x, q in boxpath(b - 22, 0, 8, 4, 1.8, 1.6, 2)] for r in [41, 46]],
      m['hub'],
      spin,
    )
  spun(
    'Socket' + k,
    s,
    [(b - 46, 1), (b - 11, 1), (b - 11, 25), (b - 12, 27), (b - 24, 30), (b - 43, 28)],
    m['wax'],
    spin,
  )

  def mark(u, v):
    return polar(s, 0, b - 10.2, v, -s * u)

  print_on('HubGraphic' + k, 'A1', mark, 18, m['mach'], spin, 0.2, 0.18)


def brake(s, k, spin, knuckle, m, b):
  front = k[0] == 'F'
  r, thick = (199, 38) if front else (190, 34)
  face = b - 83
  # Two friction surfaces join to the bell and 48 curved internal vanes.
  spun(
    'Hat' + k,
    s,
    [
      (face - 23, 28),
      (face - 23, 86),
      (face - 14, 108),
      (face - 5, 108),
      (face + 3, 89),
      (face + 6, 82),
      (face + 6, 28),
    ],
    m['mg'],
    spin,
  )
  for j, x in enumerate([face, face - thick + 10]):
    spun(
      'Disc' + k + str(j),
      s,
      [(x - 10, 102), (x - 10, r - 1), (x - 8, r), (x - 1, r), (x, r - 1), (x, 104), (x - 2, 102)],
      m['rotor'],
      spin,
    )
  vents = []
  loops = []
  for i in range(48):
    t = tau * i / 48
    n = len(vents)
    for v in [0, 0.33, 0.66, 1]:
      for x, q in [
        (face - 9, -2.1),
        (face - 9, 2.1),
        (face - thick + 9, 2.1),
        (face - thick + 9, -2.1),
      ]:
        vents.append(xyz(polar(s, t + s * 0.071 * v * v, x, 108 + v * (r - 10 - 108), q)))
    for a in range(n, n + 12, 4):
      for j in range(4):
        c = a + j
        d = a + (j + 1) % 4
        loops.append([c, d, d + 4, c + 4])
  mesh('Vents' + k, vents, loops, m['rotor'], spin, smooth=False)
  pts = []
  cells = []
  for i in range(32):
    for j in range(4):
      t = tau * i / 32 + s * (j * 0.026 + 0.035 * (i % 2))
      y = 112 + (r - 129) * j / 3 + 6 * (i % 2)
      n = len(pts)
      for l in range(9):
        a = tau * l / 9
        pts.append(xyz(polar(s, t, face + 0.32, y + 3.35 * cos(a), 3.35 * sin(a))))
      cells.append(list(range(n, n + 9)))
  mesh('Perforations' + k, pts, cells, m['darken'], spin)
  for i in range(10):
    a = tau * i / 10
    spun(
      'Float' + k + str(i),
      s,
      [(face - 3, 1.1), (face - 3, 7.6), (face + 5, 7.6), (face + 6, 4), (face + 6, 1.1)],
      m['disc'],
      spin,
      14,
      (cos(a) * 96, sin(a) * 96),
    )
  side = pi / 2 if front else -pi / 2
  extent = 0.597 if front else 0.493
  # A horseshoe around the outer edge leaves clearance on both faces.
  alloy = []
  for u in run(-1, 1, 16):
    thickening = 1 - abs(u) ** 4
    h = face + 18 + 14 * thickening
    inner = r - 34 - 46 * thickening
    alloy.append(
      [
        polar(s, side + u * extent, x, y)
        for x, y in [
          (face + 5, inner),
          (h - 5, inner),
          (h, inner + 6),
          (h, r + 5),
          (h - 7, r + 12),
          (face - thick - 19, r + 12),
          (face - thick - 28, r + 5),
          (face - thick - 28, inner + 7),
          (face - thick - 23, inner),
          (face - thick - 5, inner),
          (face - thick - 5, r + 4),
          (face + 5, r + 4),
        ]
      ]
    )
  molded('Caliper' + k, alloy, m['clamp'], knuckle, 1.7)
  for i, u in enumerate([-0.31, 0, 0.31] if front else [-0.205, 0.205]):
    t = side + u
    spun(
      'Piston' + k + str(i),
      s,
      [(face + 19, 1), (face + 19, 24), (face + 33, 24), (face + 36, 19), (face + 36, 1)],
      m['clamp'],
      knuckle,
      28,
      (cos(t) * (r - 40), sin(t) * (r - 40)),
    )
  molded(
    'PadPlate' + k,
    [
      [polar(s, side + u, x, y) for x, y in boxpath(face + 32.6, r - 40, 3.4, 11, 1.6)]
      for u in run(-0.257, 0.257, 10)
    ],
    m['clamp'],
    knuckle,
  )

  def words(u, v):
    return polar(s, side - s * u / (r - 40), face + 36.45, r - 40 + v)

  print_on('BrakeMark' + k, 'APEX', words, 15, m['darken'], knuckle, 0.18, 0.137)


def corner(w, root, m):
  k = w['label']
  s = -1 if k.endswith('L') else 1
  knuckle = mount('Steer_' + k, w['center'], root)
  spin = mount('Spin_' + k, parent=knuckle)
  b, seat = (127, 241.3) if k[0] == 'F' else (152.4, 254)
  casing(s, k, spin, m, b, 500 * w['width'], seat)
  rim(s, k, spin, m, b, seat)
  lock(s, k, spin, m, b)
  brake(s, k, spin, knuckle, m, b)
