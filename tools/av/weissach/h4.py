"""The upright glass, bulb shield and painted headlamp recess on B36, 42, 52."""

from math import atan2, cos, sin, sqrt, tau

from kit import mesh, mount, rail, sheet
from profiles import blend, samples

from .boot import divider
from .press import joint, nose, tiers

cx, cy, cz = 0.701, 0.687, -1.994
co, si = cos(0.424), sin(0.424)


def lamp(parent, m, k, s):
  # The lens faces out a little as well as up. Working in this oblique
  # frame keeps the flutes parallel to the bulb shield at the back.
  def pos(u, v, w):
    z = v * si - w * co
    return s * (cx + u * 0.998 - z * 0.063), cy + co * v + si * w, cz + u * 0.063 + z * 0.998

  def ring(r, d, n=76):
    return [pos(r * cos(a), r * 1.067 * sin(a), d) for a in samples(0, tau, n)[:-1]]

  def surround(name, values, tint):
    sheet(name + k, [ring(r, d) for r, d in values], m[tint], parent, wrap=True, flip=s > 0)

  # Meet the raw leading edge of the wing. Stretch the inboard corner down
  # to the bonnet seam and roll the outer tip into the bumper rubber.
  cut = [joint(nose, u) for u in tiers]
  x, y, z = cut[0]
  for v in samples(0.482, x, 31)[:-1]:
    h, u = divider(v)
    cut.append((v, h, u))
  rows = []
  for t in (0, 0.16, 0.34, 0.55, 0.76, 0.94, 1):
    row = []
    for x, y, z in cut:
      a = atan2((y - cy) / 0.971, x - cx)
      p = pos(0.138 * cos(a), 0.147 * sin(a), -0.001)
      x1, y1, z1 = blend((s * x, y, z), p, t)
      row.append(
        (x1 + s * 0.005 * sin(t * 3.14159) * cos(a), y1 + 0.008 * sin(t * 3.14159) * sin(a), z1)
      )
    rows.append(row)
  sheet('Bucket' + k, rows, m['coat'], parent, flip=s > 0, wrap=True)
  surround('BucketSeal', [(0.139, -0.005), (0.14, 0.001), (0.139, 0.004), (0.132, 0.005)], 'gasket')
  surround(
    'EyeRing',
    [(0.139, 0.002), (0.138, 0.009), (0.133, 0.016), (0.122, 0.02), (0.12, 0.019), (0.119, 0.011)],
    'coat',
  )
  surround(
    'GlassStop',
    [(0.122, 0.014), (0.121, 0.021), (0.119, 0.022), (0.116, 0.019), (0.115, 0.013)],
    'seal',
  )
  surround('Retainer', [(0.116, 0.016), (0.114, 0.018), (0.11, 0.014), (0.111, 0.006)], 'foil')
  surround(
    'Bowl',
    [
      (0.115, 0.016),
      (0.112, -0.007),
      (0.104, -0.016),
      (0.091, -0.03),
      (0.064, -0.041),
      (0.021, -0.057),
      (0.0006, -0.058),
    ],
    'reflector',
  )
  # Register the emitter at its true beam centre. The live light resource
  # only replaces the facets of the inner reflector, not the outer glass.
  origin = pos(0, 0, -0.023)
  emitter = mount('Head_' + k, origin, parent)
  rows = []
  for r, d in ((0.101, -0.018), (0.082, -0.03), (0.053, -0.043), (0.001, -0.046)):
    rows.append([tuple(x - e for x, e in zip(p, origin)) for p in ring(r, d)])
  sheet('Beam' + k, rows, m['head'], emitter, wrap=True, flip=s > 0)
  # The lower portion is seen through a different band of fluting.
  # Leave the centre clear so the running emitter reads across the bowl.
  for i, v in enumerate((-0.062, -0.036, -0.013, 0.018, 0.067)):
    band = []
    for y in samples(v, v + 0.010, 4):
      w = sqrt(0.107**2 - y * y)
      band.append([pos(x, y, -0.03 + (x * x + y * y) * 2.27) for x in samples(-w, w, 45)])
    sheet('Cutoff' + str(i) + k, band, m['warm'], parent, flip=s > 0)
  surround(
    'Socket', [(0.019, -0.046), (0.015, -0.014), (0.011, -0.007), (0.0006, -0.006)], 'reflector'
  )

  def surface(x, y):
    return 0.018 + 0.027 * (1 - (x * x + y * y) / 0.116**2)

  group = []
  for t in samples(0, 1, 14):
    r = 0.1175 - 0.1172 * t
    group.append(ring(r, surface(r, 0)))
  sheet('Lens' + k, group, m['clear'], parent, wrap=True, flip=s > 0)
  lines, facets = [], []
  for i in range(-18, 19):
    u = i * 0.00604
    top = sqrt(0.113**2 - u * u)
    base = len(lines)
    for j, t in enumerate(samples(-top, top, 12)):
      for x, add in ((u - 0.00281, 0.00051), (u, 0.00284), (u + 0.00281, 0.00051)):
        lines.append(pos(x, t * 1.067, surface(x, t) + add))
      if j:
        for p in (0, 1):
          a = base + (j - 1) * 3 + p
          f = (a, a + 1, a + 4, a + 3)
          facets.append(f[::-1] if s > 0 else f)
  mesh('Prisms' + k, lines, facets, m['flute'], parent)
  for i, v in enumerate((-0.064, -0.056, -0.021, -0.011, 0.047, 0.056, 0.061)):
    w = sqrt(0.111**2 - v**2)
    rail(
      'Zone' + str(i) + k,
      [pos(t, v, surface(t, v) - 0.0021) for t in samples(-w, w, 24)],
      0.00084,
      m['flute'],
      parent,
      steps=6,
    )
  rail('Fixing' + k, [pos(0, -0.139, d) for d in (0.011, 0.02)], 0.005, m['dark'], parent, steps=10)
  rail(
    'Slot' + k,
    [pos(x, -0.139, 0.02) for x in (-0.0038, 0.0038)],
    0.00114,
    m['foil'],
    parent,
    steps=6,
  )
