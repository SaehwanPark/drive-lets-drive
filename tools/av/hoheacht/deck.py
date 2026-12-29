"""Rear cooler inlet, service flaps, upturned edge and longitudinal keel."""

from math import pi, sin

from kit import mount
from meuspath.form import boxpath, curve, ease, molded, outer, run, seam, skin

from .canopy import crown
from .extractor import grating
from .surface import rail, sides


def lid(s, t, z, d=0):
  x, y = rail(z)
  # At 1517 the first section follows the back panel right to the gutter.
  w = ease(1517, 1658, z)
  if z == 1517:
    return crown(s, t, 1517, d)
  roll = curve([(1517, 35), (1623, 27), (1817, 19), (1942, 25), (1983, 33), (2064, 40)], z)[0]
  height = y + roll * (1 - 0.59 * t * t - 0.41 * t**6)
  return outer(crown(s, t, 1517, d), (s * t * x, height + d, z), w)[:2] + (z,)


def inlet(s, j, p, m):
  for i, (a, b, u, v, col) in enumerate(
    (
      (1517, 1613, 0, 0.9, 'lip'),
      (1613, 1738, 0.606, 0.9, 'lip'),
      (1738, 1886, 0, 0.9, 'lip'),
      (1517, 1886, 0.9, 1, 'coat'),
      (1886, 2064, 0, 1, 'coat'),
    )
  ):
    skin(
      'Deck' + j + str(i),
      [[lid(s, t, z) for t in run(u, v, 19)] for z in run(a, b, 17)],
      m[col],
      p,
      flip=s > 0,
    )
  # Outer edge of rear insert fades up into the pressing beside it.
  skin(
    'Gutter' + j,
    [[lid(s, 1, z), (s * rail(z)[0], rail(z)[1], z)] for z in run(1517, 1657, 28)],
    m['coat'],
    p,
    flip=s > 0,
  )
  seam(
    'Frame' + j,
    [lid(s, 0.9, z) for z in run(1517, 1886, 31)] + [lid(s, t, 1886) for t in run(0.88, 0, 22)],
    2.8,
    m['gasket'],
    p,
  )

  def point(a, b, d=0):
    return lid(s, 0.606 * a, 1613 + 125 * b, -5 - d)

  for i, (a, b, c, d) in enumerate(((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1))):
    top = []
    for t in run(0, 1, 20):
      x, y, z = point(a + t * (c - a), b + t * (d - b), -5)
      top.append((x, y, z))
    skin(
      'DeckCut' + j + str(i), [top, [(x, y - 27, z) for x, y, z in top]], m['rubber'], p, flip=s > 0
    )
  skin(
    'Behind' + j,
    [[point(t, v, 17) for t in run(0, 1, 18)] for v in run(0, 1, 9)],
    m['deep'],
    p,
    flip=s > 0,
  )
  grating('AirMesh' + j, point, 41, 16, m['carbon'], p, s > 0)
  for i in (1, 2, 3, 4):
    rings = []
    for t in run(0, 1, 22):
      z = 1557 + 318 * t
      u = 0.039 if i == 1 else 0.039 + 0.137 * (i - 1)
      h = (31 + 21 * (i == 1)) * (0.24 + 0.76 * sin(pi * t) ** 0.44)
      rings.append(
        [
          lid(s, u + w, z, delta)
          for w, delta in [
            (-0.009, -8),
            (-0.009, h - 5),
            (-0.006, h),
            (0, h + 1),
            (0.006, h),
            (0.009, h - 5),
            (0.009, -8),
          ]
        ]
      )
    molded('IntakeStrake' + j + str(i), rings, m['cf'], p)
  # Locking tab and removable rear service cover within the deck.
  door = [lid(s, u, z, 1) for u, z in boxpath(0.771, 1710, 0.108, 139, 0.039, 34, 7)]
  seam('Access' + j, door + [door[0]], 1.75, m['deep'], p)
  molded(
    'Catch' + j,
    [[lid(s, u, z, h) for u, z in boxpath(0.765, 1644, 0.023, 69, 0.01, 11)] for h in (0, 6)],
    m['alloy'],
    p,
    1.3,
  )
  # Rear lip rises above the inlet. Roll the ends down into the shoulders.
  sections = []
  for v in run(0, 1, 32):
    h = 1 - v**8
    sections.append(
      [
        lid(s, v * 0.967, z, d * h + b)
        for z, d, b in (
          (1871, 0, -19),
          (1880, 6, 0),
          (1903, 22, 0),
          (1968, 51, 1),
          (1987, 60, 2),
          (1998, 60, 2),
          (2004, 57, 1),
          (2009, 42, 0),
          (2004, 13, 0),
          (2034, 0, 2),
          (2037, 0, -10),
        )
      ]
    )
  return sections


def keel(p, m):
  root = []
  for z in run(711, 1517, 41):
    a = (z - 711) / 806
    t = (0.024 + 0.061 * ease(0, 0.11, a)) * (1 - 0.27 * a)
    root.append(
      [
        crown(1, t * u, z, d)
        for u, d in (
          (-1, -2),
          (-1, 2),
          (-0.92, 6),
          (-0.63, 7),
          (0, 8),
          (0.66, 7),
          (0.96, 6),
          (1, 2),
          (1, -2),
        )
      ]
    )
  molded('SharkSeat', root, m['lip'], p)
  top = [
    (723, 1276, 2),
    (779, 1281, 5),
    (1050, 1333, 7),
    (1330, 1362, 8),
    (1536, 1379, 7),
    (1721, 1395, 5),
    (1794, 1401, 3),
  ]
  sections = []
  for z in sorted({*run(723, 1794, 49), 1478, 1499, 1511, 1517, 1523, 1534, 1557, 1773, 1791}):
    y, w = curve(top, z)
    base = crown(1, 0, min(z, 1517))[1] + 4
    if z > 1478:
      base = curve(
        [
          (1478, crown(1, 0, 1478)[1] + 4),
          (1499, 963),
          (1511, 1040),
          (1517, 1155),
          (1534, 1278),
          (1557, 1303),
          (1721, 1330),
          (1794, 1362),
        ],
        z,
      )[0]
    width = w + 14 * ease(725, 953, z) * ease(1550, 1478, z)
    sections.append(
      [
        (x, h, z)
        for x, h in (
          (-width, base),
          (-width, base + 6),
          (-w - 3, base + (y - base) * 0.24),
          (-w - 0.6, y - 10),
          (-w, y - 4),
          (-w * 0.74, y),
          (w * 0.74, y),
          (w, y - 4),
          (w + 0.6, y - 10),
          (w + 3, base + (y - base) * 0.24),
          (width, base + 6),
          (width, base),
        )
      ]
    )
  molded('SharkFin', sections, m['resin'], p)


def deck(waist, m):
  p = mount('Induction', parent=waist)
  a, b = [inlet(s, j, p, m) for s, j in sides()]
  molded('DuckTail', [*reversed(a), *b[1:]], m['coat'], p)
  keel(p, m)
