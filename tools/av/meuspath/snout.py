"""One low centre cooler and two raised side mouths. B4/42/72/78/80/84."""

from math import cos, pi, sin

from kit import material, mount

from .bonnet import surface
from .form import boxpath, centre, ease, molded, outer, run, seam, skin
from .grille import contour, radius, screen
from .quarters import crown, edge

Z = -1950


def face(x, y, d=0):
  q = x / 866
  width = edge(1, Z, y)[0]
  z = -2223 + 94 * q * q + 179 * q**10
  curve = 6 * (1 - q * q) * ((y - 339) / 160) ** 2
  return width * q, y, z + d + curve


def radiator(parent, m, s, k):
  corner = bool(s)

  def point(u, v, recess, depth):
    if corner:
      up, vp = radius(u, v, 0.165, 0.19)
      x = s * (641 + (179 - 20 * recess) * up + 6 * vp)
      y = 327 + (145 - 32 * recess) * vp + 17 * up - 17 * recess
    else:
      up, vp = radius(u, v, 0.074, 0.289 if v > 0 else 0.106)
      x = (417 - 9 * recess) * up * (1 - vp * 0.012)
      y = 246 + (81 - 6 * recess) * vp - 10 * up**2 - 5 * recess
    return face(x, y, depth)

  def frame(u, v):
    return face(s * (655 + 211 * u) if corner else u * 444, 328.5 + v * 164.5)

  def sweep(u, v):
    p = point(u, v, 0, 2.7)
    outside = frame(u, v)
    return [
      outside,
      outer(outside, p, 0.23),
      outer(outside, p, 0.78),
      point(u, v, -0.09, 0.15),
      p,
      point(u, v, 0.055, 7.1),
    ]

  path = contour()
  skin('Bumper' + k, [sweep(u, v) for u, v in path + [path[0]]], m['coat'], parent, s < 0)
  skin(
    'LeadingEdge' + k,
    [
      [
        point(u, v, recess, d)
        for recess, d in (
          (0.035, 5),
          (0.095, 4.2),
          (0.89, 4.2),
          (1, 6.6),
          (1.06, 10.5),
          (1.1, 43),
          (1.05, 69),
        )
      ]
      for u, v in path + [path[0]]
    ],
    m['dry' if s else 'throat'],
    parent,
    s < 0,
  )

  def grill(x, y, z):
    return point(x, y, 1.017, 41 + z)

  screen(
    k,
    parent,
    grill,
    m['wire'],
    m['block'],
    159 if s else 409,
    113 if s else 75,
    10 if s else 11,
    1.35,
    s < 0,
  )
  if s:
    vane = []
    for a in run(-1, 1, 25):
      z = 641 + a * 135
      y = 441 + 13 * a + 7 * (1 - a**8)
      f = sin(0.5 * pi * (a + 1)) ** 0.28
      vane.append([face(s * z, y + t * (2 + 9 * f), d) for d, t in boxpath(2, 0, 5, 1, 2, 0.46, 3)])
    molded('Daylight' + k, vane, m['gloss'], parent)
    centre(
      molded(
        'Signal_F' + k,
        [
          [
            face(s * (641 + u * 121), 445 + 12 * u + v * (2 + 4.5 * (1 - u**6)), depth)
            for depth, v in boxpath(-2, 0, 3, 1, 1.3, 0.46, 3)
          ]
          for u in run(-1, 1, 23)
        ],
        m['signal'],
        parent,
      )
    )
    seam(
      'ClearBar' + k,
      [face(s * (641 + a * 112), 448 + 13 * a, -5.4) for a in run(-1, 1, 22)],
      2.1,
      m['reflector'],
      parent,
    )
  else:
    for j in (-1, 1):
      seam(
        'Divider' + str(j),
        [point(0.34 * j, a, 1, 44) for a in (-1, 0, 1)],
        3.3,
        m['gasket'],
        parent,
      )


def top(x, t):
  q = x / 866
  a = face(x, 493)
  u = abs(q) * edge(1, Z, 513)[0]
  if u < 438:
    b = surface(1, u, Z)
  else:
    b = crown(1, Z, 1 - (u - 438) / (edge(1, Z, 513)[0] - 438))
  y = (
    a[1]
    + (b[1] - a[1]) * (1 - (1 - t) ** 2.46)
    + 4 * sin(t * pi) * (1 - abs(q) ** 5)
    + 12 * ease(0.718, 0.922, t) * ease(1, 0.927, t) * ease(443, 397, abs(x))
  )
  v = outer(a, (b[0] if x > 0 else -b[0], b[1], Z), t * (0.31 + 0.69 * t))
  return v[0] + (q * edge(1, Z, y)[0] - v[0]) * q**18, y, v[2]


def crown_band(parent, m):
  # The exit is cut all the way through. The rear strip rolls up into the
  # painted lip on the output side, so no wire floats over the body paint.
  xs = run(-431, 431, 72)

  def limits(x):
    a = x / 431
    w = 0.099 * (1 - 0.25 * a**4) * max(0, 1 - a**22) ** 0.5
    t = 0.793 + 0.032 * a * a
    return t - w, t + w

  for k, d in enumerate((run(-866, -431, 34), run(431, 866, 34))):
    skin('Brow' + str(k), [[top(x, t) for x in d] for t in run(0, 1, 32)], m['coat'], parent, True)
  for k in (0, 1):
    skin(
      'Bow' + str(k),
      [
        [top(x, limits(x)[k] * (1 - v) + v * k) for x in xs] for v in run(0, 1, 25 if not k else 15)
      ],
      m['coat'],
      parent,
      bool(k),
    )

  def crescent(u, v, d=0):
    x = 431 * max(-1, min(1, u))
    a, b = limits(x)
    px, y, z = top(x, a + (b - a) * (v + 1) / 2)
    return px, y - d * 0.83, z + d * 0.24

  for j in (-1, 1):
    skin(
      'Exit' + str(j),
      [
        [crescent(x / 431, j * (1 - w), d) for x in xs]
        for d, w in ((0, 0), (2, 0.023), (6, 0.056), (24, -0.15))
      ],
      m['dry'],
      parent,
      j > 0,
    )
  screen(
    'Escape',
    parent,
    lambda u, v, d: crescent(u, v, 9 + d),
    m['wire'],
    m['throat'],
    431,
    31,
    8,
    0.84,
  )
  seam('LidEdge', [top(u, 0.994) for u in run(-452, 452, 58)], 2.9, m['gasket'], parent)
  ring = []
  for a in run(0, 2 * pi, 42):
    x = 365 + 23 * cos(a)
    h = 490 + 23 * sin(a)
    if h < 493:
      p = face(x, h, -0.95)
    else:
      t = (h - 493) / 135
      px, y, z = top(x, t)
      p = px, y + 0.37, z - 0.92
    ring.append(p)
  seam('TowPlug', ring, 1.26, m['fast'], parent, 6)


def lip(parent, m, s, k):
  sections = []
  for x in run(0, 866, 55):
    q = x / 866
    bx, _, bz = face(s * x, 164)
    reach = min(2274.5 + bz, 59 + 3 * q - 44 * q**3)
    tip = bz - reach
    sections.append(
      [
        (bx, y, z)
        for y, z in (
          (167, bz + 126),
          (169, bz + 1),
          (165, bz - 3),
          (141, bz - 16),
          (134, tip + 9),
          (131, tip),
          (114, tip),
          (106, tip + 6),
          (106, bz + 121),
        )
      ]
    )
  molded('Splitter' + k, sections, m['dry'], parent)
  # Continue behind the corner, then climb up in front of the wheel.
  blade = []
  for z in run(-1960, -1615, 26):
    w = edge(1, max(z, Z), 168)[0]
    blade.append(
      [
        (s * (w + u), y, z)
        for u, y in (
          (-167, 106),
          (21, 106),
          (26, 112),
          (26, 130),
          (18, 135),
          (6, 146),
          (-6, 176),
          (-130, 165),
        )
      ]
    )
  molded('Winglet' + k, blade, m['dry'], parent, 3)
  station = []
  for y in run(127, 442, 18):
    t = (y - 127) / 315
    station.append(
      [edge(s, z, y, delta) for z, delta in boxpath(-1694 + 18 * t, 4, 28, 21 - 7 * t, 7, 7, 4)]
    )
  molded('Dam' + k, station, m['dry'], parent)
  skin(
    'WheelAir' + k,
    [[edge(s, z, y, 5) for z in run(-1668, -1624, 8)] for y in run(163, 429, 18)],
    m['throat'],
    parent,
    s < 0,
  )
  for i in range(2):
    rows = []
    for t in run(0, 1, 32):
      z = -1946 + 227 * t
      y = 220 + 68 * i + 62 * t * t + 21 * i * t
      w = sin(t * pi) ** 0.8
      rows.append(
        [
          edge(s, z + u * 0.25, y + v, 1 + u * (0.28 + 0.72 * w))
          for u, v in boxpath(16 + 6 * t, 0, 19 + 7 * t, 3.8, 4, 2, 4)
        ]
      )
    molded('Flick' + k + str(i), rows, m['weave'], parent)
    seam('Leading' + k + str(i), [r[0] for r in rows], 1.16, m['gloss'], parent, 6)


def cooling(waist, m):
  m['wire'] = material('AnodisedWire', 0x606267, 0.44, 0.605)
  m['block'] = material('Microchannels', 0x181A1E, 0.72, 0.306)
  parent = mount('FrontCover', parent=waist)
  crown_band(parent, m)
  radiator(parent, m, 0, 'Centre')
  for s, k in ((-1, 'L'), (1, 'R')):
    radiator(parent, m, s, k)
    lip(parent, m, s, k)
