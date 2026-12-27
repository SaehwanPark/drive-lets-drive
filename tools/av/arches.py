"""Skin body rails and daylight openings in metres. Curves belong to the individual cars."""

from math import cos, sin, pi, tau
from kit import block, sheet, rail, mesh
from surface import arc, curve, steps, well, mix


def focus(p):
  # Surface stitches are authored in the coach's frame. Set each optical
  # origin to its own emitting area before exporting the light anchors.
  from mathutils import Vector, Matrix

  for o in p.children_recursive:
    if o.type == 'MESH' and o.name.startswith(('Head_', 'Brake_', 'Signal_')) and not o.children:
      mid = sum((a.co for a in o.data.vertices), Vector()) / len(o.data.vertices)
      o.data.transform(Matrix.Translation(-mid))
      o.location += o.rotation_euler.to_matrix() @ mid


HANDS = [(-1, 'L'), (1, 'R')]


def fin(name, x, width, section, mat, parent, radius=0.003):
  """Extrude a transverse foil or a lengthwise fence from its y,z outline."""
  n = len(section)
  points = [(u, y, z) for u in (x - width / 2, x + width / 2) for y, z in section]
  faces = [tuple(range(n)), tuple(range(n, n * 2))]
  faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
  return mesh(name, points, faces, mat, parent, closed=True, bevel=radius)


def inset(name, p, m, at, outline, mat, stroke=0.006, seal='seal'):
  """Round a planar outline, then project it onto the underlying skin."""
  points = []
  if sum(y * v - z * u for (y, z), (u, v) in zip(outline, outline[1:] + outline[:1])) < 0:
    outline = outline[::-1]
  for j, (y, z) in enumerate(outline):
    a, b = outline[j - 1], outline[(j + 1) % len(outline)]
    for t in steps(7):
      points.append(
        at(
          y + 0.14 * ((a[0] - y) * (1 - t) ** 2 + (b[0] - y) * t * t),
          z + 0.14 * ((a[1] - z) * (1 - t) ** 2 + (b[1] - z) * t * t),
        )
      )
  y, z = (sum(col) / len(outline) for col in zip(*outline))
  mid = at(y, z)
  rows = [[at(mix(y, q[1], t), mix(z, q[2], t)) for q in points] for t in steps(12, 0.001, 1)]
  sheet(name, rows, mat, p, wrap=True, flip=mid[0] > 0)
  if stroke:
    m.get('edging', rail)(name + 'Edge', points + points[:1], stroke, m[seal], p)


def monocoque(p, m, axles, r, profiles, side, sweep, chin=0.137):
  # The top surface follows the center valley, ridge, shoulder and outer
  # shut line. Keep the edge of the wheel cutout circular as it dips down.
  profile = curve(profiles)
  ends = (profiles[0][0], profiles[-1][0])
  from functools import lru_cache

  @lru_cache(maxsize=2048)
  def cross(z):
    center, peak, width, crest, edge = profile(z)
    return curve(
      [
        (0, center),
        (0.34, center - 0.008),
        (0.53, peak - 0.026),
        (0.71, peak),
        (0.89, mix(peak, crest, 0.36)),
        (1, crest),
      ]
    )

  def at(u, z):
    center, peak, width, crest, edge = profile(z)
    # Section points have nonzero slopes at the shoulder.
    y = cross(z)(u)[0]
    return width * u, y, z + sweep(z) * u**4

  zs = set(steps(204, *ends))
  for c in axles:
    for t in steps(68, 0, pi):
      zs.add(c - r * cos(t))
    zs.update([c - r - 0.023, c + r + 0.023])
  zs = sorted(zs)
  for h, k in HANDS:

    def skin(y, z, dx=0):
      _, _, width, crest, edge = profile(z)
      return h * (width + side(y, z, crest, edge) + dx), y, z + sweep(z)

    for i, c in enumerate(axles):
      m.get('arch', arc)(
        c, h, r, 0.356, lambda y, z: abs(skin(y, z)[0]), m['seal'], p, k + str(i), depth=0.39
      )
    grid = []
    for z in zs:
      peak = profile(z)[3]
      start = well(z, axles, r, chin, 0.356)
      assert peak - start > 0.008, (z, peak, start)
      grid.append([skin(y, z) for y in steps(24, start, peak)])
    sheet('Haunch' + k, grid, m['coat'], p, flip=h < 0)
    sheet(
      'Brow' + k,
      [[(x * h, y, z1) for x, y, z1 in (at(u, z) for u in steps(40))] for z in zs],
      m['coat'],
      p,
      flip=h > 0,
    )
    for i, z in enumerate(ends):
      rows = []
      for f in steps(18):
        row = []
        width = profile(z)[2]
        add = abs(skin(mix(chin, profile(z)[3], f), z)[0]) - width
        for u in steps(40):
          x, y, v = at(u, z)
          row.append((h * (x + add * u**4), mix(chin, y, f), v))
        rows.append(row)
      sheet('Closure' + k + str(i), rows, m['coat'], p, flip=(i == 0) == (h > 0))
  block('Keel', (0, chin + 0.022, 0), (0.884, 0.066, 3.99), m['seal'], p, 0.019)

  def panel(h, y, z, offset=0.004):
    _, _, width, crest, edge = profile(z)
    return h * (width + side(y, z, crest, edge) + offset), y, z + sweep(z)

  at.profile = profile
  return panel, at


def canopy(p, m, contour, belts, split, openings, glazing, railwidth=0.018):
  # The inner roof gutter also defines the edge of the windshield.
  top, foot = curve(contour), curve(belts)

  def border(z, f):
    h, w, drop = top(z)
    y, x = foot(z)
    return mix(x, w, f) + 0.014 * sin(pi * f), mix(y, h - drop, f)

  def side(h, z, f, d=0):
    x, y = border(z, f)
    return x * h + d * h, y, z

  for h, k in HANDS:
    for j, (start, end, kind) in enumerate(glazing):

      def point(z, u):
        y, w, d = top(z)
        return h * w * u, y - d * u**2.5, z

      grid = [[point(z, u) for u in steps(24)] for z in steps(48, start, end)]
      sheet('Roof' + k + str(j), grid, m[kind], p, flip=h > 0)
      if kind == 'glass':
        for i, row in enumerate((grid[0], grid[-1])):
          rail(f'Bond{k}{j}{i}', row, 0.009, m['gloss'], p)
    dates = sorted(
      set(
        [contour[0][0], contour[-1][0], *split]
        + [v for item in openings for v in (item[0][0], item[-1][0])]
      )
    )
    for i, (a, b) in enumerate(zip(dates, dates[1:])):
      item = next((q for q in openings if q[0][0] <= a < b <= q[-1][0]), None)
      if item is None:
        sheet(
          'Post' + k + str(i),
          [[side(h, z, f) for f in steps(8)] for z in steps(28, a, b)],
          m['gloss' if m.get('blackPosts') and i > 0 and b < contour[-1][0] else 'coat'],
          p,
          flip=h < 0,
        )
        continue
      aperture = curve(item)
      grid = [[], [], []]
      for z in steps(65, a, b):
        low, high = aperture(z)
        for row, (u, v) in zip(grid, [(0, low), (low, high), (high, 1)]):
          row.append([side(h, z, f) for f in steps(8, u, v)])
      for j, row in enumerate(grid):
        sheet(f'Frame{k}{i}{j}', row, m['glass' if j == 1 else 'coat'], p, flip=h < 0)
      path = (
        [a[0] for a in grid[1]]
        + grid[1][-1][1:-1]
        + [a[-1] for a in reversed(grid[1])]
        + grid[1][0][-2:0:-1]
      )
      m.get('edging', rail)('SashEdge' + k + str(i), path + path[:1], 0.008, m['gloss'], p)
    edge = [side(h, z, 1) for z in steps(102, *[a[0] for a in (contour[0], contour[-1])])]
    rail('Gutter' + k, edge, railwidth, m['coat'], p)


def projector(p, m, h, k, center, rx, ry, angle, offset, quad=True):
  """Tilt the light well into the fender. The outer ring is not emissive."""

  def point(t, r, d, x=0, y=0):
    u = x + r * rx * cos(t)
    v = y + r * ry * sin(t)
    return (
      h * (center[0] + u),
      center[1] + cos(angle) * v + sin(angle) * d,
      center[2] + sin(angle) * v - cos(angle) * d + offset * u,
    )

  def ring(key, section, kind, x=0, y=0):
    sheet(
      key + k,
      [[point(t, r, d, x, y) for t in steps(72, 0, tau)[:-1]] for r, d in section],
      m[kind],
      p,
      flip=h > 0,
      wrap=True,
    )

  ring('Bezel', [(1.08, -0.104), (1.08, -0.008), (1.048, 0.001), (1, 0.004)], 'coat')
  ring('SealRing', [(1, 0.004), (0.96, 0.008), (0.9, 0.008)], 'gasket')
  ring('Lens', [(0.9, 0.008), (0.74, 0.013), (0.44, 0.016), (0.001, 0.017)], 'lens')
  ring('Iris', [(0.45, 0.014), (0.421, 0.024), (0.338, 0.026)], 'reflector')
  ring('Head_', [(0.338, 0.026), (0.22, 0.032), (0.002, 0.034)], 'head')
  if quad:
    for i in range(4):
      t = pi * 0.25 + i * pi * 0.5
      ring(
        'Pin' + str(i),
        [(0.083, 0.013), (0.072, 0.021), (0.002, 0.024)],
        'reflector',
        0.676 * rx * cos(t),
        0.676 * ry * sin(t),
      )


def optic(p, m, at, h, k, x, z, rx, rz, skew=0, convex=0.024):
  """Project a lamp onto the crown. The aperture follows the fender all
  the way down to its leading edge instead of using a planar ellipse."""

  def point(t, r, dy, dx, dz):
    a = z + dz + rz * r * sin(t)
    u = (x + dx + rx * r * cos(t) + skew * (a - z)) / at.profile(a)[2]
    assert 0 < u < 1
    u, y, b = at(u, a)
    return h * u, y + dy, b

  def section(name, seq, mat, dx=0, dz=0, n=84):
    sheet(
      name + k,
      [[point(t, r, d, dx, dz) for t in steps(n, 0, tau)[:-1]] for r, d in seq],
      m[mat],
      p,
      flip=h > 0,
      wrap=True,
    )

  section('Lip', [(1.123, -0.022), (1.077, 0.008), (1.038, 0.015), (1, 0.014)], 'coat')
  section('Rubber', [(1.002, 0.013), (0.972, 0.016), (0.94, 0.017), (0.901, 0.016)], 'gasket')
  section(
    'Bucket',
    [
      (0.907, 0.016),
      (0.821, 0.018),
      (0.713, 0.018),
      (0.629, 0.016),
      (0.447, 0.018),
      (0.219, 0.02),
      (0.002, 0.021),
    ],
    'gloss',
  )
  section('Pinstripe', [(0.89, 0.016), (0.878, 0.02), (0.844, 0.021), (0.841, 0.018)], 'reflector')
  section(
    'Cup',
    [(0.455, 0.018), (0.412, convex + 0.006), (0.339, convex + 0.009), (0.273, convex + 0.006)],
    'dark',
  )
  section('Head_', [(0.285, convex + 0.007), (0.19, convex + 0.013), (0.003, convex + 0.018)], 'head')
  for i in range(4):
    t = pi * (0.25 + i * 0.5)
    dx, dz = 0.622 * rx * cos(t), 0.654 * rz * sin(t)
    section(
      'Socket' + str(i), [(0.139, 0.014), (0.12, 0.026), (0.083, 0.028), (0.002, 0.027)], 'lens', dx, dz, 32
    )
    section('Spot' + str(i), [(0.088, 0.026), (0.074, 0.031), (0.004, 0.031)], 'reflector', dx, dz, 32)


def door(p, m, panel, h, k, z0, z1, line, glass):
  path = [
    (line, z0),
    (line - 0.2, z0 + 0.016),
    (0.271, z0 + 0.048),
    (0.218, z0 + 0.109),
    (0.209, z0 + 0.219),
    (0.209, z1 - 0.103),
    (0.231, z1 - 0.03),
    (0.281, z1),
    (0.477, z1 + 0.074),
    (glass, z1 + 0.133),
  ]
  rail(
    'Shut' + k,
    [
      panel(h, y, z, 0.002)
      for (y, z), (a, b) in zip(path, path[1:])
      for y, z in [(mix(y, a, t), mix(z, b, t)) for t in steps(14)[:-1]]
    ],
    0.003,
    m['gasket'],
    p,
  )
  x, y, z = panel(h, 0.684, z1 - 0.104, 0.006)
  block('Latch' + k, (x, y, z), (0.032, 0.034, 0.144), m['dark'], p, 0.013)
  block('Lever' + k, (x + h * 0.011, y + 0.012, z + 0.004), (0.027, 0.022, 0.167), m['coat'], p, 0.009)
  loc = panel(h, 0.745, z0 + 0.195, 0.001)
  rail(
    'Arm' + k, [loc, (h * 0.893, 0.827, z0 + 0.236), (h * 0.961, 0.899, z0 + 0.238)], 0.024, m['carbon'], p
  )
  block(
    'Mirror' + k,
    (h * 0.971, 0.927, z0 + 0.225),
    (0.207, 0.115, 0.144),
    m['carbon'],
    p,
    0.051,
    (0, h * 0.237, 0),
  )
  block(
    'MirrorGlass' + k,
    (h * 0.967, 0.922, z0 + 0.29),
    (0.164, 0.085, 0.012),
    m['lens'],
    p,
    0.005,
    (0, h * 0.237, 0),
  )
