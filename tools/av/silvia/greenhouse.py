"""Compound screen and backlight, inset sunroof, hardtop door glass."""

from math import pi, sin

from kit import rail, sheet
from profiles import blend, clamp, closed, mix, oval, samples, stations

from .press import line
from .stamp import base, skin


def roof(t, q, depth=0):
  span = sin(q * pi)
  x = (0.611 + 0.023 * span + 0.007 * q) * t
  z = mix(-0.156 + 0.086 * t * t, 0.672 - 0.059 * t * t, q)
  y = 1.298648780487805 - 0.029 * (2 * q - 1) ** 2 - 0.041 * abs(t) ** 3.94
  return x, y - depth, z


def glass(back, t, k):
  p = skin(back, base(back, t), t)
  q = roof(t, 1 if back else 0)
  x, y, z = blend(p, q, k)
  arch = 4 * k * (1 - k)
  return x + t * 0.024 * arch, y + (0.023 if back else 0.031) * arch, z


def screens(body, trim, m, back):
  name = 'Backlight' if back else 'ShieldGlass'
  ts = samples(-1, 1, 52)
  outer = (
    stations([(0, 0.792), (0.14, 0.86), (0.611, 0.906), (0.926, 0.89), (1, 0.834)])
    if back
    else stations([(0, 0.93), (0.109, 0.961), (0.787, 0.965), (0.916, 0.958), (1, 0.919)])
  )
  sheet(
    name,
    [[glass(back, t * outer(v)[0], v) for t in ts] for v in samples(0, 1, 32)],
    m['smoked' if back else 'wind'],
    body,
    flip=not back,
  )
  for j, span in enumerate([(0, 0.048), (0.951, 1)]):
    rows = [[glass(back, t * outer(k)[0], k) for t in ts] for k in samples(*span, 3)]
    sheet(f'Frit{name}{j}', rows, m['gloss'], body, flip=not back)
    rail(f'Seal{name}{j}', [glass(back, t, j) for t in ts], 0.006, m['seal'], body)
  for s, a in [(-1, 'L'), (1, 'R')]:
    vs = samples(0, 1, 32)
    bar = [[glass(back, s * v, k) for v in samples(outer(k)[0], 1, 6)] for k in vs]
    sheet('OuterPillar' + name + a, bar, m['coat'], body, flip=(s > 0) != back)
    rail('Strip' + name + a, [row[0] for row in bar], 0.006, m['gloss'], body)
    rail('Drip' + name + a, [row[-1] for row in bar], 0.0045, m['coat'], body)
    if not back:
      closed(
        'PillarCap' + a,
        [
          [(s * (x + u * w), y + v * h, z) for u, v in oval(24, 0.484)]
          for x, y, z, w, h in [
            (0.594, 1.186, -0.109, 0.013, 0.016),
            (0.587, 1.203, -0.073, 0.029, 0.021),
            (0.592, 1.214, -0.038, 0.031, 0.019),
            (0.596, 1.222, 0.025, 0.029, 0.015),
          ]
        ],
        m['side'],
        trim,
      )
    padding = []
    for row in bar:
      x, y, z = row[0]
      bx, by, bz = row[-1]
      padding.append(
        [
          (x, y, z),
          (x - s * 0.004, y - 0.016, z + (-0.025 if back else 0.023)),
          (x + s * 0.008, y - 0.033, z + (-0.034 if back else 0.037)),
          (bx + s * 0.019, by - 0.043, bz + (-0.035 if back else 0.042)),
          (bx, by, bz),
        ]
      )
    sheet('InnerPillar' + name + a, padding, m['side'], trim, flip=(s > 0) == back)
  if back:
    for k, q in enumerate(samples(0.19, 0.803, 10)):
      rail(
        'Demist' + str(k),
        [glass(True, t, q) for t in samples(-0.831, 0.831, 33)],
        0.00055,
        m['oxide'],
        body,
        steps=5,
      )
    rail(
      'RearSweep',
      [glass(True, t, 0.177) for t in samples(-0.739, 0.123, 27)],
      0.009,
      m['gasket'],
      body,
    )
    rail(
      'RearLink',
      [
        glass(True, t, k)
        for t, k in [(0.224, 0.046), (0.135, 0.117), (-0.131, 0.171), (-0.277, 0.183)]
      ],
      0.013,
      m['trim'],
      body,
    )
  else:
    for i, t in enumerate([-0.443, 0.385]):
      rail(
        'WiperBlade' + str(i),
        [glass(False, q, 0.066 + 0.026 * (q - t)) for q in samples(t - 0.428, t + 0.355, 31)],
        0.008,
        m['seal'],
        body,
      )
      rail(
        'WiperArm' + str(i),
        [
          glass(False, u, k)
          for u, k in [
            (t + 0.313, 0.028),
            (t + 0.239, 0.045),
            (t + 0.041, 0.072),
            (t - 0.026, 0.069),
          ]
        ],
        0.011,
        m['trim'],
        body,
      )


def lid(body, trim, m):
  def cut(t, v, h=0):
    return roof(0.704 * t, 0.45 + 0.329 * v, h)

  # Equal numbers of samples on the front, rear and side boundaries.
  outside = []
  inside = []
  for axis in range(4):
    for u in samples(-1, 1, 24)[:-1]:
      x, v = [(1, u), (-u, 1), (-1, -u), (u, -1)][axis]
      outside.append((x, 0.5 + 0.5 * v))
      r = (abs(x) ** 12 + abs(v) ** 12) ** (-1 / 12)
      inside.append((0.704 * x * r, 0.45 + 0.329 * v * r))

  def shell(depth):
    return [
      [roof(*blend(a, b, k), depth) for a, b in zip(outside, inside, strict=True)]
      for k in samples(0, 1, 11)
    ]

  sheet('Crown', shell(0), m['coat'], body, wrap=True, flip=True)
  sheet('Headlining', shell(0.012), m['side'], trim, wrap=True)
  seam = [roof(x, y, 0.002) for x, y in inside]
  rail('SunSeal', seam + seam[:1], 0.006, m['seal'], body)
  inner = [roof(x, y, 0.011) for x, y in inside]
  rail('SunShoe', inner + inner[:1], 0.007, m['hide'], trim)
  sheet(
    'Sunroof',
    [
      [roof(*blend((0, 0.5), (x, y), u)) for x, y in inside]
      for u in [1, 0.913, 0.831, 0.712, 0.608, 0.503, 0.405, 0.314, 0.215, 0.105, 0.031, 0.005]
    ],
    m['smoked'],
    body,
    flip=True,
    wrap=True,
  )
  sheet(
    'PerimeterScreen',
    [[roof(*blend((0, 0.5), (x, y), u), 0.002) for x, y in inside] for u in [1, 0.961, 0.928]],
    m['gloss'],
    body,
    flip=True,
    wrap=True,
  )
  for s, a in [(-1, 'L'), (1, 'R')]:
    rail('Gutter' + a, [roof(s * 0.979, u) for u in samples(0, 1, 32)], 0.005, m['seal'], body)
    rail('GutterRoll' + a, [roof(s, u) for u in samples(0, 1, 32)], 0.006, m['coat'], body)


def station(z, s):
  if z < -0.07:
    return glass(False, s, (z + 0.705) / 0.635)
  if z > 0.613:
    return glass(True, s, (1.496 - z) / 0.883)
  return roof(s, (z + 0.07) / 0.683)


def point(s, z, v, d=0):
  p = station(z, s)
  y, w, _, _ = line(z)
  x, h, _ = blend((s * (w - 0.079), y, z), p, v)
  return x + s * (d + 0.022 * 4 * v * (1 - v)), h, z


def jamb(s, z, y, d=0):
  low = line(z)[0]
  upper = station(z, s)[1]
  return point(s, z, clamp((y - low) / (upper - low)), d)


def side(body, trim, door, s, a, m):
  # Percentage of height between sill and roof rail at each glass station.
  light = stations(
    [
      (-0.645, 0.142, 0.166),
      (-0.554, 0.068, 0.56),
      (-0.288, 0.044, 0.764),
      (-0.038, 0.043, 0.855),
      (0.13, 0.049, 0.912),
      (0.358, 0.048, 0.916),
      (0.542, 0.049, 0.912),
      (0.594, 0.049, 0.887),
      (0.672, 0.052, 0.852),
      (0.829, 0.064, 0.683),
      (0.973, 0.095, 0.58),
      (1.061, 0.147, 0.493),
      (1.099, 0.297, 0.322),
    ]
  )
  zs = sorted(
    {
      round(k, 7)
      for k in [
        -0.703,
        -0.685,
        -0.659,
        *samples(-0.645, 0.594, 49),
        *samples(0.594, 1.099, 26),
        1.119,
        1.169,
        1.324,
        1.426,
        1.494,
      ]
    }
  )

  def roll(z):
    f, b = light(z)
    return [point(s, z, f), point(s, z, b)]

  # The short end strips are solid. Long glass is mounted to the hinge,
  # the rear light and B-post stay attached to the quarter pressing.
  front = [z for z in zs if z < -0.645] + [-0.645]
  back = [1.099] + [z for z in zs if z > 1.099]
  mid = [z for z in zs if -0.645 <= z <= 1.099]
  for title, station_list, lo, hi in [
    ('Foot', front, 0, 1),
    ('LowerRail', mid, 0, None),
    ('UpperRail', mid, None, 1),
    ('Sail', back, 0, 1),
  ]:
    grid = []
    for z in station_list:
      f, b = light(z)
      grid.append(
        [
          point(s, z, v)
          for v in samples(lo if lo is not None else b, hi if hi is not None else f, 9)
        ]
      )
    sheet(title + a, grid, m['coat'], body, flip=s < 0)
    sheet(
      'Interior' + title + a,
      [[(x - s * 0.018, y - 0.009, z) for x, y, z in row] for row in grid],
      m['side'],
      trim,
      flip=s > 0,
    )
  for name, x0, x1, parent, key in [
    ('Frameless', -0.645, 0.591, door, 'wind'),
    ('Post', 0.591, 0.669, body, 'gloss'),
    ('QuarterLight', 0.669, 1.099, body, 'smoked'),
  ]:
    coords = [x0] + [z for z in mid if x0 < z < x1] + [x1]
    grid = [[point(s, z, v) for v in samples(*light(z), 16)] for z in coords]
    sheet(name + a, grid, m[key], parent, flip=s < 0)
    for k, end in enumerate([grid[0], grid[-1]]):
      rail(f'{name}Edge{a}{k}', end, 0.0048, m['seal'], parent)
    if name == 'Post':
      sheet(
        'PostPad' + a,
        [[(x - s * 0.031, y - 0.009, z) for x, y, z in row] for row in grid],
        m['side'],
        trim,
        flip=s > 0,
      )
      rail('VerticalSeal' + a, grid[1], 0.015, m['seal'], body)
    if name == 'QuarterLight':
      for j in [0, 1]:
        rail(f'QuarterMask{a}{j}', [row[-j] for row in grid], 0.017, m['gloss'], body)
  for k in [0, 1]:
    path = [roll(z)[k] for z in mid]
    rail(f'Aperture{a}{k}', path, 0.009, m['gasket'], body)
    rail(
      f'Flock{a}{k}', [(x - s * 0.015, y - 0.009, z) for x, y, z in path], 0.015, m['hide'], trim
    )
  path = [point(s, z, 0) for z in samples(-0.691, 0.59, 39)]
  rail('Scraper' + a, path, 0.006, m['seal'], door)


def build(body, trim, doors, m):
  lid(body, trim, m)
  for back in [False, True]:
    screens(body, trim, m, back)
  for a, s in [('L', -1), ('R', 1)]:
    side(body, trim, doors[a], s, a, m)
