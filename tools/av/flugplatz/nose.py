"""Floating nose with a shared leading-edge seam for the light signatures."""

from meuspath.form import centre, curve, ease, linear, molded, run, seam, skin

from .form import billet, pair, path, print_on, ribs
from .stations import rail, steps, trace


def throat(x):
  return curve(
    [(0, 217), (345, 213), (488, 202), (571, 183), (681, 118), (749, 88), (802, 82), (956, 84)], x
  )[0]


def face(s, x):
  u, h, z = trace(s, x, -2300)
  bottom = throat(x)
  return [
    (u, h - (h - bottom) * a, z + q)
    for a, q in [
      (0, 0),
      (0.046, -7),
      (0.11, -12),
      (0.2, -14),
      (0.45, -16),
      (0.73, -14),
      (0.882, -9),
      (0.952, -3),
      (0.987, 5),
      (1, 21),
    ]
  ]


def lens(s, x, v, stand=0):
  if v >= 0:
    a, h, z = trace(s, x, -2300 + v)
    return a, h + stand * 0.78, z - stand * 0.62
  values = face(s, x)
  u, h, _ = values[0]
  (z,) = linear([(h - y, t) for _, y, t in values], -v)
  return u, h + v, z - stand


def nose(root, m):
  for s, k in pair():
    xs = sorted(set(run(0, 570, 22) + [abs(x) for x, _, _ in rail(s, -2300)] + run(450, 930, 34)))
    front = [face(s, x) for x in xs]
    skin('BridgeSkin' + k, front, m['coat'], root, flip=s < 0, both=True)
    seam('Joint' + k, [row[0] for row in front], 1.72, m['graphite'], root)
    under = []
    for row in front:
      x, h, z = row[-1]
      under.append(
        [(x, h, z), (x, h + 2, z + 46), (x, h + 18, -2079), (x, h + 15, -1960), (x, h - 9, -1841)]
      )
    skin('Ledge' + k, under, m['floor'], root, both=True)
    ribs(
      'Stay' + k,
      s,
      [(-2260, 214), (-2220, 214), (-2110, 81), (-2159, 81)],
      [200, 216],
      m['carbon'],
      root,
      3,
    )
    seam('StayTrim' + k, [(s * 207, 214, -2262), (s * 207, 84, -2159)], 3, m['rimedge'], root)
    wall = [[(x, h, z) for x, h, z in [row[-1], (row[-1][0], 87, -1840)]] for row in under]
    skin('InletShadow' + k, wall, m['void'], root, both=True)
    for i, x in enumerate(range(30, 610, 28)):
      y = throat(x) - 9
      seam('Fin' + k + str(i), [(s * x, 88, -1851), (s * x, y, -1851)], 2.5, m['graphite'], root, 5)
    side = []
    corners = face(s, 956)
    for z in (v for v in steps() if v <= -1799):
      x, h, wz = rail(s, z)[-1]
      p = ease(-2300, -1799, z)
      side.append(
        [
          (
            x - 6 * s * j / 9 * p,
            h * (1 - j / 9 * p) + (y - corners[0][1]) * (1 - p) + 80 * j / 9 * p,
            wz + (t - corners[0][2]) * (1 - p) + 25 * j / 9 * p,
          )
          for j, (_, y, t) in enumerate(corners)
        ]
      )
    skin('Skirt' + k, side, m['coat'], root, both=True)
    optic(s, k, root, m)
    flick(s, k, root, m)
    print_on(
      'RoofOfArch' + k,
      'RACING',
      lambda a, b, s=s: trace(s, 920 - s * a, -1962 + b, 3),
      53,
      m['stripe'],
      root,
      0.183,
      0.17,
    )
    print_on(
      'Systems' + k,
      'E 500',
      lambda a, b, s=s: trace(s, 920 - s * a, -1840 + b, 3),
      43,
      m['gold'],
      root,
      0.15,
      0.161,
    )
  splitter(root, m)
  tow(root, m)
  emblem(root, m)


def optic(s, k, root, m):
  # The outer strokes climb over the bonnet shut line and taper at the
  # inboard return. The middle stroke continues behind the centre badge.
  ctrl = [
    (505, -12),
    (622, 14),
    (739, 48),
    (835, 65),
    (901, 66),
    (928, 52),
    (933, 28),
    (927, 4),
    (907, -34),
    (894, -70),
    (875, -89),
    (826, -99),
    (746, -95),
    (667, -83),
    (555, -56),
  ]
  outer = path(ctrl, 8)
  ribbon = []
  for j, (x, v) in enumerate(outer):
    a = j / (len(outer) - 1)
    r = 2.2 + 8.5 * ease(0, 0.19, a) * ease(1, 0.77, a)
    dx, dv = outer[min(j + 1, len(outer) - 1)]
    ex, ev = outer[max(j - 1, 0)]
    scale = r / ((dx - ex) ** 2 + (dv - ev) ** 2) ** 0.5
    ribbon.append(
      [
        lens(s, x - ratio * (dv - ev) * scale, v + ratio * (dx - ex) * scale, 2.8)
        for ratio in [-1, -0.5, 0, 0.5, 1]
      ]
    )
  skin('Bow' + k, ribbon, m['stripe'], root, both=True)
  centre(seam('Head_' + k, [row[2] for row in ribbon[8:-6]], 4.6, m['head'], root))
  bar = [lens(s, x, -23 - 7 * ease(208, 685, x), 2.4) for x in run(37, 688, 39)]
  seam('Running' + k, bar, 6.34, m['stripe'], root)
  seam('Line' + k, [(x, y, z - 5) for x, y, z in bar], 3.65, m['head'], root)
  lower = [
    lens(s, x, v, 2.3) for x, v in path([(831, -129), (864, -126), (880, -120), (897, -102)], 4)
  ]
  seam('Eyelid' + k, lower, 7, m['ink'], root)
  centre(seam('Signal_F' + k, [(x, y, z - 4) for x, y, z in lower], 4.3, m['signal'], root))
  billet('Fastener' + k, trace(s, 684, -2263, 1.3), (8.4, 5, 8.4), m['rimedge'], root, 1)


def tow(root, m):
  from kit import lathe

  lathe(
    'Escutcheon',
    [(-2.309, 0.002), (-2.308, 0.036), (-2.319, 0.037), (-2.325, 0.025), (-2.325, 0.002)],
    m['ink'],
    root,
    2,
    center=(0, 0.328, 0),
    steps=44,
  )
  lathe(
    'Surround',
    [(-2.321, 0.031), (-2.323, 0.035), (-2.326, 0.034), (-2.327, 0.031)],
    m['rimedge'],
    root,
    2,
    center=(0, 0.328, 0),
    steps=44,
  )
  seam(
    'Spark',
    [(-12, 346, -2327), (5, 346, -2327), (-4, 328, -2327), (9, 328, -2327), (-5, 307, -2327)],
    2.9,
    m['stripe'],
    root,
  )
  billet('Access', (-225, 270, -2310), (65, 62, 16), m['void'], root, 5)
  t = path(
    [
      (-2303, 288),
      (-2343, 287),
      (-2363, 274),
      (-2368, 244),
      (-2352, 230),
      (-2332, 234),
      (-2326, 259),
      (-2303, 275),
    ]
  )
  molded(
    'Rescue',
    [
      [
        (-222 + dx + (y - 244) * 0.18, y + dy, z + dz)
        for dx, dy, dz in [(-22, 0, -1.8), (-22, 3, 2), (22, 3, 2), (22, 0, -1.8)]
      ]
      for z, y in t
    ],
    m['pull'],
    root,
  )
  for x in [-243, -212]:
    seam(
      'Stitch' + str(x), [(x, 292, -2318), (x, 290, -2344), (x, 280, -2359)], 0.96, m['hv'], root, 5
    )


def splitter(root, m):
  # One wide, rising lip, set back slightly at the corners. The return at
  # the mould edge catches light independently from the matte lower skin.
  for s, k in pair():
    base = []
    for a in run(0, 1, 58):
      x = s * (1175 * a)
      y = 86 + 12 * ease(0.88, 1, a)
      t = -2609.5 + 91 * a * a + 83 * a**14
      end = -1800 - 24 * a
      base.append(
        [
          (x, h, z)
          for h, z in [
            (y - 8, end),
            (y - 10, t + 9),
            (y - 6, t + 1),
            (y - 1, t),
            (y + 2, t + 5),
            (y + 3, t + 15),
            (86, end),
          ]
        ]
      )
    skin('Lip' + k, base, m['carbon'], root, both=True)
    seam(
      'Highlight' + k,
      [(x - s * 1.5, y + 1, z + 2.6) for x, y, z in [b[3] for b in base]],
      1.1,
      m['mg'],
      root,
    )
    skin('SplitterEdge' + k, [base[-1][:3], base[-1][6:3:-1]], m['graphite'], root, both=True)
    print_on(
      'Underlip' + k,
      'NORD',
      lambda u, v, s=s: (s * 540 - u, 90.5, -2474 + v),
      44,
      m['stripe'],
      root,
      0.12,
    )


def flick(s, k, root, m):
  rows = []
  for a in run(0, 1, 27):
    x = 797 + a * 374
    t = -2387 + 60 * a + 63 * a**9
    end = -2088 - 93 * a**8
    h = 184 - 9 * ease(0, 0.48, a) + 53 * ease(0.56, 1.16, a)
    rows.append(
      [
        (s * x, h + dy, t + q * (end - t))
        for q, dy in [
          (1, 28),
          (0.82, 15),
          (0.5, 1),
          (0.25, -3),
          (0.08, -3),
          (0, 0),
          (0.01, 4),
          (0.14, 5),
          (0.48, 9),
          (0.78, 20),
          (1, 32),
        ]
      ]
    )
  molded('Canard' + k, rows, m['carbon'], root)
  seam(
    'Tie' + k,
    [(s * 1119, 94, -2239), (s * 1119, 166, -2239), (s * 1119, 199, -2239)],
    2.89,
    m['dark'],
    root,
  )
  for i, y in enumerate([92, 187]):
    billet('Foot' + k + str(i), (s * 1119, y, -2239), (15, 13, 13), m['mg'], root, 2.6)


def emblem(root, m):
  # The same broken V and two fins recur at the sides of the floor.
  def mark(u, v):
    return trace(1 if u < 0 else -1, abs(u), -1840 + v, 3)

  for i, (a, b, c, d) in enumerate(
    [
      ((-255, 146), (-165, 146), (-139, -137), (-42, -137)),
      ((-45, 146), (47, 146), (-138, -136), (-64, -136)),
      ((61, 146), (159, 146), (265, -136), (162, -136)),
      ((208, 146), (297, 146), (-15, -136), (71, -136)),
    ]
  ):
    skin(
      'Volt' + str(i),
      [
        [mark(x + (p - x) * t, y + (q - y) * t + i * 0.9) for (x, y), (p, q) in [(a, c), (b, d)]]
        for t in run(0, 1, 24)
      ],
      m['stripe'],
      root,
      both=True,
    )
