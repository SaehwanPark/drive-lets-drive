"""Glass, rain channels and the Mk7's wide aft pillar.
The curved belt is common to four leaves. Only the front passenger leaf
opens. The small fixed light at the end of each rear door is glazed separately.
"""

from math import pi, sin

from kit import block, mount, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .chin import bonnet
from .pressing import OZ, TAIL, skin

START, END = -0.058, 1.544
# Top ordinate at the centre, radius fall to the gutter, half-width.
arch = stations(
  [
    (START, 1.445, 0.045, 0.663),
    (0.075, 1.473, 0.044, 0.675),
    (0.242, 1.485, 0.042, 0.682),
    (0.543, 1.4873326923076922, 0.043, 0.682),
    (1.08, 1.479, 0.046, 0.678),
    (1.385, 1.464, 0.048, 0.663),
    (END, 1.444, 0.051, 0.652),
  ]
)


def crown(u, z, inside=0):
  h, drop, w = arch(z)
  az = abs(u)
  return (
    w * u,
    h - drop * (0.48 * az**2 + 0.32 * az**4 + 0.2 * az**12) - inside,
    z
    - 0.093 * (1 - u * u) * smooth((0.192 - z) / 0.25)
    + 0.042 * (1 - u * u) * smooth((z - 1.25) / 0.294),
  )


def a(v):
  return mix(OZ, START, v) - 0.083 * sin(v * pi)


def b(v):
  return mix(0.259, 0.32, v)


def c(v):
  return mix(1.265, 1.144, v) + 0.045 * sin(v * pi) - 0.041 * smooth((v - 0.805) / 0.12)


def d(v):
  return mix(TAIL, END, v) + 0.024 * sin(v * pi)


def edge(s, z, v, depth=0):
  w0, y0, _ = skin(s, z, 0.947)
  w1, y1, _ = crown(s, z)
  curve = 0.024 * sin(v * pi)
  rise = 0.017 * sin(v * pi) * smooth((0.32 - z) / 0.974)
  return (mix(w0, w1, v) + s * (curve - depth), mix(y0, y1, v) + rise, z)


def screen(s, u, v, fore=True):
  x, y, z = edge(s, a(v) if fore else d(v), v)
  x1, y1, z1 = crown(s * u, START if fore else END)
  if fore:
    x0, y0, z0 = bonnet(s, u, 1)
    _, y2, z2 = bonnet(s, 1, 1)
  else:
    x0, y0, z0 = s * 0.768 * u, 1.007 + 0.012 * (1 - u * u), TAIL + 0.099 * (1 - u * u)
    y2, z2 = 1.007, TAIL
  top = crown(s, START if fore else END)
  return (
    x * u + mix(x0 - s * u * (0.829 if fore else 0.768), x1 - top[0] * u, v),
    y + mix(y0 - y2, y1 - top[1], v) + 0.016 * sin(v * pi) * (1 - u * u),
    z + mix(z0 - z2, z1 - top[2], v) + (-0.018 if fore else 0.016) * sin(v * pi) * (1 - u * u),
  )


def skylights(coach, cabin, trim, origin, m):
  p = mount('Turret', parent=coach)
  stations_z = sorted(set(samples(START, END, 34) + [0.242, 0.543, 1.08, 1.385]))
  sheet(
    'Roof', [[crown(u, z) for u in samples(-1, 1, 40)] for z in stations_z], m['coat'], p, flip=True
  )
  sheet(
    'Fleece',
    [[crown(u, z, 0.014 + 0.026 * abs(u) ** 7) for u in samples(-1, 1, 26)] for z in stations_z],
    m['fabric'],
    trim,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    rail('Rain' + key, [crown(s * 0.935, z, 0.001) for z in stations_z], 0.005, m['gasket'], p)
    rail('Gutter' + key, [crown(s * 0.949, z, 0.001) for z in stations_z], 0.0057, m['coat'], p)
    for fore, kind, tint in [(True, 'Screen', 'wind'), (False, 'RearLite', 'quarter')]:
      front = fore == (s > 0)
      levels = samples(0, 1, 25)
      sheet(
        kind + key,
        [
          [screen(s, u, v, fore) for u in samples(0, 0.945 if fore else 0.88, 24)]
          for v in samples(0.052 if fore else 0.072, 0.951 if fore else 0.9, 24)
        ],
        m[tint],
        p,
        flip=front,
      )
      for j, (edge0, edge1) in enumerate(
        ((0, 0.052 if fore else 0.072), (0.951 if fore else 0.90, 1))
      ):
        sheet(
          f'Frit{kind}{j}{key}',
          [
            [screen(s, u, v, fore) for u in samples(0, 0.945 if fore else 0.88, 24)]
            for v in samples(edge0, edge1, 3)
          ],
          m['gloss'],
          p,
          flip=front,
        )
      sheet(
        'Spandrel' + kind + key,
        [[screen(s, u, v, fore) for u in samples(0.945 if fore else 0.88, 1, 4)] for v in levels],
        m['gloss'],
        p,
        flip=front,
      )
      rail(
        'Profile' + kind + key, [screen(s, 0.993, v, fore) for v in levels], 0.0085, m['seal'], p
      )
      rail(
        'TopSeal' + kind + key,
        [screen(s, u, 0.997, fore) for u in samples(0, 1, 25)],
        0.007,
        m['seal'],
        p,
      )
    rail('AEdge' + key, [edge(s, a(v), v) for v in samples(0, 1, 31)], 0.012, m['coat'], p)
    rail('WindowLower' + key, [edge(s, d(v), v) for v in samples(0, 1, 20)], 0.013, m['gloss'], p)
  for i, v in enumerate(samples(0.129, 0.878, 14)):
    rail(
      f'Heat{i}',
      [screen(-1 if u < 0 else 1, abs(u), v, False) for u in samples(-0.891, 0.891, 38)],
      0.00068,
      m['pipe'],
      p,
      steps=5,
    )
  for s, key in ((-1, 'L'), (1, 'R')):

    def wipe(t, s=s):
      u = s * (0.841 - 0.788 * t)
      return screen(-1 if u < 0 else 1, abs(u), 0.034 + 0.017 * t)

    anchor = screen(s, 0.785, 0.022)
    path = [(x, y + 0.007, z - 0.008) for x, y, z in [wipe(t) for t in samples(0, 1, 19)]]
    rail('Blade' + key, path, 0.007, m['gasket'], p)
    rail('Link' + key, [anchor, blend(anchor, path[8], 0.56), path[8]], 0.008, m['black'], p)
  wing(p, m)


def wing(p, m):
  closed(
    'RoofEdge',
    [
      [
        (
          u * (0.652 - 0.014 * t),
          1.43 - 0.047 * abs(u) ** 3 - 0.013 * t + v * (0.022 - 0.012 * t),
          1.541 + 0.187 * t + 0.043 * (1 - u * u),
        )
        for t, v in (
          (0, -1),
          (0.016, 1),
          (0.13, 1.17),
          (0.71, 1.19),
          (0.964, 1.07),
          (1, 0.67),
          (0.996, -0.63),
          (0.87, -1.33),
          (0.434, -1.14),
          (0.049, -1),
        )
      ]
      for u in samples(-1, 1, 31)
    ],
    m['coat'],
    p,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    closed(
      'SpoilerEnd' + key,
      [
        [
          (
            s * (0.637 + 0.03 * u + 0.031 * t),
            1.39 - 0.07 * t + 0.034 * v * (1 - 0.75 * t),
            1.547 + t * 0.171,
          )
          for u, v in oval(20, 0.493)
        ]
        for t in (0, 0.14, 0.5, 0.963, 1)
      ],
      m['gloss'],
      p,
    )
  block('ThirdSocket', (0, 1.399, 1.738), (0.512, 0.032, 0.049), m['gasket'], p, 0.009)
  block('HighStop', (0, 1.404, 1.764), (0.478, 0.016, 0.01), m['stop'], p, 0.004)
  base = screen(1, 0, 0.074, False)
  x, y, z = base
  block('GateMotor', (x, y, z + 0.006), (0.052, 0.039, 0.047), m['seal'], p, 0.014)
  path = [
    (x, y, z + 0.023)
    for x, y, z in [screen(-1, u, 0.121 + 0.013 * u, False) for u in samples(0.02, 0.685, 14)]
  ]
  rail('GateWiper', path, 0.008, m['gasket'], p)
  rail('GateArm', [(0, base[1], base[2] + 0.027), path[1], path[6]], 0.012, m['seal'], p)
  block(
    'PivotCap', (0, base[1] + 0.012, base[2] + 0.031), (0.163, 0.038, 0.033), m['black'], p, 0.013
  )


def glazing(s, key, frame, coach, trim, m):
  wing = mount('Glazing' + key, parent=coach)

  def sweep(name, parent, low, high, lead, trail, finish, depth=0, inside=False, count=18):
    sheet(
      name + key,
      [
        [edge(s, z, v, depth) for z in samples(lead(v), trail(v), count)]
        for v in samples(low, high, 31)
      ],
      m[finish],
      parent,
      flip=(s > 0) != inside,
    )

  def lead(v):
    return a(v) + 0.077 + 0.097 * (1 - smooth(v / 0.229)) + 0.091 * smooth((v - 0.747) / 0.149)

  def rear(v):
    return c(v) - 0.045

  def fixed(v):
    return 0.961 + 0.061 * v

  for parent, tag, f, g in (
    (frame, 'Front', lead, lambda v: b(v) - 0.054),
    (wing, 'Back', lambda v: b(v) + 0.048, rear),
  ):
    for v, band in ((0.037, 'Base'), (0.878, 'Top')):
      rail(
        tag + band + key, [edge(s, z, v) for z in samples(f(v), g(v), 31)], 0.009, m['seal'], parent
      )
    sweep(tag + 'Glass', parent, 0.035, 0.886, f, g, 'wind' if tag == 'Front' else 'quarter', 0.004)
    sweep(tag + 'WindowLower', parent, 0, 0.041, f, g, 'gasket')
    sweep(tag + 'WindowUpper', parent, 0.878, 0.924, f, g, 'gasket')
    sweep(tag + 'Lintel', parent, 0.919, 1, f, g, 'coat')
    sweep(tag + 'Return', parent, 0.89, 1, f, g, 'liner', 0.034, True)
    rail(
      'Belt' + tag + key,
      [edge(s, z, 0.01) for z in samples(f(0.01), g(0.01), 25)],
      0.007,
      m['gloss'],
      parent,
    )
    for j, curve in enumerate((f, g)):
      rail(
        f'Vertical{tag}{j}{key}',
        [edge(s, curve(v), v) for v in samples(0.028, 0.907, 27)],
        0.011,
        m['seal'],
        parent,
      )
  sweep(
    'Division',
    wing,
    0.036,
    0.882,
    lambda v: fixed(v) - 0.012,
    lambda v: fixed(v) + 0.012,
    'ebony',
    -0.001,
    count=3,
  )
  rail(
    'DivisionTrim' + key,
    [edge(s, fixed(v), v, -0.002) for v in samples(0.037, 0.878, 26)],
    0.006,
    m['trim'],
    wing,
  )
  sweep(
    'PianoFront', frame, 0, 0.923, lambda v: b(v) - 0.056, lambda v: b(v) - 0.002, 'gloss', count=4
  )
  sweep('PianoAft', wing, 0, 0.923, lambda v: b(v) + 0.002, lambda v: b(v) + 0.05, 'gloss', count=4)
  sweep('TopPillar', wing, 0.92, 1, lambda v: b(v) - 0.06, lambda v: b(v) + 0.051, 'coat', count=6)
  rail(
    'DoorPost' + key, [edge(s, b(v), v) for v in samples(0, 0.989, 20)], 0.0031, m['gasket'], wing
  )
  sweep(
    'Stanchion',
    wing,
    0,
    1,
    lambda v: b(v) - 0.058,
    lambda v: b(v) + 0.061,
    'liner',
    0.055,
    True,
    count=5,
  )
  sweep('Forward', wing, 0, 1, a, lambda v: a(v) + 0.051, 'coat', count=5)
  sweep('ForwardBlack', frame, 0, 0.883, lambda v: a(v) + 0.049, lead, 'gloss', count=5)
  sweep('FrontCantrail', frame, 0.881, 1, lambda v: a(v) + 0.05, lead, 'coat', count=5)
  sweep('ForwardCloth', wing, 0, 1, a, lambda v: a(v) + 0.084, 'fabric', 0.04, True, count=6)
  rail(
    'WindTrim' + key,
    [edge(s, a(v) + 0.012, v, 0.04) for v in samples(0, 1, 24)],
    0.029,
    m['seat'],
    trim,
  )
  rail(
    'ShutA' + key, [edge(s, a(v) + 0.049, v) for v in samples(0, 1, 27)], 0.0037, m['seal'], frame
  )
  sweep('Finish', wing, 0, 0.899, rear, c, 'gloss', count=5)
  sweep('FinishCap', wing, 0.894, 1, rear, c, 'coat', count=5)
  sweep('AftPillar', wing, 0, 1, c, d, 'coat', count=18)
  sweep('Lining', wing, 0, 1, rear, d, 'fabric', 0.042, True)
  rail('ShutC' + key, [edge(s, c(v), v) for v in samples(0, 0.961, 26)], 0.0033, m['seal'], wing)
  rail(
    'RearReveal' + key,
    [edge(s, d(v) - 0.04, v) for v in samples(0, 0.965, 28)],
    0.004,
    m['gasket'],
    wing,
  )
  # Top seam stays on the rail above both door frames.
  rail(
    'Channel' + key,
    [edge(s, z, 0.973) for z in samples(a(0.973) + 0.055, c(0.973), 51)],
    0.004,
    m['seal'],
    wing,
  )
  if s > 0:
    uv = oval(52, 0.43)
    rail(
      'FuelDoor',
      [skin(s, 1.437 + 0.112 * u, 0.853 + 0.054 * v, -0.0008) for u, v in uv + uv[:1]],
      0.0019,
      m['seal'],
      coach,
    )
