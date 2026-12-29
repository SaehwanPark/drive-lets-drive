"""Three-part rear valance, recessed licence shelf and relieved right apron."""

from math import sqrt

from kit import block, lathe, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .press import radius, rear, width
from .rubies import central, contour, span, stop

low = 0.286
last = 1.112
via = span + stop

# Height fraction, projection behind glass, lateral bulge.
roll = stations(
  [
    (0, 0.018, -0.02),
    (0.053, 0.024, -0.013),
    (0.208, 0.041, -0.004),
    (0.456, 0.068, 0.005),
    (0.571, 0.0778, 0.009),
    (0.621, 0.081, 0.011),
    (0.673, 0.080, 0.012),
    (0.77, 0.071, 0.011),
    (0.879, 0.052, 0.008),
    (0.932, 0.034, 0.006),
    (0.985, 0.012, 0.003),
    (1, 0.002, 0.001),
  ]
)


def rim(y):
  return rear + (sqrt(radius**2 - (y - 0.33) ** 2) if y >= 0.33 else radius + (0.33 - y) / 6.8)


def lip(q):
  z = abs(q)
  r = max(-1, min(1, (q - 0.601) / 0.099))
  return low - 0.063 * smooth((z - 0.593) / 0.473) + 0.072 * (1 - r * r) ** 0.677


def wrap(q, v):
  a = abs(q)
  s = -1 if q < 0 else 1
  y = mix(lip(q), 0.549, v)
  bow, rise = roll(v)
  if a <= span:
    x, _, z = central(a / span, 0, 0)
  else:
    x, _, z = contour(min(stop, a - span), 0, 1, 0)
  f = smooth((a - 0.585) / 0.347)
  z += (
    bow
    + 0.027151
    * smooth((v - 0.351) / 0.265)
    * (1 - smooth((v - 0.907) / 0.093))
    * (1 - smooth((a - 0.3) / 0.33))
  ) * (1 - 0.831 * f)
  x += rise * smooth((a - 0.352) / 0.459)
  if a > via:
    t = (a - via) / (last - via)
    z = mix(z, rim(y), t)
    x = mix(x, width(y, z), t)
  # Blend the tangent at the end of the corner lens into the wheel return.
  # The cover is pressed continuously here, unlike the dark joint above.
  if a > via - 0.116:
    r = (a - via + 0.116) / 0.116
    b = smooth((r - 0.03) / 1.28)
    x = mix(x, width(y, z) + (rise + 0.003) * (1 - smooth((a - via) / (last - via))), b)
  return s * x, y, z


def apron(c, m, k, s):
  qs = samples(0.455, 0.49, 5)[:-1] + samples(0.49, 0.71, 54)[:-1] + samples(0.71, last, 75)
  grid = [[wrap(q * s, v) for q in qs] for v in samples(0, 1, 36)]
  sheet('Valance' + k, grid, m['coat'], c, flip=s < 0)
  seam = [wrap(0.523 * s, v) for v in samples(0, 1, 38)]
  rail('Overrider' + k, seam, 0.00238, m['seal'], c, steps=7)
  rail('RearGap' + k, grid[-1], 0.0031, m['gasket'], c, steps=7)
  sheet(
    'BumperReturn' + k,
    [grid[0], [(x - s * 0.013, y - 0.002, z - 0.026) for x, y, z in grid[0]]],
    m['coat'],
    c,
    flip=s > 0,
  )
  if s > 0:
    rail(
      'PipeRelief',
      [(x, y + 0.007, z + 0.0025) for x, y, z in [wrap(q, 0) for q in samples(0.505, 0.695, 42)]],
      0.0032,
      m['coat'],
      c,
    )
  shoe = []
  for f in samples(0, 1, 13):
    row = []
    for q in qs:
      x, y, z = wrap(s * q, 0)
      t = smooth((q - 0.677) / 0.31)
      y -= f * (0.054 + 0.008 * t)
      z -= 0.009 + 0.094 * f
      x -= s * (0.008 + 0.036 * f) * t
      r = smooth((q - via) / (last - via))
      z = mix(z, rim(y), r)
      x = mix(x, s * width(y, z), r)
      row.append((x, y, z))
    shoe.append(row)
  sheet('Apron' + k, shoe, m['seal'], c, flip=s > 0)
  # Fold the lower return forward, leaving a cut for the right heat can.
  section = []
  for f in samples(0, 1, 7):
    row = []
    for i, q in enumerate(qs):
      x, y, z = shoe[-1][i]
      r = smooth((q - 0.615) / 0.351)
      retreat = 0.139 * (1 - r) + 0.008 * r
      row.append((x - s * (0.013 + 0.196 * r) * f, y + 0.035 * f, z - retreat * f))
    section.append(row)
  sheet('ApronReturn' + k, section, m['port'], c, flip=s > 0)


def panel(u, v):
  return wrap(0.455 * u, v * 0.5 + 0.5)


def inset(u, v, f):
  # Rounded slot with sloping short sides. Transition into a flat, upright
  # plate mount, not a decal on the rounded bumper.
  a = u * (1 - 0.5 * abs(v) ** 10) ** 0.1
  b = v * (1 - 0.5 * abs(u) ** 10) ** 0.1
  w = 0.374 + 0.018 * b
  x = a * w
  y = 0.415 + 0.100 * b
  x0, y0, z = wrap(x, (y - low) / (0.549 - low))
  backz = 2.068 - 0.039 * (abs(a) ** 4)
  return blend((x0, y0, z), (x - 0.015 * a, y - 0.009 * b, backz), f)


def pocket(c, m):
  long = samples(-1, 1, 43)[:-1]
  short = samples(-1, 1, 36)[:-1]
  ring = (
    [(u, -1) for u in long]
    + [(1, v) for v in short]
    + [(-u, 1) for u in long]
    + [(-1, -v) for v in short]
  )
  rows = [[blend(inset(u, v, 0), panel(u, v), f) for u, v in ring] for f in samples(0, 1, 18)]
  sheet('CentreCover', rows, m['coat'], c, wrap=True, flip=True)
  sheet(
    'Cove',
    [[inset(u, v, f) for u, v in ring] for f in (0.0, 0.055, 0.12, 0.88, 0.952, 1)],
    m['coat'],
    c,
    wrap=True,
  )
  sheet(
    'PlateShelf',
    [[inset(u, v, 1) for u in samples(-1, 1, 43)] for v in samples(-1, 1, 36)],
    m['coat'],
    c,
  )
  rail('LightGap', [panel(u, 1) for u in samples(-1, 1, 54)], 0.0025, m['gasket'], c)
  sheet(
    'BottomEdge',
    [
      [panel(u, -1) for u in samples(-1, 1, 54)],
      [(0.455 * u, 0.281, panel(u, -1)[2] - 0.022) for u in samples(-1, 1, 54)],
    ],
    m['coat'],
    c,
  )
  sheet(
    'Skirt',
    [
      [
        (0.455 * u, 0.286 - f * 0.054, panel(u, -1)[2] - 0.009 - f * 0.094)
        for u in samples(-1, 1, 52)
      ]
      for f in samples(0, 1, 11)
    ],
    m['seal'],
    c,
    flip=True,
  )
  block('Registration', (0, 0.415, 2.074), (0.389, 0.152, 0.014), m['port'], c, 0.0061)
  for k, s in [('L', -1), ('R', 1)]:
    closed(
      'Bezel' + k,
      [
        [(s * x, y + 0.039 * v, z + 0.017 * u) for u, v in oval(26, 0.876)]
        for x, y, z in ((0.349, 0.446, 2.062), (0.356, 0.448, 2.068), (0.371, 0.449, 2.071))
      ],
      m['gasket'],
      c,
    )
    block(
      'PlateLight' + k, (s * 0.348, 0.449, 2.062), (0.01, 0.046, 0.023), m['reflector'], c, 0.0043
    )
    lathe(
      'LampScrew' + k,
      [(0.001, 0.002), (0.004, 0.002), (0.004, 0.004), (-0.003, 0.004)],
      m['foil'],
      c,
      center=(s * 0.361, 0.424, 2.082),
      axis=2,
      steps=12,
    )
  lathe(
    'BlindPlug',
    [(0, 0.022), (0.002, 0.022), (0.002, 0.024), (0, 0.024)],
    m['oxide'],
    c,
    axis=2,
    center=(0.295, 0.42, 2.057),
    steps=36,
  )


def cover(c, m):
  pocket(c, m)
  for k, s in [('L', -1), ('R', 1)]:
    apron(c, m, k, s)
