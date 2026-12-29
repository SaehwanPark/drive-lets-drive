"""B3, B42, S32. Two open screens below the blank plates and ribbed corners."""

from math import cos, pi, sin, sqrt

from kit import mount, rail, sheet
from profiles import mix, samples, smooth, stations

from .boot import divider
from .press import front, radius, width

# Unwrap the long side of the bumper from the centre to the wheel.
strip = stations(
  [
    (0, 0, -2.160),
    (0.032, 0.032, -2.15985),
    (0.435, 0.435, -2.144),
    (0.674, 0.673, -2.116),
    (0.744, 0.742, -2.103),
    (0.797, 0.794, -2.085),
    (0.846, 0.836, -2.056),
    (0.892, 0.863, -2.021),
    (0.929, 0.873, -1.985),
    (0.968, 0.875, -1.947),
    (1.08, 0.883, -1.835),
    (1.146, 0.887, -1.769),
  ]
)
profile = stations(
  [
    (0.161, 0.033),
    (0.17, 0.028),
    (0.182, 0.02),
    (0.218, 0.016),
    (0.283, 0.012),
    (0.341, 0.008),
    (0.462, 0),
    (0.483, 0.002),
    (0.493, 0.006),
    (0.509, 0.023),
  ]
)


def limit(y):
  return front - (sqrt(radius**2 - (y - 0.33) ** 2) if y >= 0.33 else radius + (0.33 - y) / 6.8)


last = 1.309


def fascia(q, y, d=0):
  a = abs(q)
  s = -1 if q < 0 else 1
  turn = pi / 2 * smooth((a - 0.718) / 0.23)
  inward = profile(y)[0] + d
  x, z = strip(a)
  if a > 1.146:
    t = (a - 1.146) / (last - 1.146)
    z = mix(z, limit(y), t)
    x = mix(x, width(y, z), t)
    inward = d + profile(y)[0] * (1 - t)
  x -= sin(turn) * inward
  z += cos(turn) * inward
  # The forward registration panel sits down into the bumper.
  w = 0.321 + 0.257 * (y - 0.314)
  if a < w and 0.315 < y < 0.449:
    u = smooth((w - a) / 0.017) * smooth((y - 0.315) / 0.014) * smooth((0.449 - y) / 0.013)
    z += u * 0.015
  return (s * x, y, z)


def rounded(left, right, lo, hi, r, n, turns=8):
  ring = []
  corners = [
    (right - r, lo + r, -1),
    (right - r, hi - r, 0),
    (left + r, hi - r, 1),
    (left + r, lo + r, 2),
  ]
  for i, (a, b, k) in enumerate(corners):
    start, end = pi * k / 2, pi * (1 + k) / 2
    for t in samples(start, end, turns)[:-1]:
      ring.append((a + r * cos(t), b + r * sin(t)))
    x, y, _ = corners[(i + 1) % 4]
    for t in samples(0, 1, 8 if i % 2 == 0 else n)[:-1]:
      ring.append((mix(a, x, t) + r * cos(end), mix(b, y, t) + r * sin(end)))
  return ring


def cut(c, m, name, extent, opening, r, n):
  # Match the four bounding edges, then radius the corners only at the
  # opening. Replace the near-zero corner vertices at the outside by a
  # tiny rounded return to avoid coplanar triangles at the ring joint.
  def outline(data, curl, d):
    return [fascia(q, y, d) for q, y in rounded(*data, curl, n)]

  rows = [outline(extent, 0.00038, 0)]
  l, h, b, t = opening
  for v, d in ((0.007, 0), (0.003, 0.0008), (0, 0.0035), (-0.0015, 0.01), (-0.002, 0.025)):
    rows.append(outline((l - v, h + v, b - v, t + v), r + v, d))
  sheet(name, rows, m['coat'], c, flip=True, wrap=True)
  rail(name + 'Seal', [*rows[-1], rows[-1][0]], 0.0024, m['gasket'], c, steps=7)


def field(parent, m, name, a, b, lo, hi, n, k=4, d=0, tint='coat'):
  sheet(
    name,
    [[fascia(q, y, d) for q in samples(a, b, n)] for y in samples(lo, hi, k)],
    m[tint],
    parent,
    flip=True,
  )


def honeycomb(parent, m, i, lo, hi):
  name = 'Cool' + str(i)
  bounds = (-0.669, 0.669, lo, hi)
  left, right = -0.641, 0.641
  bottom, top = lo + 0.0085, hi - 0.0085
  cut(parent, m, name, bounds, (left, right, bottom, top), 0.0125, 60)
  walls = []
  for depth, e in ((0.024, -0.002), (0.037, 0), (0.059, 0.002)):
    walls.append(
      [
        fascia(q, y, depth)
        for q, y in rounded(left - e, right + e, bottom - e, top + e, 0.0125 + e, 60)
      ]
    )
  sheet('Throat' + name, walls, m['liner'], parent, flip=True, wrap=True)
  field(
    parent,
    m,
    'Back' + name,
    left - 0.006,
    right + 0.006,
    bottom - 0.006,
    top + 0.006,
    60,
    2,
    0.058,
    'liner',
  )
  screen = []
  for s in (1, -1):
    for j in range(-31, 32):
      q = j * 0.0199
      screen.append([(q + s * (y - (lo + hi) / 2) * 0.65, y) for y in (bottom, top)])
  from kit import mesh

  v, f = [], []
  for line in screen:
    k = len(v)
    for q, y in line:
      v.extend([fascia(q + offset, y, 0.039) for offset in (-0.00096, 0.00096)])
    f.append((k, k + 2, k + 3, k + 1))
  mesh('Woven' + name, v, f, m['trim'], parent)


def rim(q):
  u = abs(q)
  x, y, z = fascia(q, 0.509)
  s = -1 if q < 0 else 1
  if u < 0.976:
    tx = u * 0.851 / 0.976
    _, tz = divider(tx)
  else:
    tz = mix(-1.956, limit(0.534), (u - 0.976) / (last - 0.976))
    tx = width(0.534, tz)
  return [
    (x, y, z),
    (mix(x, s * tx, 0.18), 0.517, mix(z, tz, 0.18)),
    (mix(x, s * tx, 0.64), 0.524, mix(z, tz, 0.64)),
    (s * tx, 0.526, tz),
  ]


def cover(c, m):
  for n, a, b in (('L', -last, -0.669), ('R', 0.669, last)):
    field(c, m, 'Outer' + n, a, b, 0.198, 0.307, 41, 7)
  field(c, m, 'Rocker', -last, last, 0.168, 0.198, 144, 4)
  field(c, m, 'LowRoll', -last, last, 0.161, 0.168, 144, 2, 0, 'seal')
  field(c, m, 'UnderBand', -last, last, 0.307, 0.327, 144, 4)
  field(c, m, 'OverBand', -last, last, 0.491, 0.509, 144, 4)
  sheet('ChinRadius', [rim(q) for q in samples(-last, last, 160)], m['coat'], c, flip=False)
  rail(
    'Isolator',
    [(x, 0.531, z) for x, y, z in (rim(q)[-1] for q in samples(-last, last, 160))],
    0.0086,
    m['gasket'],
    c,
  )
  field(c, m, 'Panel', -0.449, 0.449, 0.327, 0.491, 94, 20)
  for i, (lo, hi) in enumerate(((0.198, 0.251), (0.251, 0.307))):
    honeycomb(c, m, i, lo, hi)
  for a, b, k in ((-last, -1.182, 'L'), (1.182, last, 'R')):
    field(c, m, 'Cheek' + k, a, b, 0.327, 0.491, 18, 10)
  for i, q in enumerate((-0.142, 0.142, 0.393)):
    _, y, _ = fascia(q, 0.393)
    r = 0.031 if i == 2 else 0.0051
    rail(
      'Cap' + str(i),
      [fascia(q + r * cos(b), y + r * sin(b), -0.00031) for b in samples(0, 2 * pi, 36)],
      0.00145,
      m['rotor' if i == 2 else 'lug'],
      c,
      steps=7,
    )
  for s, k in ((-1, 'L'), (1, 'R')):
    markers(c, m, s, k)


def markers(c, m, s, k):
  # The inboard piece is the ribbed RS filler, with two visible black
  # fasteners. Only the wraparound orange section flashes.
  a, b = 0.482, 1.119
  split = 0.734
  lo, hi = 0.347, 0.466
  cut(
    c,
    m,
    'Recess' + k,
    (0.449 if s > 0 else -1.182, 1.182 if s > 0 else -0.449, 0.327, 0.491),
    (a if s > 0 else -b, b if s > 0 else -a, lo, hi),
    0.033,
    44,
  )
  origin = fascia(0.837 * s, 0.401, 0.016)
  signal = mount('Signal_F' + k, origin, c)
  for index, (left, right, tint, lens) in enumerate(
    ((a, split, 'optic', 'tea'), (split, b, 'signal', 'orange'))
  ):
    layers = []

    def face(q, v, d):
      r = 0.033
      top = min(q - a, b - q)
      fillet = r - sqrt(max(0, r * r - max(0, r - top) ** 2))
      y = mix(lo + fillet, hi - fillet, v)
      p = fascia(s * q, y, d - 0.0031 * sin(v * pi))
      return tuple(x - y0 for x, y0 in zip(p, origin))

    for depth in (0.023, 0.009):
      layers.append(
        [[face(q, v, depth) for q in samples(left, right, 46)] for v in samples(0, 1, 11)]
      )
    tag = ('FauxFog' if index == 0 else 'Turn') + k
    sheet(tag, layers[0], m[tint], signal, flip=s > 0)
    sheet('Cover' + tag, layers[1], m[lens], signal, flip=s > 0)
    verts, faces = [], []
    for q in samples(left + 0.004, right - 0.004, 35 if not index else 58):
      i = len(verts)
      for j, v in enumerate(samples(0.012, 0.988, 6)):
        for dx, d in ((-0.00182, 0.0085), (0, 0.007), (0.00182, 0.0086)):
          verts.append(face(q + dx, v, d))
        if j:
          for f in range(2):
            h = i + 3 * (j - 1) + f
            patch = (h, h + 1, h + 4, h + 3)
            faces.append(patch[::-1] if s > 0 else patch)
    from kit import mesh

    mesh('Ribs' + tag, verts, faces, m['amber' if index else 'brass'], signal)
    if index:
      for j, v in enumerate((0.122, 0.249, 0.377, 0.5, 0.623, 0.751, 0.878)):
        rail(
          'Amber' + str(j) + k,
          [face(q, v, 0.0068) for q in samples(left + 0.007, right - 0.007, 35)],
          0.0014,
          m['amber'],
          signal,
          steps=6,
        )
  for j, q in enumerate((0.516, 0.709, 1.081)):
    rail('Pin' + str(j) + k, [face(q, 0.486, d) for d in (0.007, 0.001)], 0.007, m['lug'], signal)
    rail(
      'Mark' + str(j) + k,
      [face(q + v, 0.486, 0.00078) for v in (-0.0041, 0.0041)],
      0.0012,
      m['lip'],
      signal,
      steps=6,
    )
