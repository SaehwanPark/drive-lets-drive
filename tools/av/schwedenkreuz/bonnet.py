"""Tapered engine cover. The hot outlets actually pass through the cover."""

from math import atan2, cos, pi, sin, tau

from flugplatz.form import pair
from kit import mount
from meuspath.form import curve, ease, outer, run, seam, skin

from .arches import AFT
from .canopy import roof, screen

# Cover longitudinal centrelines at x = 0, 95, 172, 281, 435 mm. The last
# section is the half-cylinder between the two branches of the wing mount.
SPINE = [
  (498, 901, 875, 819, 774, 604),
  (595, 881, 858, 815, 746, 524),
  (704, 857, 833, 789, 688, 481),
  (929, 780, 757, 696, 593, 457),
  (1120, 719, 694, 620, 556, 462),
  (1290, 656, 617, 554, 517, 475),
  (1450, 586, 552, 500, 487, 469),
  (1650, 518, 476, 456, 453, 446),
  (1806, 453, 410, 405, 403, 401),
  (1953, 411, 346, 344, 353, 357),
  (2063, 387, 305, 312, 321, 330),
  (2125, 375, 285, 296, 305, 318),
]
A, B, C, D = 143, 522, 1290, 2063


def cover(s, x, z, h=0):
  a, b, c, d, e = curve(SPINE, z)
  g = curve(AFT, z)[0] if z >= 595 else 471 - 61 * ease(498, 595, z)
  y = curve([(0, a), (54, a + (b - a) * 0.26), (95, b), (172, c), (281, d), (435, e), (548, g)], x)[
    0
  ]
  return (s * x, y + h, z)


def root(s, t):
  if t < 0.3:
    return roof(s, 498, t / 0.3)
  if t < 0.8:
    return screen(s, 2.72, (0.8 - t) * 2)
  return outer(screen(s, 2.72, 0), (s * 548, 471, 498), (t - 0.8) * 5)


def engine_cover(s, k, p, m):
  # Bring the upper door surround into the convex engine cover. Do not
  # continue the overhang of the slider further back than the quarter.
  rows = []
  for z in run(498, 704, 16):
    row = []
    for t in run(0, 1, 60):
      x0, y0, _ = root(s, t)
      x = outer((x0,), (s * 548 * t,), ease(498, 704, z))[0]
      _, y1, _ = cover(s, abs(x0), 498)
      x1, y, _ = cover(s, abs(x), z)
      row.append((x1, y + (y0 - y1) * ease(704, 498, z), z))
    rows.append(row)
  skin('Fairing' + k, rows, m['coat'], p, flip=s > 0)
  seam('FallJoint' + k, rows[0], 1.63, m['seal'], p, 7)
  for i, (x0, x1, z0, z1, n) in enumerate(
    ((0, 548, 704, C, 42), (0, A, C, D, 15), (B, 548, C, D, 4), (0, 548, D, 2125, 47))
  ):
    skin(
      'Clamshell' + k + str(i),
      [[cover(s, x, z) for x in run(x0, x1, n)] for z in run(z0, z1, round((z1 - z0) / 16))],
      m['coat'],
      p,
      flip=s > 0,
    )
  seam('BellyJoint' + k, [cover(s, 548, z, 1.3) for z in run(596, 2123, 49)], 1.34, m['mint'], p, 6)
  seam('DeckJoint' + k, [cover(s, x, 1166, 0.97) for x in run(0, 546, 38)], 1.16, m['mint'], p, 6)
  for j, x in enumerate((233, 432, 511)):
    seam('LockCatch' + k + str(j), [cover(s, x, 1188, v) for v in (-4, 3)], 5, m['tray'], p)
    seam('LockHead' + k + str(j), [cover(s, x, 1188, v) for v in (2.8, 4.6)], 3.9, m['nut'], p)


def outlet(s, k, p, m):
  x0, z0 = 349, 1681
  # Clockwise when seen from the road. Specify the triangular heat
  # shield independently of the round pipe and the rectangular deck cut.
  shield = [
    (495, 1671),
    (471, 1581),
    (317, 1419),
    (269, 1395),
    (248, 1424),
    (224, 1563),
    (182, 1818),
    (198, 1915),
    (241, 1956),
    (449, 1845),
    (480, 1818),
    (498, 1727),
  ]
  edge = []
  for (x, z), (x1, z1) in zip(shield, shield[1:] + shield[:1]):
    edge.extend(outer((x, z), (x1, z1), t) for t in run(0, 1, 6)[:-1])
  angles = [atan2(z0 - z, (x - x0) * 2) for x, z in edge]
  # Include the exact corners to avoid pinholes at the join.
  corners = [(B, C), (A, C), (A, D), (B, D)]
  for x, z in corners:
    angle = atan2(z0 - z, (x - x0) * 2)
    start = angles[0]
    if angle < start:
      angle += tau
    for i, a in enumerate(angles):
      if a < start:
        a += tau
      if a > angle:
        b = angles[i - 1]
        if b < start:
          b += tau
        edge.insert(i, outer(edge[i - 1], edge[i], (angle - b) / (a - b)))
        angles.insert(i, angle)
        break
  boundary = []
  for t in angles:
    dx, dz = cos(t), -2 * sin(t)
    scale = min(((B if dx > 0 else A) - x0) / dx, ((D if dz > 0 else C) - z0) / dz)
    boundary.append((x0 + dx * scale, z0 + dz * scale))
  ring = [cover(s, x, z, 2.8) for x, z in edge]
  skin(
    'OutletPaint' + k,
    [[cover(s, *outer(a, b, f)) for a, b in zip(edge, boundary)] for f in run(0, 1, 12)],
    m['coat'],
    p,
    flip=s > 0,
    wrap=True,
  )
  seam('PanelLip' + k, [*ring, ring[0]], 2.72, m['nut'], p, 7)
  for j, (x, z) in enumerate(shield):
    x, z = outer((x, z), (x0, z0), 0.083)
    seam(
      'ShieldFastener' + k + str(j), [cover(s, x, z, h) for h in (1.1, 7.2)], 3.86, m['dark'], p, 7
    )

  def tube(t, r, d):
    # Local frame of the tip. Angle the axis upward and outboard.
    across, up = cos(t) * r, sin(t) * r
    return (
      s * (x0 + 0.987 * across - 0.086 * up + 0.14 * d),
      486 + 0.851 * up + 0.524 * d,
      z0 - 0.164 * across - 0.517 * up + 0.84 * d,
    )

  # Dress the panel into the throat. Form a depression immediately aft
  # of the pipe so the lip remains visible in a low chase view.
  path = []
  for f in run(0, 1, 21):
    row = []
    for t, (x, z) in zip(angles, edge):
      a = tube(t, 67, -13)
      ax, ay, az = a
      x1, z1 = outer((s * ax, az), (x, z), f)
      _, h, _ = cover(s, x1, z1, 2.8)
      y = h + (ay - cover(s, s * ax, az, 2.8)[1]) * ease(1, 0, f)
      y -= 28 * (1 - 0.46 * sin(t)) * sin(pi * f) * (1 - f)
      row.append((s * x1, y, z1))
    path.append(row)
  skin('HeatShield' + k, path, m['exhaust'], p, wrap=True, both=True)
  for j, (a, b, mat) in enumerate(((67, 54, 'void'), (54, 51, 'straw'))):
    skin(
      'ThroatRing' + k + str(j),
      [[tube(t, r, -13) for t in angles] for r in (a, b)],
      m[mat],
      p,
      both=True,
      wrap=True,
    )
  theta = run(0, tau, 60)[:-1]
  for i, (section, mat) in enumerate(
    (
      (((-223, 45), (-99, 47), (-14, 49), (3, 49), (8, 48)), 'straw'),
      (((8, 48), (11, 46), (11, 43), (7, 42)), 'nut'),
      (((7, 42), (-23, 42), (-84, 40), (-151, 36)), 'well'),
      (((-151, 36), (-154, 0.5)), 'void'),
    )
  ):
    skin(
      'Outlet' + k + str(i),
      [[tube(t, r, d) for t in theta] for d, r in section],
      m[mat],
      p,
      wrap=True,
      both=True,
    )


def bonnet(waist, m):
  p = mount('EngineCase', parent=waist)
  for s, k in pair():
    engine_cover(s, k, p, m)
    outlet(s, k, p, m)
