"""Covered 18-inch wheels, including the ventilated assembly through the centre."""

from math import cos, pi, sin, tau

from kit import lathe, mount
from meuspath.form import molded, run, seam, skin, xyz

from .form import print_on


def circle(s, parent, key, profile, mat, n=80, centre=(0, 0)):
  return lathe(
    key,
    [(s * x * 0.001, r * 0.001) for x, r in profile],
    mat,
    parent,
    center=xyz((0, *centre)),
    steps=n,
  )


def polar(s, t, x, r, f=0):
  return s * x, r * cos(t) - f * sin(t), r * sin(t) + f * cos(t)


def corner(w, root, m):
  k = w['label']
  s = -1 if k.endswith('L') else 1
  knuckle = mount('Steer_' + k, w['center'], root)
  spin = mount('Spin_' + k, parent=knuckle)
  # A near-flat contact band with round shoulders, two mould seams, and
  # a real radial return to the metal seat on both sides of the casing.
  right = [
    (137, 228.6),
    (144, 231),
    (150, 240),
    (150, 248),
    (156, 254),
    (160, 261),
    (160.6, 264),
    (162, 265),
    (163.8, 275),
    (165, 290),
    (165, 305),
    (164, 315),
    (163, 319),
    (162.4, 320),
    (162.3, 324),
    (160, 331),
    (156, 337),
    (149, 344),
    (141, 349),
    (132, 353),
    (123, 356),
    (110, 358),
    (98, 359),
    (76, 359.6),
    (71, 359.6),
    (70.45, 359.23),
    (69.55, 359.23),
    (69, 359.65),
    (46, 360),
  ]
  profile = right + [(-x, r) for x, r in reversed(right)]
  circle(s, spin, 'Tyre_' + k, profile, m['rubber'], 100)
  for i, (r, x) in enumerate([(270, 163.2), (277, 164.3), (314, 164.4), (324, 162.8)]):
    circle(
      s,
      spin,
      'Seam' + k + str(i),
      [(x - 0.9, r - 0.9), (x + 0.33, r - 0.73), (x + 0.4, r + 0.4), (x - 0.94, r + 0.95)],
      m['rubber'],
    )
  for j, (theta, word, h) in enumerate(
    [(0, 'FLUGPLATZ', 32), (pi, 'NORD 06', 31), (pi / 2, 'F1', 17), (-pi / 2, '330/40 R18', 13)]
  ):

    def place(u, v, theta=theta):
      return polar(s, theta - s * u / 297, 165.68 - 0.0025 * max(0, abs(v) - 3) ** 2, 297 + v)

    print_on('Sidewall' + k + str(j), word, place, h, m['sidewall'], spin, 0.145, 0.192)
  wheel(s, k, spin, m)
  brake(s, k, spin, knuckle, m)
  fairing(s, k, mount('Seal_' + k, parent=spin), m)


def wheel(s, k, spin, m):
  circle(
    s,
    spin,
    'Forging' + k,
    [
      (-155, 227),
      (-154, 232),
      (-146, 234),
      (-139, 229),
      (-78, 229),
      (-59, 222),
      (48, 222),
      (71, 229),
      (136, 229),
      (143, 236),
      (150, 234),
      (152, 225),
      (142, 214),
      (104, 201),
      (87, 202),
      (82, 212),
      (51, 215),
      (-64, 215),
      (-85, 222),
      (-145, 222),
    ],
    m['mg'],
  )
  circle(
    s,
    spin,
    'RimLip' + k,
    [(144, 233), (148, 237), (152, 236.7), (154, 231), (153, 228), (148, 229)],
    m['rimedge'],
  )
  circle(
    s,
    spin,
    'Boss' + k,
    [
      (29, 42),
      (36, 74),
      (57, 82),
      (86, 75),
      (89, 66),
      (84, 43),
      (90, 33),
      (94, 26),
      (87, 21),
      (41, 20),
    ],
    m['hub'],
    48,
  )
  for i in range(10):
    t = (i + 0.5) * tau / 10

    def section(x, r, width, depth, t=t):
      return [
        polar(s, t, x + dx, r, f)
        for dx, f in [
          (-depth, -width * 0.74),
          (-depth + 3, -width),
          (-3, -width),
          (0, -width + 3),
          (0, -width * 0.4),
          (-3, -width * 0.31),
          (-3, width * 0.31),
          (0, width * 0.4),
          (0, width - 3),
          (-3, width),
          (-depth + 3, width),
          (-depth, width * 0.74),
        ]
      ]

    molded(
      'CChannel' + k + str(i),
      [
        section(*a)
        for a in [
          (80, 61, 18, 29),
          (88, 77, 19, 33),
          (98, 112, 16, 39),
          (120, 161, 15, 37),
          (135, 196, 17, 31),
          (141, 209, 23, 39),
        ]
      ],
      m['mg'],
      spin,
      0.38,
    )
    if i % 2 == 0:
      q = i * tau / 10
      axis = (55 * cos(q), 55 * sin(q))
      circle(
        s, spin, 'Recess' + k + str(i), [(87, 12), (90, 12), (91, 9), (88, 8)], m['void'], 20, axis
      )
      circle(
        s,
        spin,
        'Bolt' + k + str(i),
        [(83, 9), (99, 9), (101, 7), (101, 2), (82, 2)],
        m['hub'],
        6,
        axis,
      )
  circle(s, spin, 'DustCap' + k, [(79, 22), (99, 24), (107, 19), (107, 14), (88, 12)], m['hub'], 32)
  circle(s, spin, 'Nut' + k, [(92, 14), (111, 14), (113, 12), (113, 6), (98, 5)], m['dark'], 12)


def brake(s, k, spin, carrier, m):
  front = k.startswith('F')
  r = 172 if front else 163
  circle(
    s,
    spin,
    'BrakeDisc' + k,
    [
      (-37, 87),
      (-37, r - 3),
      (-34, r),
      (-25, r),
      (-25, r - 14),
      (-10, r - 14),
      (-10, r),
      (-1, r),
      (1, r - 3),
      (1, 84),
    ],
    m['rotor'],
    64,
  )
  circle(
    s,
    spin,
    'DriveBell' + k,
    [
      (-29, 107),
      (-4, 107),
      (1, 96),
      (22, 81),
      (34, 72),
      (38, 43),
      (37, 30),
      (12, 31),
      (7, 65),
      (-24, 82),
    ],
    m['hub'],
    56,
  )
  for i in range(24):
    q = i * tau / 24
    molded(
      'Vane' + k + str(i),
      [
        [polar(s, q, x, y, z) for y, z in [(r - 17, -6), (r - 17, -1), (r, -7), (r, -12)]]
        for x in [-26, -9]
      ],
      m['rotor'],
      spin,
      smooth=False,
    )
  for i in range(3):
    d = r - i * 19 - 8
    circle(
      s,
      spin,
      'BrakeTrack' + k + str(i),
      [(0.8, d), (1.4, d + 0.6), (1.33, d + 1.2), (0.85, d + 1.8)],
      m['boot'],
      48,
    )
  # The bridge, cylinder castings, bleed screw and brake line remain on
  # the upright as the bell and two swept faces turn with the road wheel.
  suffix = 1 if front else -1
  theta = suffix * pi * 0.538
  rings = []
  for a in run(-0.53, 0.53, 16):
    stretch = (a / 0.53) ** 6
    rings.append(
      [
        polar(s, theta + a, x, y)
        for x, y in [
          (-72, r - 38 + 12 * stretch),
          (-72, r + 9),
          (-58, r + 24 - 10 * stretch),
          (30, r + 24 - 10 * stretch),
          (43, r + 11),
          (43, r - 39 + 10 * stretch),
          (11, r - 39 + 10 * stretch),
          (8, r + 4),
          (-45, r + 4),
          (-45, r - 38 + 12 * stretch),
        ]
      ]
    )
  molded('Bridge' + k, rings, m['boot'], carrier, 2.2)
  for i in [-1, 0, 1]:
    t = theta + i * 0.287
    circle(
      s,
      carrier,
      'OuterPiston' + k + str(i),
      [(40, 19), (47, 19), (52, 16), (52, 4), (40, 4)],
      m['hub'],
      20,
      ((r - 12) * cos(t), (r - 12) * sin(t)),
    )
    centre = ((r - 12) * cos(t), (r - 12) * sin(t))
    circle(
      s,
      carrier,
      'BackCup' + k + str(i),
      [(-69, 20), (-78, 19), (-81, 13), (-81, 10), (-74, 8), (-72, 3), (-69, 3)],
      m['boot'],
      18,
      centre,
    )
    circle(
      s,
      carrier,
      'BackPin' + k + str(i),
      [(-74, 8), (-82, 7.5), (-83, 6), (-83, 3), (-72, 3)],
      m['hub'],
      6,
      centre,
    )
  circle(
    s,
    carrier,
    'Banjo' + k,
    [(-69, 9), (-83, 9), (-83, 2), (-69, 2)],
    m['heat'],
    6,
    (39, suffix * 152),
  )
  circle(
    s,
    carrier,
    'CarrierInner' + k,
    [(-114, 41), (-129, 49), (-134, 48), (-134, 32), (-125, 20), (-114, 21)],
    m['mg'],
    32,
  )
  circle(
    s,
    carrier,
    'Stub' + k,
    [(-123, 33), (-117, 48), (-57, 54), (-50, 76), (-35, 76), (-35, 9), (-123, 9)],
    m['hub'],
    30,
  )
  seam(
    'Braided' + k,
    [
      (-107 * s, 32, suffix * 19),
      (-106 * s, 82, suffix * 78),
      (-108 * s, 72, suffix * 118),
      (-91 * s, 45, suffix * 141),
      (-65 * s, 39, suffix * 152),
    ],
    5,
    m['heat'],
    carrier,
  )


def fairing(s, k, seal, m):
  circle(
    s,
    seal,
    'Aerodisc' + k,
    [
      (138, 214),
      (148, 225),
      (154, 226),
      (155, 215),
      (155, 204),
      (154, 112),
      (153, 73),
      (151, 66),
      (147, 63),
      (134, 63),
      (129, 60),
      (126, 60),
      (126, 68),
      (147, 72),
      (150, 185),
    ],
    m['carbon'],
    92,
  )
  circle(
    s,
    seal,
    'Reveal' + k,
    [(151, 226), (154, 229), (155, 229), (155, 226), (154, 224), (152, 224)],
    m['rimedge'],
  )
  circle(
    s, seal, 'CentreBore' + k, [(134, 63), (131, 61), (126, 61), (124, 63), (130, 65)], m['hub'], 48
  )
  for i in range(5):
    t = i * tau / 5 + 0.12
    skin(
      'Balance' + k + str(i),
      [[polar(s, a, 155.32, r) for r in [218, 221.6]] for a in run(t, t + 0.21, 6)],
      m['rimedge'],
      seal,
      both=True,
    )
    centre = (210 * cos(t), 210 * sin(t))
    circle(
      s,
      seal,
      'Fastener' + k + str(i),
      [(154, 6), (156, 6), (157, 4), (157, 1.9), (154, 1.9)],
      m['hub'],
      14,
      centre,
    )
    circle(
      s,
      seal,
      'Pin' + k + str(i),
      [(155, 1.9), (157.4, 1.9), (157.4, 0.7), (155, 0.7)],
      m['rimedge'],
      6,
      centre,
    )
