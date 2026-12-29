"""Engine covers with two submerged inlets and ten open exhaust slots."""

from math import pi, sin, sqrt

from flugplatz.form import pair
from meuspath.form import curve, ease, run, seam, skin
from meuspath.grille import screen

from .section import crown, depth, station


def width(z):
  return crown(1, z, 1)[0] if z < 969 else station(z)[1]


def upper(z):
  if z < 969:
    return crown(1, z, 0)[1]
  return curve(
    [(969, 928), (1071, 906), (1377, 886), (1591, 867), (1740, 836), (1911, 784), (2020, 733)], z
  )[0]


def cap(t):
  # Invert the bowed quarter-window section at its trailing edge, where
  # the side glass, roof and engine cover gather onto one surface.
  _, u, y, _, _ = station(969)
  w, edge, _ = crown(1, 969, 1)
  if t * u <= w:
    h = crown(1, 969, t * u / w)[1]
  else:
    k = 0.704 * (u - w) + 16
    a = u - w - k
    v = (sqrt(a * a + 4 * k * u * (1 - t)) - a) / (2 * k)
    h = y + (edge - y) * v
  return (h - y) / (928 - y)


def fair(s, x, z, d=0):
  if z < 969:
    h = crown(s, z, x / width(z))[1]
    return s * x, h + d, z
  _, u, y, _, _ = station(z)
  t = x / u
  blend = ease(969, 1209, z)
  target = 1 - t * t * (0.666 + 0.334 * t * t)
  target += (1 - t * t - target) * ease(1900, 2020, z)
  f = target if blend == 1 else cap(t) * (1 - blend) + target * blend
  return s * x, y + (upper(z) - y) * f + d, depth(z, x)


def cut(z):
  # Width of the lacquered carbon assembly. Paint wraps back round it.
  return curve(
    [
      (418, 177),
      (527, 286),
      (689, 343),
      (799, 366),
      (969, 381),
      (1110, 419),
      (1323, 448),
      (1660, 450),
      (1928, 439),
      (1995, 427),
      (2020, 386),
    ],
    z,
  )[0]


def border(s, k, par, m):
  a = sorted({*run(418, 969, 31), *run(969, 2020, 63), 1995})
  # At 969 the side window closes against the lid. Land one strip
  # on the crown and start the next at the full shoulder width.
  for j, zs in enumerate(([z for z in a if z <= 969], [z for z in a if z >= 969])):
    rows = []
    for z in zs:
      outer = width(z) if j else crown(1, z, 1)[0]
      rows.append([fair(s, x, z) for x in run(cut(z), outer, 23)])
    skin('FlankRoof' + k + str(j), rows, m['coat'], par, flip=s > 0)
  seam('GlassEdge' + k, [fair(s, cut(z), z) for z in a], 3.8, m['wax'], par)
  skin(
    'TintBack' + k,
    [[fair(s, cut(z) * t, z) for t in run(0, 1, 14)] for z in run(418, 768, 25)],
    m['wax'],
    par,
    flip=s > 0,
  )
  for i, mid in enumerate([False, True]):
    rows = []
    for z in run(768, 1975, 73):
      row = run(0, 52, 6) if mid else run(cut(z) - 26, cut(z), 4)
      rows.append([fair(s, x, z) for x in row])
    skin('InsetEdge' + k + str(i), rows, m['wax'], par, flip=s > 0)
    seam('Beading' + k + str(i), [r[-1 if mid else 0] for r in rows], 1.63, m['mg'], par)
  skin(
    'CloseOut' + k,
    [[fair(s, t * cut(z), z) for t in run(0, 1, 18)] for z in run(1975, 2020, 6)],
    m['wax'],
    par,
    flip=s > 0,
  )
  seam(
    'TransomCut' + k, [fair(s, cut(2020) * t, 2020) for t in run(0, 1, 22)], 2.6, m['under'], par
  )


def duct(s, k, par, m):
  # Diffuser-shaped planform opens up gradually, then rapidly as the
  # incoming stream plunges into the engine cooling core.
  def edge(z):
    return curve(
      [
        (768, 225, 1),
        (889, 226, 21),
        (1005, 235, 41),
        (1137, 239, 73),
        (1281, 238, 138),
        (1360, 236, 158),
        (1410, 236, 154),
      ],
      z,
    )

  for i in range(2):
    rows = []
    for z in run(768, 1410, 53):
      c, r = edge(z)
      lo, hi = (52, c - r) if i == 0 else (c + r, cut(z) - 26)
      rows.append([fair(s, x, z) for x in run(lo, hi, 12)])
    skin('DuctLand' + k + str(i), rows, m['carbon'], par, flip=s > 0)

  def drop(z, t):
    return (z - 768) ** 1.65 / (642**1.65) * (87 - 7 * t * t)

  def ramp(z, t):
    c, r = edge(z)
    return fair(s, c + t * r, z, -drop(z, t))

  skin(
    'Naca' + k,
    [[ramp(z, t) for t in run(-1, 1, 18)] for z in run(768, 1410, 53)],
    m['tray'],
    par,
    flip=s > 0,
  )
  for i, t in enumerate((-1, 1)):
    rows = []
    for z in run(768, 1410, 53):
      c, r = edge(z)
      rows.append([fair(s, c + t * r, z, -drop(z, t) * v) for v in (0, 0.031, 0.86, 1)])
    skin('RampWall' + k + str(i), rows, m['tray'], par, both=True)
    seam('RampLip' + k + str(i), [r[0] for r in rows], 1.47, m['mg'], par)

  def face(u, v, d):
    c, r = edge(1410)
    x = c + u * r
    return fair(s, x, 1410 + d, -drop(1410, u) * (0.5 - 0.5 * v))

  screen('AirFeed' + k, par, face, m['mg'], m['darken'], 154, 43, 13, 1.34, reverse=s < 0)
  skin(
    'FeedLip' + k,
    [
      [fair(s, 236 + 154 * u, z, -d) for u in run(-1, 1, 20)]
      for z, d in [(1410, 11), (1408, 6), (1409, 2), (1411, 0.2), (1419, 0)]
    ],
    m['carbon'],
    par,
    both=True,
  )


def relief(s, k, par, m):
  ends = [(1481, 0.274), (1572, 0.317), (1663, 0.334), (1754, 0.308), (1845, 0.242)]
  for i, (c, r) in enumerate(ends):
    tag = k + str(i)
    a = c - 43 if i else 1410
    b = c + 48 if i < 4 else 1975

    # Sweep forward toward the spine. The slots shorten again at the tail.
    def pt(u, t, c=c, r=r, a=a, b=b):
      x = 0.5 + u
      delta = sin(pi * (u / r + 1) / 2) ** 0.616 if abs(u) < r else 0
      z0 = c + 47 * u
      v = (z0 - a) / (b - a)
      z = a + (b - a) * t
      u1 = t / v if t < v else (1 - t) / (1 - v)
      z += (-5 if t < v else 6) * delta * u1**1.31
      height = delta * ((-16 if t < v else 2.8) * u1**2.41)
      return fair(s, 52 + x * (cut(z) - 78), z, height)

    coords = [*run(-0.5, -r, 5)[:-1], *run(-r, r, 26)[:-1], *run(r, 0.5, 5)]

    def at(u, v, side, c=c, a=a, b=b):
      t = (c + 47 * u - a) / (b - a)
      return pt(u, t * (1 - v) if not side else t + (1 - t) * v)

    for h in range(2):
      rows = [[at(u, v, h) for u in coords] for v in run(0.000001, 1, 11)]
      skin('Slat' + tag + str(h), rows, m['carbon'], par, flip=(s > 0) == bool(h))
    # Inner return ends 12 mm below the surface. From a shallow angle
    # one sees this lip and the shadows in the engine bay underneath.
    lip = [at(u, 0.000001, 1) for u in coords[5:-5]]
    skin(
      'CutLip' + tag,
      [[(x, y - d, v + 1.4) for d in (0, 2, 12)] for x, y, v in lip],
      m['tray'],
      par,
      both=True,
    )
    screenrows = []
    for u in coords[5:-5]:
      x, y, z = at(u, 0.000001, 0)
      screenrows.append([(x, y - 13, z + e) for e in (-5, 7, 46)])
    skin('HotScreen' + tag, screenrows, m['darken'], par, both=True)


def cover(par, m):
  for s, k in pair():
    border(s, k, par, m)
    duct(s, k, par, m)
    relief(s, k, par, m)
