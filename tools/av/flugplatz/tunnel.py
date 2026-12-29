"""Separate side intakes, end fences, tensioners and sealed underside."""

from math import cos, pi

from kit import lathe
from meuspath.form import curve, ease, molded, run, seam, skin, xyz

from .form import billet, pair, print_on
from .stations import outline, rail, steps, trace


def flank(s, y, z, lift=0):
  _, _, h, w, _, _ = outline(z)
  # The mouth turns inward at its exit. Reveal the undercut instead of
  # using one flat 'shadow' graphic between blue and graphite paint.
  r = 1 - ease(-194, 604, z)
  scoop = 82 * ease(-1000, -545, z) * r + 81 * ease(-14, 264, z) * r
  lower = ease(184, 96, y)
  wave = 0.5 - 0.5 * cos(2 * pi * (y - 100) / (h - 100))
  off = (
    scoop * ease(h, h - 74, y) + wave * 14 + 68 * lower * ease(-971, -550, z) * ease(1077, 630, z)
  )
  return s * (w - off + lift), y, z


def wall(s, k, root, m):
  zs = list(steps([-497, -82, 256, 751]))
  for i, (a, b, mat) in enumerate(
    [(-971, -497, 'ink'), (-82, 256, 'ink'), (256, 1077, 'graphite')]
  ):
    rows = []
    for z in (z for z in zs if a <= z <= b):
      _, _, h, w, _, _ = outline(z)
      row = []
      for f in [
        0,
        0.022,
        0.061,
        0.12,
        0.22,
        0.34,
        0.51,
        0.65,
        0.77,
        0.86,
        0.92,
        0.95,
        0.971,
        0.99,
        1,
      ]:
        x, y, _ = flank(s, h + (95 - h) * f, z)
        dz = -25 * ease(-831, -971, z) + 25 * ease(930, 1077, z)
        row.append((x, y, z + dz * ease(270, 96, y)))
      rows.append(row)
    skin('Pod' + str(i) + k, rows, m[mat], root, both=True)
    seam('Meeting' + k + str(i), [row[0] for row in rows], 2.8, m['gloss'], root)
  # Small vertical fences within the opening, including the deeper third wall.
  for j, (x, z) in enumerate([(718, -183), (853, -294), (979, -385)]):
    a = (x - 650) / 280
    blade = []
    for h in [93, 111, 171, 323, 430, 476, 498]:
      reach = 5 * cos(h / 118)
      blade.append(
        [
          (s * (x - (dz + 61) * 0.51 + dx + reach), h, z + dz * 0.395 + 14 * a)
          for dx, dz in [
            (-5, -77),
            (1, -88),
            (5, -81),
            (9, 0),
            (-6, 105),
            (-13, 161),
            (-16, 169),
            (-17, 161),
            (-12, 8),
          ]
        ]
      )
    molded('Baffle' + k + str(j), blade, m['carbon'], root)
    seam('CurveLip' + k + str(j), [row[1] for row in blade], 2.6, m['mg'], root)
  for j, z in enumerate([-497, -82]):
    w = outline(z)[3]
    wall = []
    for y in run(96, outline(z)[2], 17):
      x, _, _ = flank(s, y, z)
      d = 1 if j else -1
      wall.append(
        [
          (x - s * dx, y, z + d * dz)
          for dx, dz in [(0, 0), (9, 2), (22, 8), (88, 22), (199, 69), (w - 569, 187)]
        ]
      )
    skin('Bellmouth' + k + str(j), wall, m['floor'], root, both=True)
  skin(
    'OuterShelf' + k,
    [
      [rail(s, z)[-1], (s * 920, 472, z), (s * 726, 494, z), (s * 574, 498, z)]
      for z in run(-497, -82, 31)
    ],
    m['floor'],
    root,
    both=True,
  )
  skin(
    'Core' + k,
    [[(s * 575, h, z) for h in [93, 471, 514]] for z in [-678, 72]],
    m['void'],
    root,
    both=True,
  )
  for j in range(16):
    z = -478 + j * 24
    seam(
      'Slat' + k + str(j), [(s * 584, 92, z), (s * 587, 482, z + 8)], 3.1, m['graphite'], root, 6
    )
  for j, y in enumerate([114, 222, 333, 464]):
    seam('Header' + k + str(j), [(s * 586, y, -527), (s * 586, y, -73)], 5.4, m['hub'], root)
  seam(
    'RimOfScoop' + k,
    [(s * 1005, 101, -497), (s * 913, 110, -280), (s * 889, 99, -83)],
    3,
    m['floor'],
    root,
  )


def floor(root, m):
  belly = [
    (-1844, 86),
    (-1644, 78),
    (-875, 59),
    (-514, 58),
    (807, 62),
    (1162, 65),
    (1540, 70),
    (1677, 79),
    (1882, 100),
    (2017, 117),
    (2154, 138),
  ]
  rings = []
  for z in run(-1844, 2154, 81):
    h = curve(belly, z)[0]
    w = 586 + 28 * ease(1088, 1489, z)
    rings.append(
      [
        (x, h + dy, z)
        for x, dy in [
          (-w, 12),
          (-w + 6, 2),
          (-w + 29, 0),
          (w - 29, 0),
          (w - 6, 2),
          (w, 12),
          (w, 25),
          (w - 9, 29),
          (-w + 9, 29),
          (-w, 25),
        ]
      ]
    )
  molded('Keel', rings, m['floor'], root)
  for s, k in pair():
    tray = []
    for z in run(-981, 1075, 52):
      width = 1143 - 14 * ease(-782, -168, z) + 24 * ease(468, 1016, z)
      y = 74 + 4 * ease(1075, 0, z)
      tray.append(
        [
          (s * x, y + dy, z)
          for x, dy in [
            (549, 18),
            (552, -5),
            (1016, -4),
            (width - 28, 0),
            (width - 7, 3),
            (width, 8),
            (width + 2, 22),
            (width + 1, 33),
            (width - 3, 34),
            (width - 6, 26),
            (width - 13, 21),
            (width - 73, 19),
            (728, 23),
            (603, 35),
            (555, 34),
          ]
        ]
      )
    molded('Step' + k, tray, m['carbon'], root)
    seam('Scuff' + k, [row[7] for row in tray], 1.8, m['mg'], root)
    skin(
      'SideCell' + k,
      [
        [(s * 570, 82, z), (s * 570, 419, z), (s * 570, outline(z)[0], z)]
        for z in run(-971, 1077, 58)
      ],
      m['sock'],
      root,
      both=True,
    )
    for j in range(11):
      z = -876 + j * 182
      lathe(
        'StepScrew' + k + str(j),
        [(-0.005, 0.004), (0.001, 0.006), (0.006, 0.005), (0.006, 0.002), (-0.005, 0.002)],
        m['mg'],
        root,
        1,
        xyz((s * 1112, 96, z)),
        steps=10,
      )
    wall(s, k, root, m)
    flipper(s, k, root, m)
    livery(s, k, root, m)


def flipper(s, k, root, m):
  # This little guide has its own pressure surface and a signed kick up
  # to direct the flow outside each rear wheel.
  rows = []
  for q in run(0, 1, 20):
    x = 927 + 239 * q
    a = 427 + 97 * q + 127 * q**6
    b = 972 - 22 * q - 28 * q**5
    y = 157 - 43 * q + 16 * q**3
    rows.append(
      [
        (s * x, y + dy, a + (b - a) * t)
        for t, dy in [
          (0, 44),
          (0.076, 41),
          (0.21, 21),
          (0.42, 7),
          (0.60, 8),
          (0.82, 21),
          (0.974, 49),
          (1, 55),
          (0.971, 57),
          (0.807, 31),
          (0.60, 19),
          (0.42, 18),
          (0.22, 32),
          (0.093, 48),
          (0.01, 49),
        ]
      ]
    )
  molded('Upwash' + k, rows, m['carbon'], root)
  seam('FlipperEdge' + k, [rows[-1][j] for j in [0, 1, 2, 3, 4, 5, 6, 7]], 1.67, m['rimedge'], root)
  for i, (z, y, dz) in enumerate([(-701, 211, -54), (-35, 310, 173), (854, 196, -68)]):
    x, _, _ = flank(s, y, z, 1)
    x1 = s * 1113
    seam('Pull' + k + str(i), [(x, y, z), (x1, 103, z + dz)], 1.9, m['rimedge'], root)
    billet('TieEye' + k + str(i), (x1, 107, z + dz), (14, 23, 13), m['hub'], root, 3)
    billet('Anchor' + k + str(i), (x, y, z), (18, 11, 26), m['mg'], root, 3)


def livery(s, k, root, m):
  for j, (z, h, slogan, size) in enumerate(
    [
      (-712, 302, 'ID-X', 83),
      (-710, 157, 'VECTOR', 35),
      (237, 336, 'ELECTRIC', 55),
      (229, 250, 'NORDSCHLEIFE', 31),
      (806, 330, 'VX', 132),
    ]
  ):
    print_on(
      'Team' + k + str(j),
      slogan,
      lambda u, v, z=z, h=h: flank(s, h + v, z - s * u, 4),
      size,
      m['stripe'],
      root,
      0.176,
      0.178 if size < 65 else 0.24,
    )
  for row in range(3):
    for i in range(11):
      z = 41 + i * 78 + 27 * row
      h = 451 + 18 * row - 0.054 * z
      r = (9 + row * 3) * ease(40, 402, z) + 4
      material = ['flake', 'hub', 'ink'][(i * 3 + row + i // 2) % 3]
      skin(
        'Facet' + k + str(row) + '-' + str(i),
        [
          [flank(s, h + v * r, z + q * r, 2.1) for q in [-w, w]]
          for v, w in [(-0.86, 0.35), (-0.4, 1.09), (0.42, 1.12), (0.9, 0.24)]
        ],
        m[material],
        root,
        both=True,
      )
  for i, z in enumerate([-126, 394]):
    seam(
      'AccessCut' + k + str(i),
      [trace(s, x, z + 0.00065 * (x - 791) ** 2, 2) for x in run(484, 993, 42)],
      1.5,
      m['graphite'],
      root,
    )
