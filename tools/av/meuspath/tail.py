"""Rear pressings. Dimensions interpolated between B24 / 46 / 50 / 95 / 105."""

from kit import block, material, mount

from .form import boxpath, centre, ease, molded, outer, run, seam, skin, tint
from .grille import contour, radius
from .quarters import edge


# Reference x along the band, up to 866 either side. Tie every section to
# the edge of the rear quarter. The widest plan view is at the rub line.
def end(x, y, d=0):
  u = x / 866
  nose = 2274.5 - 0.000414 * (y - 560) ** 2 - 35 * ease(579, 767, y)
  width = edge(1, 1960, y)[0]
  return u * width, y, nose + d - 84 * u * u - (nose - 2044) * u**8


def pressing(a, b):
  # Sample along the actual press line, including the apex of the bumper.
  u = 866 * a[0] / edge(1, 1960, a[1])[0]
  v = 866 * b[0] / edge(1, 1960, b[1])[0]
  return [
    end(u + (v - u) * t, a[1] + t * (b[1] - a[1]))
    for t in (0, 0.053, 0.153, 0.28125, 0.44, 0.585, 0.74, 0.858, 0.946, 0.988, 1)
  ]


def band(name, parent, m, lo, hi, a, b, kind='coat'):
  ys = sorted({*run(a, b, 10), *([560] if a <= 560 <= b else [])})
  skin(name, [[end(x, y) for x in run(lo, hi, 49)] for y in ys], m[kind], parent, hi < lo)


def opening(name, parent, m, s, bounds, edgepoint, paint='coat', depth=-12):
  x1, x2, y1, y2 = bounds
  path = contour(28)

  def row(u, v):
    outside = end(s * (x1 + (u + 1) * (x2 - x1) * 0.5), y1 + (v + 1) * (y2 - y1) * 0.5)
    inner = edgepoint(u, v, 0)
    return [*pressing(outside, inner), edgepoint(u, v, depth * 0.26), edgepoint(u, v, depth)]

  skin('Valance' + name, [row(u, v) for u, v in path + [path[0]]], m[paint], parent, s > 0)
  return path + [path[0]]


def lens(parent, m, s, k):
  # Recessed inner end of the central bar, clear centre and taper at the corner.
  def point(u, v, d):
    u, v = radius(u, v, 0.14, 0.49)
    x = 655 + 202 * u + 26 * (1 - v * v) * ease(-0.51, -1, u) - 18 * (1 - v) * ease(0.51, 1, u)
    y = 685 - 11 * u - 14 * u * u + v * (56 - 11 * u - 12 * u**6)
    return end(s * x, y, d)

  path = opening('Light' + k, parent, m, s, (445, 866, 578, 775), point)

  def glass(u, v, d):
    x, y, z = point(u, v, d)
    return x, y, z + 6 * (1 - v * v)

  seam('Bonded' + k, [point(u, v, -2) for u, v in path], 4.5, m['gasket'], parent)
  # Keep the depth of each aperture even where the skin wraps around.
  for key, dep, mat in (('Socket', -10, 'lacquer'), ('RedCap', 4, 'redfilm')):
    skin(
      'Tail' + key + k,
      [[glass(u, v, dep) for u in run(-0.995, 0.995, 55)] for v in run(-0.99, 0.99, 18)],
      m[mat],
      parent,
      s < 0,
    )

  def bar(name, lo, hi, y, h, d, mat):
    rows = []
    for u in run(lo, hi, 51):
      t = (u - lo) / (hi - lo)
      e = 1 - 0.58 * (2 * t - 1) ** 20
      rows.append(
        [glass(u, y(u) + w * (h * e), d + v) for w, v in boxpath(0, 0, 1, 3.5, 0.49, 2, 4)]
      )
    centre(molded(name + k, rows, m[mat], parent))

  bar('LightGuide', -0.967, 0.961, lambda u: 0.704 + 0.032 * u, 0.139, -1, 'run')
  bar('Brake_', -0.947, 0.933, lambda u: 0.651 + 0.018 * u, 0.091, 1.92, 'stop')
  bar('TurnMask', -0.909, 0.795, lambda u: 0.114 + 0.099 * u, 0.302, -1, 'dark')
  bar('Reverse', -0.891, -0.372, lambda u: 0.084 + 0.083 * u, 0.161, 2, 'reverse')
  bar('Signal_R', -0.364, 0.714, lambda u: 0.105 + 0.091 * u, 0.158, 2, 'signal')
  bar('Prism', -0.867, 0.683, lambda u: 0.198 + 0.113 * u, 0.065, 4.33, 'reflector')
  bar('Rebound', -0.931, 0.914, lambda u: -0.566 + 0.19 * u + 0.09 * u**2, 0.124, 1, 'lacquer')
  for i, u in enumerate(run(-0.848, 0.663, 25)):
    seam(
      'Dioptre' + k + str(i),
      [glass(u, v + u * 0.094, 5) for v in (-0.017, 0.14, 0.281)],
      1.22,
      m['lens'],
      parent,
      6,
    )


def reflector(parent, m, s, k):
  def slot(u, v, d):
    a, b = radius(u, v, 0.13, 0.58)
    x = 681 + 136 * a + 12 * b
    return end(s * x, 436 + 21 * b - 5 * a, d)

  path = opening('Red' + k, parent, m, s, (445, 866, 368, 503), slot, depth=-16)
  seam('RearLip' + k, [slot(u, v, -8) for u, v in path], 2.4, m['gasket'], parent)
  skin(
    'Reflex' + k,
    [[slot(u, v, -8) for u in run(-1, 1, 52)] for v in run(-1, 1, 14)],
    m['reflex'],
    parent,
    s < 0,
  )
  for i in range(2):
    v = -0.27 + 0.54 * i
    points = [
      slot(-0.83 + 0.059 * j + q, v + a, -6)
      for j in range(28)
      for q, a in ((-0.018, 0.086), (0, -0.116), (0.018, 0.086))
    ]
    seam('Refraction' + k + str(i), points, 1.36, m['lacquer'], parent, 5)


def recess(parent, m):
  def notch(u, v, d):
    p, q = radius(u, v, 0.165, 0.339 if v > 0 else 0.003)
    x = p * (224 - 35 * q)
    y = 441 + 73 * q
    pt = end(x, y)
    return outer(pt, (pt[0], y, 2181), -d / 60)

  def edge(u, v):
    o = end(445 * u, 473 + 105 * v)
    a = notch(u, v, 0)
    return [*pressing(o, a), notch(u, v, -6), notch(u, v, -60)]

  path = contour(30)
  # Exclude the bottom return, which opens on the dark bumper below.
  skin('NumberSurround', [edge(u, v) for u, v in path[:91]], m['coat'], parent, True)
  skin(
    'Backing',
    [[notch(u, v, -60) for u in run(-1, 1, 29)] for v in run(-1, 1, 15)],
    m['dry'],
    parent,
  )
  block('PlateTray', (0, 0.424, 2.188), (0.367, 0.164, 0.012), m['gloss'], parent, 0.005)
  block('Registration', (0, 0.427, 2.197), (0.348, 0.144, 0.007), m['blanket'], parent, 0.003)
  for i in (-1, 1):
    block(
      'PlateLED' + str(i),
      (i * 0.115, 0.512, 2.209),
      (0.052, 0.009, 0.021),
      m['reflector'],
      parent,
      0.004,
    )
    block(
      'PlateGuard' + str(i),
      (i * 0.115, 0.517, 2.215),
      (0.063, 0.011, 0.037),
      m['gasket'],
      parent,
      0.004,
    )

  def base(x, y):
    p = end(x, y)
    r = 1 - ease(241, 259, abs(x))
    return outer(p, (p[0], y, 2189), r * ease(313, 368, y))

  skin(
    'Skirt', [[base(x, y) for x in run(-445, 445, 88)] for y in run(313, 368, 9)], m['dry'], parent
  )
  for i in (-1, 1):
    skin(
      'SlotReturn' + str(i),
      [[notch(i, -1, d) for d in run(-60, 0, 12)], [base(i * x, 368) for x in run(238, 259, 12)]],
      m['throat'],
      parent,
      i > 0,
    )
    block(
      'CornerPack' + str(i),
      (i * 0.224, 0.351, 2.177),
      (0.098, 0.045, 0.022),
      m['throat'],
      parent,
      0.003,
    )


def tail(waist, m):
  parent = mount('RearCover', parent=waist)
  m['redfilm'] = tint(material('Ruby', 0x9C0620, 0.104, 0.267), 0.243)
  m['reflex'] = material('Prismatic', 0xAC0C18, 0.267, 0.376)
  band('EngineApron', parent, m, -445, 445, 578, 775)
  recess(parent, m)
  for s, k in ((-1, 'L'), (1, 'R')):
    lens(parent, m, s, k)
    band('Strike' + k, parent, m, s * 445, s * 866, 503, 578)
    reflector(parent, m, s, k)
    seam(
      'ValanceBreak' + k,
      [end(s * x, 368, 0.42) for x in run(260, 866, 51)],
      2.15,
      m['gasket'],
      parent,
    )
