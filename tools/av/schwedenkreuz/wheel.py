"""310/710 slicks and split-spoke 18-inch wheels. Only the upright stays put."""

from math import pi, tau

from flugplatz.form import print_on
from flugplatz.wheel import circle, polar
from kit import mount
from meuspath.form import molded, run, seam, skin


def casing(k, s, spin, m):
  shoulder = [
    (129, 228.6),
    (136, 230),
    (140, 238),
    (140, 247),
    (144, 252),
    (146, 254),
    (148, 262),
    (153, 279),
    (154, 284),
    (154.45, 286),
    (154.31, 287),
    (155, 295),
    (155, 303),
    (154, 309),
    (153.2, 312),
    (153.3, 313.5),
    (152, 319),
    (149, 327),
    (146, 333),
    (141, 339),
    (134, 345),
    (126, 349),
    (116, 352),
    (102, 353.7),
    (85, 354.32),
    (74, 354.47),
    (73.37, 354.05),
    (72.41, 354.05),
    (71.94, 354.52),
    (60, 354.8),
    (38, 355),
  ]
  circle(
    s, spin, 'Tyre_' + k, shoulder + [(-x, r) for x, r in reversed(shoulder)], m['rubber'], 112
  )
  for i, (x, r) in enumerate(((149, 264), (154.39, 285), (153, 313))):
    circle(
      s,
      spin,
      'Ply' + k + str(i),
      [(x - 0.9, r - 1.7), (x + 0.72, r - 0.6), (x + 0.81, r + 0.6), (x - 0.7, r + 1.9)],
      m['relief'],
      96,
    )
  # Low-contrast raised type on the cylindrical part of the wall.
  for i, (t, txt, h, mat) in enumerate(
    (
      (0.03, '310/710-18', 13, 'relief'),
      (1.74, 'DRY P1', 19, 'relief'),
      (2.49, '19 18', 11, 'clamp'),
      (3.53, 'S05', 15, 'relief'),
      (4.53, 'ARC SPORT', 20, 'relief'),
      (5.63, '7A', 13, 'chalk'),
    )
  ):
    print_on(
      'Compound' + k + str(i),
      txt,
      lambda u, v, t=t: polar(s, t - s * u / 298, 155.52, 298 + v),
      h,
      m[mat],
      spin,
      0.062,
      0.119,
    )
  hand = {'FL': 2.97, 'FR': 2.6, 'RL': 3.29, 'RR': 3.01}[k]
  print_on(
    'CornerMark' + k,
    k,
    lambda u, v: polar(s, hand - s * u / 300, 155.78 - 0.003 * v * v, 300 + v - 0.23 * u),
    27,
    m['crayon'],
    spin,
    0.11,
    0.109,
  )
  for i, t in enumerate((0.49, 3.87, 5.22)):
    for j in range(3):
      a = t + j * 0.045
      seam(
        'Datum' + k + str(i) + str(j),
        [polar(s, a, 155.4, r, (r - 299) * 0.25) for r in (294, 306)],
        0.93,
        m['relief'],
        spin,
        5,
      )


def spoke(k, s, t, spin, m):
  for d, ch in ((-1, 'A'), (1, 'B')):
    # Radius, depth at polished edge, tangential offset, half breadth, rib depth.
    series = [
      (45, 82, 8, 11.55, 33),
      (63, 87, 9.4, 12.5, 31),
      (81, 95, 10.45, 11.1, 27),
      (97, 104, 11.2, 8.74, 25),
      (113, 113, 14.6, 7.35, 23),
      (154, 125, 29, 6.04, 19),
      (189, 133, 41, 6.53, 21),
      (203, 134, 48, 7.25, 24),
      (211, 132, 51, 12.2, 29),
    ]
    molded(
      'Fork' + k + ch,
      [
        [
          polar(s, t, x - u, r, d * (a + v * w))
          for u, v in (
            (0, -0.41),
            (0, 0.41),
            (1.8, 0.87),
            (4, 1),
            (b - 4, 0.9),
            (b, 0.52),
            (b, -0.52),
            (b - 4, -0.9),
            (4, -1),
            (1.8, -0.87),
          )
        ]
        for r, x, a, w, b in series
      ],
      m['mg'],
      spin,
    )
    seam(
      'Flash' + k + ch,
      [polar(s, t, x - 0.8, r, d * (a + 0.51 * w)) for r, x, a, w, _ in series[1:-1]],
      0.51,
      m['lip'],
      spin,
      5,
    )


def disc(k, s, spin, upright, m):
  f = k.startswith('F')
  for i, x in enumerate((9, 31)):
    circle(
      s,
      spin,
      'Braking' + k + str(i),
      [(x - 5, 121), (x + 5, 121), (x + 5, 184), (x + 4, 186), (x - 5, 186)],
      m['rotor'],
      76,
    )
  for j in range(42):
    a = j * tau / 42
    molded(
      'DuctVane' + k + str(j),
      [
        [polar(s, a + u, x, r, offset) for x, offset in ((13, -3), (13, 3), (27, 3), (27, -3))]
        for u, r in ((0, 128), (0.023, 163), (0.04, 183))
      ],
      m['rotor'],
      spin,
    )
  circle(
    s,
    spin,
    'Hat' + k,
    [(-1, 44), (3, 126), (14, 129), (28, 128), (34, 120), (42, 77), (44, 36)],
    m['dark'],
    112,
  )
  for j in range(12):
    a = j * tau / 12
    circle(
      s,
      spin,
      'Bobbin' + k + str(j),
      [(31, 2), (32, 6.8), (39, 7.2), (41, 6), (41, 2.8)],
      m['clamp'],
      10,
      polar(s, a, 0, 112)[1:],
    )
  # Caliper on the inner wheelbase side of each axle.
  c = pi * 0.53 if f else -pi * 0.53
  molded(
    'Caliper' + k,
    [
      [
        polar(s, t, x, r)
        for x, r in (
          (-24, 151),
          (-18, 130),
          (55, 127),
          (65, 143),
          (63, 170),
          (50, 188),
          (37, 195),
          (-6, 195),
          (-27, 177),
        )
      ]
      for t in run(c - 0.544, c + 0.544, 12)
    ],
    m['clamp'],
    upright,
    1,
  )
  for i in range(3 if f else 2):
    t = c + (0.345 * (i - 1) if f else 0.248 * (2 * i - 1))
    p = polar(s, t, 0, 151)[1:]
    circle(
      s,
      upright,
      'Pot' + k + str(i),
      [(60, 1), (61, 21), (68, 20), (70, 17), (70, 1)],
      m['clamp'],
      24,
      p,
    )
    circle(s, upright, 'Bleed' + k + str(i), [(70, 3), (70, 7), (74, 7), (74, 2)], m['dark'], 8, p)
  seam(
    'Return' + k,
    [polar(s, t, 49, 181) for t in run(c - 0.5, c + 0.5, 13)],
    2.26,
    m['lock'],
    upright,
  )
  seam(
    'Flex' + k,
    [
      polar(s, c + 0.28, x, r)
      for x, r in ((-20, 162), (-55, 150), (-108, 122), (-140, 50), (-144, 0))
    ],
    6,
    m['tray'],
    upright,
  )
  circle(
    s,
    upright,
    'CV' + k,
    [(-164, 4), (-164, 43), (-133, 55), (-28, 45), (14, 31), (15, 4)],
    m['tray'],
    24,
  )


def wheel(w, root, m):
  k = w['label']
  s = 1 if k.endswith('R') else -1
  upright = mount('Steer_' + k, w['center'], root)
  spin = mount('Spin_' + k, parent=upright)
  casing(k, s, spin, m)
  disc(k, s, spin, upright, m)
  circle(
    s,
    spin,
    'Rim_' + k,
    [
      (-137, 239),
      (-144, 236),
      (-143, 221),
      (-127, 214),
      (60, 206),
      (123, 204),
      (138, 207),
      (141, 218),
      (141, 237),
      (138, 240),
      (131, 229),
      (110, 228.6),
      (-121, 228.6),
    ],
    m['mg'],
    96,
  )
  circle(
    s,
    spin,
    'AeroRing' + k,
    [(131, 195), (139, 195), (144, 203), (146, 212), (147, 241), (145, 246), (134, 240)],
    m['carbon'],
    112,
  )
  circle(
    s,
    spin,
    'BarrelLining' + k,
    [(-127, 214), (60, 206), (123, 204), (122, 202), (-122, 212)],
    m['tray'],
    88,
  )
  for i, (r, x) in enumerate(((202, 144), (245, 146))):
    circle(
      s,
      spin,
      'RingCut' + k + str(i),
      [(x - 1, r - 1.8), (x + 1, r - 1.18), (x + 0.8, r + 0.53), (x - 2, r + 1.3)],
      m['lip'],
      112,
    )
  for i in range(7):
    spoke(k + str(i), s, i * tau / 7 + 0.16, spin, m)
  circle(
    s,
    spin,
    'Web' + k,
    [(20, 24), (39, 59), (70, 61), (85, 55), (90, 45), (79, 35), (74, 23)],
    m['mg'],
  )
  circle(s, spin, 'WireLock' + k, [(83, 40), (90, 40), (94, 44), (92, 47), (84, 49)], m['lock'], 64)
  circle(
    s,
    spin,
    'CentreNut' + k,
    [(67, 6), (67, 30), (79, 36), (93, 33), (105, 29), (112, 26), (114, 19), (112, 5)],
    m['nut'],
    12,
  )
  circle(
    s,
    spin,
    'Stub' + k,
    [(96, 1), (97, 21), (110, 22), (116, 18), (119, 12), (120, 1)],
    m['lip'],
    36,
  )
  for i in range(14):
    t = i * tau / 14
    seam(
      'Castle' + k + str(i),
      [polar(s, t, x, r) for x, r in ((80, 30), (94, 37), (102, 33))],
      2.72,
      m['tray'],
      spin,
      6,
    )
  t = 2.923
  circle(
    s,
    spin,
    'Balance' + k,
    [(145, 0.5), (145, 10), (148, 10), (148, 0.5)],
    m['dot'],
    21,
    polar(s, t, 0, 228)[1:],
  )
  print_on(
    'Set' + k,
    'SET 4A',
    lambda u, v: polar(s, t - s * u / 208, 147.8, 209 + v),
    9.2,
    m['chalk'],
    spin,
    w=0.134,
  )
  skin(
    'Tag' + k,
    [[polar(s, 6.117 + u, 147.8, r) for u in run(-0.069, 0.069, 8)] for r in (214, 227)],
    m['chalk'],
    spin,
    both=True,
  )
  seam(
    'Stem' + k,
    [polar(s, -0.79, x, r) for x, r in ((101, 215), (110, 194), (124, 180))],
    4.8,
    m['seal'],
    spin,
  )
