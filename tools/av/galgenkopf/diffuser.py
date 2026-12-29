"""Lower tunnels and triple exit.

The two auxiliary pipes spring from a web below the rolled central outlet.
Use the outside of the carbon collar for the aft datum, 2,378 mm.
"""

from math import cos, pi, sin

from flugplatz.form import pair, ribs
from kit import lathe, material
from meuspath.form import curve, ease, run, seam, skin, xyz
from meuspath.grille import screen

from .transom import rear


def tip(x, y, z, r, tag, par, m):
  # Rows of the inner tube are dark from the soot and recessed, with
  # two heat-stained rolled beads still catching the ground reflection.
  def ring(name, section, mat):
    lathe(
      name + tag,
      [(d * 0.001, w * r * 0.001) for d, w in section],
      m[mat],
      par,
      axis=2,
      center=xyz((x, y, z)),
      steps=64 if r > 40 else 32,
    )

  ring(
    'Bore',
    [
      (-208, 0.774),
      (-62, 0.849),
      (-51, 0.885),
      (-31, 0.889),
      (-24, 0.867),
      (-4, 0.912),
      (-6, 0.95),
      (-208, 0.96),
    ],
    'burn',
  )
  ring(
    'Tip',
    [
      (-18, 0.871),
      (-12, 0.894),
      (-5, 0.916),
      (-1, 0.943),
      (0, 0.973),
      (-2, 1),
      (-11, 0.993),
      (-27, 0.922),
    ],
    'hot',
  )
  ring(
    'Fold', [(-8, 0.944), (-1, 0.959), (0, 0.984), (-2, 1.012), (-5, 1.02), (-14, 0.988)], 'pipe'
  )
  ring('Trap', [(-217, 0.003), (-215, 0.94), (-205, 0.941), (-205, 0.003)], 'darken')
  ring('InnerSeam', [(-52, 0.87), (-50, 0.85), (-45, 0.866), (-45, 0.91), (-51, 0.92)], 'hot')


def exhaust(par, m):
  m.update(
    hot=material('FoldedSteel', 0x8B8072, 0.422, 0.691),
    burn=material('BurntEnd', 0x262226, 0.642, 0.208),
  )
  tip(0, 224, 2372, 72, 'Centre', par, m)
  for s, k in pair():
    tip(s * 54, 126, 2361, 31, k, par, m)

  def collar(t, d):
    r = 83 + d
    return r * cos(t), 224 + r * sin(t), 2378 - 0.21 * (d + 1)

  skin(
    'OuterCollar',
    [[collar(t, d) for t in run(-0.08, pi + 0.08, 37)] for d in [-1, 0, 4, 6]],
    m['mg'],
    par,
    both=True,
  )
  lathe(
    'OuterShroud',
    [
      (2.269, 0.089),
      (2.343, 0.086),
      (2.375, 0.085),
      (2.378, 0.083),
      (2.378, 0.078),
      (2.371, 0.076),
      (2.259, 0.076),
    ],
    m['carbon'],
    par,
    axis=2,
    center=(0, 0.224, 0),
    steps=84,
  )
  lathe(
    'HeatBreak',
    [(2.275, 0.074), (2.367, 0.075), (2.369, 0.071), (2.294, 0.066)],
    m['burn'],
    par,
    axis=2,
    center=(0, 0.224, 0),
    steps=70,
  )

  def path(u, v, d):
    # Clip the grille to the crown of the tube so it does not pass
    # across the three apertures when viewed directly from behind.
    x = 113 * u
    lo = 224 + max(0, 83**2 - x**2) ** 0.5
    return x, lo + (322 - lo) * (0.5 + 0.5 * v), 2292 - d

  screen('Exhaust', par, path, m['mg'], m['darken'], 112, 22, 12, 1.15, reverse=True)
  for s, k in pair():
    seal = [
      (s * x, y, 2354 - z)
      for x, y, z in [
        (72, 192, 0),
        (86, 163, 1),
        (92, 135, 2),
        (87, 112, 2),
        (72, 95, 1),
        (54, 91, 1),
        (34, 97, 1),
        (12, 116, 0),
        (0, 121, 0),
      ]
    ]
    seam('SideWeb' + k, seal, 4.7, m['hot'], par)
    seam(
      'EndBrace' + k,
      [(0, 123, 2354), (s * 18, 137, 2354), (s * 26, 151, 2354), (s * 35, 157, 2354)],
      3.7,
      m['hot'],
      par,
    )
    seam(
      'ExhaustBand' + k,
      [
        (s * x, y, 2320)
        for x, y in [
          (0, 326),
          (89, 326),
          (109, 319),
          (118, 312),
          (106, 259),
          (99, 206),
          (94, 147),
          (89, 93),
        ]
      ],
      4.3,
      m['mg'],
      par,
    )


def channel(x):
  return curve(
    [
      (0, 306, 2343),
      (108, 304, 2350),
      (157, 301, 2357),
      (336, 298, 2345),
      (417, 292, 2322),
      (505, 271, 2285),
      (562, 233, 2234),
      (632, 152, 2168),
      (694, 102, 2134),
      (730, 98, 2111),
      (810, 97, 2051),
    ],
    x,
  )


def capping(s, k, par, m):
  xs = sorted({*run(0, 810, 49), 106, 119, 154, 475, 526, 624, 719, 803})

  def edge(x, t):
    y, z = channel(x)
    x1 = x - 25 * ease(0, 179, x) * ease(432, 706, x)
    h = curve(
      [
        (0, 377),
        (438, 366),
        (495, 357),
        (572, 311),
        (636, 259),
        (679, 213),
        (706, 141),
        (766, 144),
        (810, 128),
      ],
      x,
    )[0]
    nose = rear(x1, h) + 17 + 45 * ease(694, 365, x) - 62 * ease(684, 810, x)
    return s * (x + (x1 - x) * t), y + (h - y) * t, z + (nose - z) * t + 14 * (1 - t) * t

  skin(
    'DiffuserRim' + k,
    [[edge(x, t) for x in xs] for t in run(0, 1, 11)],
    m['carbon'],
    par,
    flip=s < 0,
  )
  seam('DiffuserLip' + k, [edge(x, 0) for x in xs if x >= 154], 4.31, m['mg'], par)
  skin(
    'Rebate' + k,
    [[(x, y - d, z - 1.3 * d - 9) for d in (0, 7, 14)] for x, y, z in [edge(x, 1) for x in xs]],
    m['tray'],
    par,
    both=True,
  )
  # The inner wall folds around the outlet and curls into the upper lip.
  row = [
    (99, 85),
    (106, 127),
    (112, 191),
    (116, 238),
    (121, 271),
    (129, 287),
    (138, 296),
    (154, 302),
  ]
  skin(
    'InnerWall' + k,
    [
      [
        (s * (x + d), y, 2357 - 8 * ease(302, 85, y) - e)
        for d, e in [(0, 0), (8, 2), (12, 25), (25, 83), (27, 204)]
      ]
      for x, y in row
    ],
    m['carbon'],
    par,
    both=True,
  )
  seam(
    'InnerBend' + k, [(s * x, y, 2357 - 8 * ease(302, 85, y)) for x, y in row], 4.51, m['mg'], par
  )
  skin(
    'InnerSide' + k,
    [[(s * (x - 7), y, z) for z in (2354 - 8 * ease(302, 85, y), 2312, 2244)] for x, y in row],
    m['tray'],
    par,
    both=True,
  )
  # Leading surface of the tunnel. Exit starts rising before the rear
  # arch closes. The floor remains narrow until it clears the tyre.
  rows = []
  for t in run(0, 1, 27):
    row = []
    for u in run(0, 1, 34):
      x = 119 + (566 + 103 * t) * u
      y, z = channel(x)
      row.append((s * x, 89 + (y - 90) * t**1.69, 1740 + (z - 1740) * t))
    rows.append(row)
  skin('ExitTunnel' + k, rows, m['tray'], par, both=True)
  for i, x in enumerate((145, 258, 384, 499)):
    h, z = channel(x)
    curve1 = [
      (1740, 87),
      (1860, 104),
      (2052, 159),
      (z - 152, h - 59),
      (z - 58, h - 27),
      (z - 8, h),
      (z - 13, 102),
      (z - 34, 80),
      (2050, 79),
      (1811, 81),
    ]
    ribs('Strake' + k + str(i), s, curve1, (x - 3.8, x + 3.8), m['carbon'], par, 1.3)
    seam('FoldLine' + k + str(i), [(s * x, y, v) for v, y in curve1[5:8]], 2.15, m['mg'], par)
  skin(
    'BladeShelf' + k,
    [
      [(s * x, 161 + 5 * t, channel(x)[1] - 19 - 96 * t) for x in run(111, 625, 33)]
      for t in run(0, 1, 6)
    ],
    m['carbon'],
    par,
    both=True,
  )
  seam(
    'BladeLip' + k,
    [(s * x, 161, channel(x)[1] - 19) for x in run(111, 625, 34)],
    3.11,
    m['mg'],
    par,
  )
  x = 228
  y = 273
  z = channel(x)[1] - 7
  lathe(
    'Pickup' + k,
    [
      (-0.076, 0.014),
      (-0.011, 0.012),
      (0.001, 0.011),
      (0.003, 0.008),
      (0.001, 0.007),
      (-0.077, 0.008),
    ],
    m['pipe'],
    par,
    axis=2,
    center=xyz((s * x, y, z)),
    steps=24,
  )
  lathe(
    'PickupCap' + k,
    [(-0.011, 0.0003), (-0.01, 0.011), (-0.001, 0.009), (-0.001, 0.0003)],
    m['under'],
    par,
    axis=2,
    center=xyz((s * x, y, z)),
    steps=24,
  )


def tailtray(par, m):
  exhaust(par, m)
  for s, k in pair():
    capping(s, k, par, m)
