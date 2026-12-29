"""Three real mouths below the ellipses, against the B6 photo."""

from math import sqrt

from kit import block, mesh, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .flank import FRONT, elevation
from .tub import welded

nose = stations(
  [
    # height / inset from foremost point
    (0.169, 0.074),
    (0.19, 0.041),
    (0.207, 0.027),
    (0.22, 0.022),
    (0.229, 0.025),
    (0.245, 0.037),
    (0.293, 0.042),
    (0.365, 0.024),
    (0.412, 0.002),
    (0.445, 0),
    (0.485, 0.003),
    (0.51, 0.009),
  ]
)


def face(u, y):
  # Plan radius tightens around each outside corner before the fender.
  W = elevation(1, FRONT, y)[0]
  v = abs(u)
  bow = 0.185 * v * v + 0.13 * v**4 + 0.274 * v**7 + 0.411 * (1 - sqrt(max(0, 1 - v**8)))
  return u * W, y, mix(-2.18 + nose(y)[0], FRONT, bow)


def lip(u, v, j):
  if not j:
    return (0.387 - 0.029 * v) * u, 0.294 + 0.058 * v
  x = 0.666 * j + (0.22 + 0.009 * v) * u - 0.002 * j * v
  y = 0.327 + 0.096 * v - 0.005 * u * j + 0.011 * max(-v, 0) * u * j
  return x, y


def mouth(p, m, j, key):
  start, end = (-0.424, 0.424) if not j else ((0.424, 1) if j > 0 else (-1, -0.424))
  corners = []
  # Use a rounded rectangular hole surrounded by a continuous patch
  # of the painted face, then roll the lip back into the duct.
  for t in samples(-1, 1, 20)[:-1]:
    corners.append((1, t))
  for t in samples(-1, 1, 20)[:-1]:
    corners.append((-t, 1))
  for t in samples(-1, 1, 20)[:-1]:
    corners.append((-1, -t))
  for t in samples(-1, 1, 20)[:-1]:
    corners.append((t, -1))
  border = [(mix(start, end, (a + 1) / 2), mix(0.169, 0.51, (b + 1) / 2)) for a, b in corners]

  def arc(a, b):
    power = 4.5 if j else 7
    R = (abs(a) ** power + abs(b) ** power) ** (1 / power)
    return a / R, b / R

  ring = [arc(a, b) for a, b in corners]
  lining = [lip(a, b, j) for a, b in ring]

  def rolled(a, b, dz):
    u, y = lip(a, b, j)
    x, y, z = face(u, y)
    return (x, y, z + dz)

  paint = []
  for t in samples(0, 0.85, 14):
    paint.append([face(*blend(a, b, t)) for a, b in zip(border, lining, strict=True)])
  paint.extend(
    [
      [rolled(a * (1 + d), b * (1 + f), z) for a, b in ring]
      for d, f, z in [
        (0.022, 0.065, 0.0005),
        (0.008, 0.024, 0.0015),
        (0, 0, 0.004),
        (-0.012, -0.017, 0.012),
        (-0.018, -0.023, 0.027),
      ]
    ]
  )
  outside = sheet('Apron' + key, paint, m['coat'], p, wrap=True, flip=True)
  inner = [
    (
      (0.514 * j + 0.145 * a if j else 0.281 * a),
      (0.336 + 0.078 * b if j else 0.294 + 0.042 * b),
      -1.811 if j else -1.957,
    )
    for a, b in ring
  ]
  sheet(
    'Flue' + key,
    [paint[-1], [blend(a, b, 0.16) for a, b in zip(paint[-1], inner, strict=True)], inner],
    m['groove'],
    p,
    wrap=True,
    flip=True,
  )
  block(
    'Radiator' + key,
    (0.511 * j, 0.327 if j else 0.295, -1.797 if j else -1.949),
    (0.324, 0.192, 0.02) if j else (0.59, 0.117, 0.015),
    m['liner'],
    p,
    0.004,
  )
  if not j:
    return outside
  for n, y in enumerate((0.293, 0.358)):
    blade = []
    for a, v in enumerate(samples(0, 1, 23)):
      c = mix(0.442 - 0.022 * n, 0.864 + 0.018 * n, v)
      x, _, z = face(j * c, y)
      edge = 0.008 + 0.01 * smooth(v * 7)
      blade.append(
        [
          (x, y + 0.005 * f - 0.007 * smooth(1 - v * 3) - 0.004 * v, z + edge + 0.058 + 0.073 * w)
          for w, f in oval(16, 0.72)
        ]
      )
    closed('Strake' + key + str(n), blade, m['groove'], p)
  for i in range(2):
    block(
      'Vane' + key + str(i),
      (j * (0.495 + 0.123 * i), 0.331, -1.881),
      (0.014, 0.202, 0.151),
      m['groove'],
      p,
      0.004,
      angles=(0, j * 0.106, 0),
    )
  rows = []
  polys = []
  for i in range(21):
    y = 0.251 + 0.0076 * i
    z = -1.818
    idx = len(rows)
    rows.extend(
      [
        (j * 0.361, y, z),
        (j * 0.664, y, z),
        (j * 0.664, y + 0.0019, z - 0.002),
        (j * 0.361, y + 0.0019, z - 0.002),
      ]
    )
    polys.append(tuple(range(idx, idx + 4))[::(-j)])
  mesh('Fins' + key, rows, polys, m['trim'], p)
  return outside


def chin(p, m):
  skins = [mouth(p, m, 0, 'Centre')]
  for s, k in ((-1, 'L'), (1, 'R')):
    skins.append(mouth(p, m, s, k))
    end = []
    for u in samples(0, 1, 48):
      x, y, z = face(u * s, 0.169)
      end.append(
        [
          (x, y, z),
          (x, 0.158, z + 0.019),
          (x, 0.148, z + 0.048),
          (x * 0.985, 0.143, z + 0.109),
          (x * 0.915, 0.151, mix(-1.753, -1.713, u)),
        ]
      )
    sheet('Skid' + k, end, m['groove'], p, flip=s < 0)
    strip = []
    for v in samples(0, 1, 39):
      x, y, z = face(s * v * 0.814, 0.211)
      h = 0.012 - 0.009 * smooth((v - 0.81) / 0.19)
      strip.append([(x, y - 0.008 + h * a, z - 0.008 + 0.014 * b) for a, b in oval(16, 0.501)])
    closed('AirLip' + k, strip, m['seat'], p)
  welded('RadiatorMask', skins, m['coat'], p)
