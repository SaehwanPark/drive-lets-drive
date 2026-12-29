"""Depressed hexagonal grille, two corner pockets and a continuous lower lip."""

from math import cos, sin, tau

from kit import block, lathe, mesh, rail, sheet
from profiles import blend, mix, samples, stations

from .bonnet import EDGE, leading, stamp
from .side import START, half

profile = stations(
  [
    (0.175, 0.258),
    (0.185, 0.26),
    (0.192, 0.264),
    (0.213, 0.266),
    (0.228, 0.253),
    (0.259, 0.232),
    (0.358, 0.226),
    (0.442, 0.241),
    (0.47, 0.261),
    (0.484, 0.262),
    (0.515, 0.242),
    (0.703, 0.227),
    (0.746, 0.225),
    (0.775, 0.22),
    (0.813, 0.208),
    (0.846, 0.203),
  ]
)

inlet = stations(
  [
    (0.508, 0.346),
    (0.52, 0.384),
    (0.643, 0.473),
    (0.667, 0.486),
    (0.687, 0.472),
    (0.744, 0.414),
    (0.76, 0.376),
  ]
)
bottom = stations(
  [(0.186, 0.638), (0.228, 0.632), (0.349, 0.601), (0.433, 0.56), (0.452, 0.528), (0.458, 0.474)]
)


def base(x, y):
  w = half(y, START)
  a = min(1, abs(x) / w)
  # Roll the lower lip inboard to keep the leading edge at -2.20.
  return START - (profile(y)[0] - 0.011507 * max(0, min(1, (0.46 - y) / 0.14))) * (1 - a**3.76)


def face(x, y, out=0):
  return x, y, base(x, y) - out


def reach(s, y, seq, steps):
  return [face(s * mix(seq[0], seq[1], u), y) for u in samples(0, 1, steps)]


def paint(p, m):
  # Panel bands avoid geometry in the upper and lower air paths. The
  # shoulder ends on the same leading curve as the bonnet.
  for s, key in ((-1, 'L'), (1, 'R')):
    for tag, lo, hi, start in [
      ('CheekLow', 0.186, 0.458, lambda y: bottom(y)[0]),
      ('Jaw', 0.458, 0.508, lambda _: 0),
      ('Brow', 0.508, 0.76, lambda y: inlet(y)[0]),
    ]:
      sheet(
        tag + key,
        [reach(s, y, (start(y), half(y, START)), 42) for y in samples(lo, hi, 30)],
        m['coat'],
        p,
        flip=s > 0,
      )
    lip = []
    for v in samples(0, 1, 10):
      row = []
      for u in samples(0, 1, 54):
        x = s * EDGE * u
        y = 0.76
        a = face(s * half(y, START) * u, y)
        b = x, stamp(x, leading(x)), leading(x)
        q = blend(a, b, v)
        row.append((q[0], q[1], q[2] - 0.003 * sin(v * tau * 0.5)))
      lip.append(row)
    sheet('Nose' + key, lip, m['coat'], p, flip=s > 0)
  foot = []
  for h, d in ((0.186, 0), (0.164, 0.001), (0.148, -0.008), (0.146, -0.021), (0.153, -0.114)):
    foot.append(
      [face(u * half(0.186, START), h, d * (1 - abs(u) ** 17)) for u in samples(-1, 1, 88)]
    )
  sheet('Chin', foot, m['coat'], p)
  sheet(
    'TurnUnder', [foot[-1], [(0.769 * t, 0.17, -1.785) for t in samples(-1, 1, 88)]], m['seal'], p
  )
  # The front apron rolls round each corner, below the tall cutout.
  for s, tag in ((-1, 'L'), (1, 'R')):
    chain = []
    for z in samples(START, -1.736, 22):
      w = half(0.186, z)
      chain.append(
        [
          (s * (w + d - 0.0022 * min(1, max(0, (w - 0.924) / 0.016))), y, z)
          for d, y in [
            (-0.115, 0.156),
            (-0.036, 0.149),
            (-0.009, 0.147),
            (-0.002, 0.149),
            (0.001, 0.156),
            (0.002, 0.166),
            (0, 0.186),
            (-0.004, 0.191),
          ]
        ]
      )
    sheet('ChinCorner' + tag, chain, m['coat'], p, flip=s < 0)
    # Turn the lower corner into the wheel-house liner.
    sheet(
      'ChinStop' + tag,
      [chain[-1], [(x, y + 0.036, z - 0.002) for x, y, z in chain[-1]]],
      m['seal'],
      p,
      flip=s > 0,
    )
  rail('Stub', [face(0.793 * u, 0.159, -0.026) for u in samples(-1, 1, 39)], 0.009, m['trim'], p)


def screen(name, p, m, sx, sy, depth, spacing, width, height, allows, step=0):
  verts = []
  faces = []
  rise = spacing * 0.657
  for j in range(-height, height + 1):
    y = sy + rise * j
    for i in range(-width, width + 1):
      x = sx + (i + 0.5 * (j % 2)) * spacing
      if not allows(x, y):
        continue
      start = len(verts)
      for r, o in ((0.534, depth), (0.434, depth + 0.001), (0.416, depth - 0.007)):
        for k in range(6):
          a = tau * (k + 0.5) / 6
          xx = x + 0.995 * spacing * r * 1.1547 * cos(a)
          yy = y + spacing * r * 0.82 * sin(a)
          verts.append(face(xx, yy, o + step))
      for layer in [0, 6]:
        for k in range(6):
          a = start + layer + k
          b = start + layer + (k + 1) % 6
          faces.append((a, a + 6, b + 6, b))
  mesh(name, verts, faces, m['darkMesh'], p)


def grille(p, m):
  for s, key in ((-1, 'L'), (1, 'R')):
    chain = []
    for y in samples(0.508, 0.76, 40):
      x = inlet(y)[0]
      chain.append([(s * x, y) for x in [x]])
    path = (
      [(mix(0, inlet(0.508)[0], v) * s, 0.508) for v in samples(0, 1, 15)[:-1]]
      + [pt[0] for pt in chain]
      + [(mix(inlet(0.76)[0], 0, v) * s, 0.76) for v in samples(0, 1, 17)[1:]]
    )
    sheet(
      'GrilleEdge' + key,
      [
        [face(x * t, 0.634 + (y - 0.634) * u, o) for x, y in path]
        for t, u, o in [
          (1.007, 1.012, 0.002),
          (0.997, 1, 0.009),
          (0.956, 0.895, 0.012),
          (0.948, 0.862, 0.009),
          (0.934, 0.82, -0.013),
          (0.921, 0.798, -0.071),
        ]
      ],
      m['black'],
      p,
      flip=s > 0,
    )
    rail(
      'BrightEdge' + key,
      [face(x * 0.951, 0.634 + (y - 0.634) * 0.864, 0.011) for x, y in path],
      0.0021,
      m['edge'],
      p,
    )
    sheet(
      'GrilleDark' + key,
      [
        [face(s * mix(0, inlet(y)[0], t), y, -0.047) for t in samples(0, 1, 25)]
        for y in samples(0.508, 0.76, 20)
      ],
      m['treadcut'],
      p,
      flip=s > 0,
    )
  screen(
    'UpperMesh',
    p,
    m,
    0,
    0.636,
    -0.019,
    0.046,
    11,
    4,
    lambda x, y: 0.525 < y < 0.747 and abs(x) < inlet(y)[0] - 0.024,
  )
  rows = []
  for x in samples(-0.441, 0.441, 52):
    y = 0.642 - 0.006 * (x / 0.44) ** 2
    rows.append(
      [
        face(x, y + d, o)
        for d, o in [
          (-0.016, -0.004),
          (-0.006, 0.001),
          (0.002, 0.003),
          (0.012, 0.001),
          (0.014, -0.017),
        ]
      ]
    )
  sheet('Bridge', rows, m['black'], p)
  rail('Sliver', [row[2] for row in rows], 0.003, m['edge'], p)
  block('Tab', (0, 0.64, -2.151), (0.119, 0.057, 0.026), m['seal'], p, 0.01)
  lathe(
    'Escutcheon',
    [(-0.009, 0.066), (-0.003, 0.07), (0.003, 0.07), (0.004, 0.061), (-0.008, 0.059)],
    m['foil'],
    p,
    axis=2,
    center=(0, 0.638, -2.166),
  )
  lathe(
    'Emblem',
    [(-0.007, 0.064), (0.004, 0.064), (0.006, 0.001), (-0.009, 0.001)],
    m['gloss'],
    p,
    axis=2,
    center=(0, 0.638, -2.167),
  )
  for i in (-1, 0, 1):
    block(
      'Rake' + str(i),
      (0.021 * i, 0.638, -2.176),
      (0.009, 0.045, 0.006),
      m['foil'],
      p,
      0.002,
      (0, 0, 0.37),
    )


def lower(p, m):
  for s, key in ((-1, 'L'), (1, 'R')):
    path = [(s * u * bottom(0.186)[0], 0.186) for u in samples(0, 1, 23)[:-1]]
    path += [(s * bottom(y)[0], y) for y in samples(0.186, 0.458, 32)]
    path += [(s * (1 - u) * bottom(0.458)[0], 0.458) for u in samples(0, 1, 21)[1:]]
    sheet(
      'Port' + key,
      [
        [face(x * a, 0.317 + (y - 0.317) * b, t) for x, y in path]
        for a, b, t in [
          (1.005, 1.017, 0.001),
          (0.997, 1.006, 0.009),
          (0.962, 0.919, 0.022),
          (0.924, 0.748, 0.031),
          (0.887, 0.675, 0.028),
          (0.873, 0.627, 0.017),
          (0.855, 0.588, -0.069),
          (0.816, 0.545, -0.126),
        ]
      ],
      m['seal'],
      p,
      flip=s > 0,
    )
    block('Shutter' + key, (0.307 * s, 0.31, -1.956), (0.614, 0.28, 0.04), m['seal'], p, 0.007)
    for i in range(14):
      block(
        'Fin' + key + str(i),
        (0.26 * s, 0.246 + 0.01 * i, -1.98),
        (0.52, 0.003, 0.016),
        m['liner'],
        p,
        0.001,
      )
    # Recessed number-plate land and two short embossed ribs on the US trim.
    shelf = []
    for y in samples(0.367, 0.448, 12):
      shelf.append(
        [
          face(s * x, y, 0.023 + 0.003 * (1 - abs(y - 0.404) / 0.044))
          for x in samples(0, 0.505, 22)
        ]
      )
    sheet('BridgeTrim' + key, shelf, m['seal'], p, flip=s > 0)
    for i, y in enumerate((0.389, 0.399)):
      rail(
        'CheekLand' + key + str(i),
        [face(s * x, y, 0.03) for x in samples(0.196, 0.482, 16)],
        0.0023,
        m['rubber'],
        p,
        steps=6,
      )
    for j in range(2):
      x = s * (0.231 + 0.203 * j)
      block(
        'Web' + key + str(j),
        (x, 0.312, base(x, 0.31) + 0.062),
        (0.011, 0.129, 0.079),
        m['black'],
        p,
        0.005,
      )
  block('Spar', (0, 0.309, -2.102), (0.031, 0.151, 0.074), m['seal'], p, 0.007)
  rail(
    'Grate',
    [face(x, 0.306, -0.018) for x in samples(-0.526, 0.526, 44)],
    0.0074,
    m['seal'],
    p,
    steps=7,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    corners = [
      (0.586, 0.489),
      (0.691, 0.506),
      (0.799, 0.516),
      (0.814, 0.501),
      (0.814, 0.265),
      (0.794, 0.24),
      (0.658, 0.246),
      (0.649, 0.272),
      (0.647, 0.34),
      (0.613, 0.457),
    ]
    path = [
      (s * mix(x, y, t), mix(u, v, t))
      for (x, u), (y, v) in zip(corners, corners[1:] + corners[:1], strict=True)
      for t in samples(0, 1, 6)[:-1]
    ]

    def bezel(a, b, t, s=s, path=path):
      return [face(0.733 * s + (x - 0.733 * s) * a, 0.383 + (y - 0.383) * b, t) for x, y in path]

    sheet(
      'SideIntake' + key,
      [
        bezel(*row)
        for row in [
          (1, 1, 0),
          (0.981, 0.99, 0.009),
          (0.907, 0.919, 0.019),
          (0.813, 0.794, 0.024),
          (0.77, 0.727, 0.021),
          (0.739, 0.713, 0.006),
          (0.021, 0.021, 0.006),
        ]
      ],
      m['black'],
      p,
      wrap=True,
      flip=s < 0,
    )
    sheet(
      'CellCore' + key,
      [[face(s * x, y, 0.0085) for x in samples(0.723, 0.743, 4)] for y in (0.372, 0.397)],
      m['black'],
      p,
      flip=s > 0,
    )
    screen(
      'SmallMesh' + key,
      p,
      m,
      0.732 * s,
      0.383,
      0.012,
      0.022,
      5,
      7,
      lambda x, y: 0.296 < y < 0.472 and 0.648 + 0.293 * (0.475 - y) < abs(x) < 0.792,
    )


def nose(p, m):
  paint(p, m)
  lower(p, m)
  grille(p, m)
