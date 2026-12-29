"""The rear face rolls into the wheel deflector and a deep lower cut.

Parameter u walks from the midline over the lamps (0 to 1), around the
corner to the diffuser (1 to 2), and back to the midline (2 to 3).
"""

from flugplatz.form import billet, pair, print_on
from kit import lathe, material, mesh
from meuspath.form import curve, ease, outer, run, seam, skin, xyz

from .section import END, centre, shoulders, steps

SIDE = [
  (1, 873, 621, 2184.064),
  (1.135, 901, 571, 2164),
  (1.267, 920, 488, 2136),
  (1.439, 932, 371, 2103),
  (1.624, 933, 231, 2062),
  (1.774, 918, 161, 2041),
  (1.914, 872, 112, 2038),
  (2, 818, 104, 2043),
  (2.083, 711, 104, 2069),
  (2.184, 642, 127, 2102),
  (2.331, 568, 213, 2177),
  (2.463, 502, 272, 2226),
  (2.61, 412, 299, 2278),
  (2.789, 243, 307, 2309),
  (3, 0, 308, 2329),
]
BEZEL = [
  (0, 0, 690),
  (0.242, 237, 684),
  (0.489, 451, 681),
  (0.683, 602, 687),
  (0.866, 746, 682),
  (0.954, 795, 666),
  (1, 828, 640),
  (1.151, 854, 584),
  (1.267, 866, 515),
  (1.439, 865, 403),
  (1.624, 855, 313),
  (1.774, 836, 276),
  (1.914, 797, 254),
  (2, 739, 247),
  (2.095, 680, 245),
  (2.204, 642, 253),
  (2.33, 585, 306),
  (2.466, 508, 355),
  (2.614, 390, 368),
  (2.796, 245, 371),
  (3, 0, 372),
]


def rear(x, y):
  return 2304 - 0.000193 * x * x - 0.00018 * (y - 550) ** 2


def rim(s, u):
  if u >= 1:
    x, y, z = curve(SIDE, u)
    return s * x, y, z
  if u < 0.582:
    return centre(s, END, u / 0.582)
  return curve([(i / 15, *p) for i, p in enumerate(shoulders(s, END))], (u - 0.582) / 0.418)


def bead(s, u):
  x, y = curve(BEZEL, u)
  return s * x, y, rear(x, y)


def halo(s, k, par, m):
  us = sorted(
    {
      *run(0, 0.582, 18),
      *run(0.582, 1, 15),
      *run(1, 2, 31),
      *run(2, 3, 47),
      *[p[0] for p in SIDE],
      *[p[0] for p in BEZEL if p[0] > 1],
    }
  )

  def at(u, t):
    start = rim(s, u)
    end = bead(s, u)
    x, y, z = outer(start, end, t)
    x += s * ease(0.76, 1.41, u) * ease(2.23, 1.81, u) * 9 * (1 - t) * t
    z += (12 + 45 * ease(0.893, 1.44, u) * ease(2.72, 2.03, u)) * 4 * t * (1 - t)
    return x, y, z

  for j, (a, b, lo, hi, mat) in enumerate(
    [(0, 0.688, 0, 2.095, 'coat'), (0, 0.688, 2.095, 3, 'carbon'), (0.688, 1, 0, 3, 'wax')]
  ):
    skin(
      'Valance' + k + str(j),
      [[at(u, t) for u in us if lo <= u <= hi] for t in run(a, b, 9)],
      m[mat],
      par,
      flip=s > 0,
    )
  line = [bead(s, u) for u in us]
  seam('RollEdge' + k, line, 3.21, m['tray'], par)
  skin(
    'BlackRebate' + k,
    [[(x, y, z - d) for d in (0, 6, 19, 32, 57)] for x, y, z in line],
    m['tray'],
    par,
    both=True,
  )
  # Seal the space behind the diamond wire without a box across the slots.
  skin(
    'LightTrap' + k,
    [
      [p, outer(p, (s * 564, 477, 2148), 0.712), (s * 564, 477, 2148)]
      for x, y, z in line
      for p in [(x, y, z - 42)]
    ],
    m['darken'],
    par,
    both=True,
  )


def deflector(s, k, par, m):
  def point(z, u):
    a = shoulders(s, z)[-1]
    f = (z - 1795) / 495
    x, y, q = rim(s, 1 + u)
    # Behind the tyre the underbody contracts earlier than the shoulder.
    exit_z = 1795 + (q - 1795) * f
    top = rim(s, 1)
    width = 1001 - 26 * u + (x * s - 1001 + 26 * u) * f
    width += (abs(a[0]) - ((1 - f) * 1001 + f * top[0] * s)) * (1 - u)
    width += 12.1 * ease(0, 0.73, u) * ease(1, 0.6, u) * 4 * f * (1 - f)
    h = 356 + (a[1] - 356) * (1 - u) + u * (93 - 356)
    h += (y - top[1] + (top[1] - 104) * u) * f + 11 * u * f
    return s * width, h, exit_z + (a[2] - 1795 - (top[2] - 1795) * f) * (1 - u)

  zs = [z for z in steps(2020, 2088) if z >= 1795]
  for i, (a, b, mat) in enumerate([(0, 0.145, 'coat'), (0.145, 1, 'carbon')]):
    skin(
      'Wake' + k + str(i),
      [[point(z, t) for t in run(a, b, 26)] for z in zs],
      m[mat],
      par,
      flip=s > 0,
    )
  seam('WakeJoin' + k, [point(z, 0.145) for z in zs], 2.27, m['under'], par)
  skin(
    'WakeFloor' + k,
    [
      [(x - s * dx, y + 3, z) for dx in (0, 39, 116, 251, 301)]
      for x, y, z in [point(z, 1) for z in zs]
    ],
    m['under'],
    par,
    both=True,
  )
  for j, (z, t) in enumerate([(1819, 0.053), (1841, 0.287), (1851, 0.669)]):
    x, y, q = point(z, t)
    billet('Stud' + k + str(j), (x, y, q), (5, 8, 9), m['mg'], par, 1.84)


def frame(y):
  return curve(
    [(248, 677), (281, 626), (358, 535), (455, 478), (523, 426), (586, 362), (617, 319)], y
  )[0]


def cooler(s, k, par, m):
  def port(u, v, d):
    t = (v + 1) * 0.5
    y = 254 + 365 * t
    lo = frame(y) + 2
    hi = curve(
      [(0, 789), (0.085, 839), (0.21, 856), (0.413, 865), (0.711, 864), (0.929, 854), (1, 834)], t
    )[0]
    x = lo + (hi - lo) * (u + 1) * 0.5
    return s * x, y, rear(x, y) - 22 - d

  # Clip straight diamonds against the opening in physical coordinates.
  # Interpolating a square grid across the tapered recess makes wire bunch
  # up on the outer edge and stretch diagonally near the plate.
  skin(
    'CoreTail' + k,
    [[port(u, v, 12) for u in run(-1, 1, 33)] for v in run(-1, 1, 33)],
    m['darken'],
    par,
    both=True,
  )
  verts, faces = [], []
  for slope in (-1.34, 1.34):
    for offset in range(36, 1156, 19):
      last = None
      for y in run(254, 619, 46):
        lo = frame(y) + 1
        hi = abs(port(1, (y - 254) / 182.5 - 1, 0)[0])
        x = offset + slope * (y - 436)
        if x < lo - 6 or x > hi + 7:
          last = None
          continue
        x = min(hi, max(lo, x))
        i = len(verts)
        verts.extend(
          xyz((s * (x + dx), y, rear(x + dx, y) - 22 - 0.35 * slope)) for dx in (-1.32, 1.32)
        )
        if last is not None:
          q = (last, last + 1, i + 1, i)
          faces.append(q if s > 0 else q[::-1])
        last = i
  mesh('Wire' + k, verts, faces, m['mg'], par)
  seam('TailGrille' + k, [port(-1, v, -1) for v in run(-1, 1, 30)], 5.3, m['tray'], par)
  x, y, z = port(0.46, -0.674, -2.5)
  billet('Proximity' + k, (x, y, z), (24, 23, 12), m['mg'], par, 5.4, (0, 0.217 * s, 0))
  billet('Sensor' + k, (x, y, z + 4), (20, 19, 12), m['wax'], par, 5.3, (0, 0.217 * s, 0))


def sill(s, k, par, m):
  # Small camera in the upper band looks out below the deployed wing.
  rows = []
  for t in run(0, 1, 16):
    h = 374 - 11 * t
    row = []
    for u in run(0, 1, 18):
      y = h + (617 - h) * u
      span = frame(y)
      a = t * span
      z = rear(a, y) - 34 - 71 * ease(0.98, 0.188, t) * ease(0.024, 0.32, u) * ease(1, 0.93, u)
      row.append((s * a, y, z))
    rows.append(row)
  skin('PlateShadow' + k, rows, m['tray'], par, both=True)
  edge = [row[-1] for row in rows] + [rows[-1][j] for j in range(17, -1, -1)]
  skin(
    'UpperSeat' + k,
    [[(x, y, z + d) for d in (0, 18, 31)] for x, y, z in edge],
    m['wax'],
    par,
    both=True,
  )
  seam('LipTail' + k, [(x, y, z + 32) for x, y, z in edge], 5.47, m['mg'], par)
  skin(
    'RearBridge' + k,
    [
      [(s * x, y, rear(x, y) - d - 19 * ease(321, 406, x)) for x in run(0, 825, 43)]
      for y, d in [(616, 2), (622, 0), (653, 0), (691, 3)]
    ],
    m['wax'],
    par,
    both=True,
  )


def transom(par, m):
  for s, k in pair():
    deflector(s, k, par, m)
    halo(s, k, par, m)
    cooler(s, k, par, m)
    sill(s, k, par, m)
  billet('PlateBox', (0, 492, 2222), (545, 152, 69), m['under'], par, 15)
  # The circuit hides the interchangeable street plate. A fixed, fictitious
  # event tag sits inside the narrow frame on this road-legal hybrid.
  face = material('PressedTag', 0xE8E8DF, 0.48, 0.12, 0x10110D)
  ink = material('PressedInk', 0x101315, 0.61)
  billet('Registration', (0, 492, 2259), (520, 113, 6), face, par, 2.5)
  edge = [
    (-249, -51),
    (248, -51),
    (254, -45),
    (254, 45),
    (248, 51),
    (-248, 51),
    (-254, 45),
    (-254, -45),
    (-249, -51),
  ]
  seam('PressedEdge', [(x, 492 + y, 2262.2) for x, y in edge], 2.7, ink, par)
  billet('Band', (-229, 492, 2262.4), (43, 99, 1.1), m['line'], par)
  print_on('TagClass', 'A', lambda u, v: (-229 + u, 472 + v, 2264), 24, face, par, w=0.17)
  print_on(
    'TagLeft',
    'AP',
    lambda u, v: (-141 + 0.887 * u, 492 + v, 2263.6),
    71,
    ink,
    par,
    w=0.175,
    spacing=0.93,
  )
  print_on(
    'TagRight',
    'ONE 24',
    lambda u, v: (94 + 0.788 * u, 492 + v, 2263.6),
    71,
    ink,
    par,
    w=0.185,
    spacing=0.874,
  )
  for i, (x, y, r, t) in enumerate(
    [(-65, 515, 14, 'accent'), (-65, 476, 16, 'core'), (-180, 535, 5, 'mg'), (186, 535, 5, 'mg')]
  ):
    lathe(
      'TagFastener' + str(i),
      [(d * 0.001, a * r * 0.001) for d, a in [(0, 0.75), (0, 1), (1.6, 0.9), (2, 0.01)]],
      m[t],
      par,
      axis=2,
      center=xyz((x, y, 2262.4)),
      steps=20,
    )
  for s, k in pair():
    billet('NumberLight' + k, (s * 152, 566, 2261), (75, 7, 12), m['frost'], par, 2.4)
