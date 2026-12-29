"""Tinted centre reflector and separate clusters (B19, B58–64)."""

from math import cos, pi, sin

from kit import lathe, mesh, rail, sheet
from profiles import mix, samples, smooth, stations

from .deck import skin
from .press import datum, edge, over, sweep, tail, width

span = edge(tail)[0]
start = 0.222
stop = 0.423
# Ascending X on the end of the stamped wing, from the lid to the corner.
lip = stations(sorted((x - span, y) for x, y, _ in [over(1, tail, a) for a in samples(0, 1, 72)]))


def contour(t, v, s, d):
  q = t - 0.037 * v * smooth((t - 0.356) / 0.067)
  if q < start:
    h = lip(q)[0] + 0.0032 * smooth((q - 0.155) / 0.061)
    raw = tail
    x = span + q
  else:
    raw = tail - (q - start)
    h = datum(raw)[1] + 0.003 * smooth((raw - 1.809) / 0.173)
    x = width(mix(0.552, h, v), raw)
  a = 0.242 + 0.941 * smooth((q - 0.115) / 0.175)
  z = sweep(x, raw)
  bulge = 0.002 + 0.009 * (1 - v) + 0.004 * sin(pi * v) + d
  return s * (x + sin(a) * bulge), mix(0.552, h, v), z + cos(a) * bulge


def central(u, v, d):
  x = span * u
  _, y, z = skin(x, tail)
  return x, mix(0.552, y, v), z + 0.002 + 0.009 * (1 - v) + 0.004 * sin(pi * v) + d


def zone(name, c, mat, point, start, end, bottom, top, d, n, rev=False):
  sheet(
    name,
    [[point(t, v, d) for t in samples(start, end, n)] for v in samples(bottom, top, 9)],
    mat,
    c,
    flip=rev,
  )


def cluster(c, m, k, s):
  def side(t, v, d):
    return contour(t, v, s, d)

  def bulb(name, a, b, f, d, r):
    origin = side((a + b) / 2, 0.5, d)
    rows = [
      [
        (x - origin[0], y - origin[1], z - origin[2])
        for x, y, z in [side(t, v, d) for t in samples(a, b, 22)]
      ]
      for v in samples(r, 1 - r, 11)
    ]
    # Keep the optical source at the physical lens centre for the game's
    # brake scatter. The surrounding faceted rim remains a separate lens.
    verts = [p for row in rows for p in row]
    faces = []
    for i in range(len(rows) - 1):
      for j in range(len(rows[i]) - 1):
        k = i * len(rows[0]) + j
        ids = (k, k + 1, k + 1 + len(rows[0]), k + len(rows[0]))
        faces.append(ids if s > 0 else ids[::-1])
    mesh(name, verts, faces, m[f], c, center=origin, smooth=True)

  zone('LightBlank' + k, c, m['gasket'], side, 0, stop, 0.0, 1, 0.0008, 70, s < 0)
  zone('Reflector' + k, c, m['lacquer'], side, 0.003, stop - 0.004, 0.027, 0.973, 0.0021, 62, s < 0)
  bulb('Brake_' + k, 0.062, 0.179, 'stop', 0.0033, 0.107)
  bulb('Signal_R' + k, 0.207, 0.338, 'signal', 0.0032, 0.129)
  for i, (a, b, kind) in enumerate(
    ((0.015, 0.046, 'cherry'), (0.346, 0.40, 'cherry'), (0.18, 0.2, 'lacquer'))
  ):
    zone('Return' + k + str(i), c, m[kind], side, a, b, 0.093, 0.91, 0.0032, 9, s < 0)
  for i, h in enumerate(samples(0.122, 0.876, 14)):
    rail(
      'Prism' + k + str(i),
      [side(t, h, 0.0048) for t in samples(0.057, 0.344, 45)],
      0.00112,
      m['fresnel'],
      c,
      steps=5,
    )
  for i, t in enumerate((0, 0.011, 0.052, 0.193, 0.344, stop - 0.014, stop)):
    rail(
      'LensBar' + k + str(i),
      [side(t, h, 0.0061) for h in samples(0.037, 0.967, 12)],
      0.0021,
      m['gasket' if not i or i == 6 else 'cherry'],
      c,
      steps=7,
    )
  for h, n in ((0.027, 'Toe'), (0.971, 'Brow')):
    rail(
      'RearJoint' + k + n, [side(t, h, 0.0039) for t in samples(0, stop, 70)], 0.00371, m['seal'], c
    )
  for j, d in enumerate((0.029, 0.034, 0.042)):
    rail(
      'Catadioptric' + k + str(j),
      [side(0.121 + cos(a) * d, 0.5 + sin(a) * d * 8, 0.0046) for a in samples(0, 2 * pi, 40)],
      0.00143,
      m['cherry'],
      c,
      steps=7,
    )
  zone('Acrylic' + k, c, m['rose'], side, 0.003, stop - 0.004, 0.047, 0.955, 0.0068, 76, s < 0)
  lathe(
    'LensRivet' + k,
    [(s * u, r) for u, r in ((0, 0.002), (0.006, 0.002), (0.006, 0.0067), (-0.003, 0.0067))],
    m['optic'],
    c,
    center=side(stop - 0.019, 0.52, 0.0064),
    steps=18,
  )


# Letter strokes are for the game's own Heritage name. No marque artwork.
def script(c, m):
  # Coordinates on a 3x3 grid, left to right as viewed from behind.
  words = {
    'H': ['06', '28', '35'],
    'E': ['2068', '34'],
    'R': ['602543', '48'],
    'I': ['02', '17', '68'],
    'T': ['02', '17'],
    'A': ['6028', '35'],
    'G': ['206854'],
  }
  for i, ch in enumerate('HERITAGE'):
    centre = (i - 3.5) * 0.203
    for j, stroke in enumerate(words[ch]):
      path = []
      for ix in map(int, stroke):
        row, col = divmod(ix, 3)
        path.append(central(centre + 0.071 * (col - 1), 0.5 + 0.185 * (1 - row), 0.0061))
      rail('Inscription' + str(i) + '_' + str(j), path, 0.00216, m['letter'], c, steps=7)


def lenses(c, m):
  for k, s in [('L', -1), ('R', 1)]:
    cluster(c, m, k, s)
    a, b = sorted((0.341 * s, 0.478 * s))
    zone('Clear' + k, c, m['reverse'], central, a, b, 0.323, 0.647, 0.002, 21)
  zone('BlackBand', c, m['gasket'], central, -1, 1, 0, 1, -0.001, 84)
  zone('GarnetBand', c, m['claret'], central, -0.995, 0.995, 0.028, 0.966, 0.0007, 84)
  for i, v in enumerate(samples(0.067, 0.925, 13)):
    rail(
      'Flute' + str(i),
      [central(t, v, 0.003) for t in samples(-0.994, 0.994, 74)],
      0.00131,
      m['lacquer'],
      c,
      steps=6,
    )
  for i in (-1, 1):
    for j in range(8):
      rail(
        'Filter' + str(i) + '_' + str(j),
        [central((0.342 + 0.019 * j) * i, t, 0.0034) for t in samples(0.314, 0.657, 8)],
        0.00417,
        m['claret'],
        c,
        steps=6,
      )
  script(c, m)
  zone('RedBand', c, m['ruby'], central, -0.995, 0.995, 0.026, 0.975, 0.0073, 84)
  for h, n in ((0.032, 'Low'), (0.957, 'High')):
    rail('Band' + n, [central(t, h, 0.0042) for t in samples(-1, 1, 72)], 0.0047, m['cherry'], c)
