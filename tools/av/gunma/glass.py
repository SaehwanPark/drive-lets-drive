"""A low belt line, framed door glass and the steep C-post into the notch."""

from math import pi, sin

from kit import rail, sheet
from profiles import blend, closed, mix, oval, samples, stations

from .bonnet import COWL, stamp
from .side import datum

PEAK = 1.5216164835164836
TOPA = -0.113
TOPC = 0.911
TRUNK = 1.712
# The two ends roll before they meet the glass.
loft = stations(
  [
    (TOPA, 1.456, 0.687),
    (-0.038, 1.491, 0.69),
    (0.115, 1.517, 0.687),
    (0.32, PEAK, 0.683),
    (0.492, 1.517, 0.677),
    (0.687, 1.499, 0.664),
    (0.863, 1.461, 0.65),
    (TOPC, 1.44, 0.642),
  ]
)


def roof(t, z, d=0):
  y, w = loft(z)
  return w * t, y - 0.013 * t * t - 0.044 * t**8 - d, z


def screen(front, t, u):
  z = TOPA if front else TOPC
  upper = roof(0.962 * t, z)
  a = (
    (0.764 * t, stamp(0.764 * t, COWL), COWL + 0.032 * t * t)
    if front
    else (0.704 * t, 1.024 - 0.016 * t * t, TRUNK - 0.096 * t * t)
  )
  x, y, z = blend(a, upper, u)
  ease = sin(pi * u)
  return (
    x + 0.019 * t * ease,
    y + ease * (0.037 if front else 0.026),
    z + ease * (0.019 if not front else -0.018),
  )


def edge(s, u, front):
  return screen(front, s, u)


def arch(s, z, t):
  return roof(s * t, z)


def panes(sight, trim, m):
  # One crown with two close roof gutters and a swept inner headliner.
  sheet(
    'RoofOuter',
    [[roof(t, z) for t in samples(-1, 1, 72)] for z in samples(TOPA, TOPC, 42)],
    m['coat'],
    sight,
    flip=True,
  )
  sheet(
    'FeltRoof',
    [[roof(t, z, 0.016) for t in samples(-1, 1, 60)] for z in samples(TOPA, TOPC, 40)],
    m['liner'],
    trim,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    rail(
      'Channel' + key,
      [roof(s * 0.892, z) for z in samples(TOPA, TOPC, 44)],
      0.006,
      m['gasket'],
      sight,
    )
    rail(
      'Hem' + key, [roof(s * 0.934, z) for z in samples(TOPA, TOPC, 44)], 0.0044, m['coat'], sight
    )
  for front, tag in ((True, 'Screen'), (False, 'Backlight')):
    for blockname, start, end, matter in [
      ('Lower', 0, 0.056 if front else 0.123, 'gloss'),
      ('Pane', 0.056 if front else 0.123, 0.942, 'windshield' if front else 'smoked'),
      ('BlackBand', 0.942, 1, 'gloss'),
    ]:
      sheet(
        tag + blockname,
        [[screen(front, t, v) for t in samples(-1, 1, 43)] for v in samples(start, end, 17)],
        m[matter],
        sight,
        flip=front,
      )
    for upper in [0, 1]:
      rail(
        tag + 'Edge' + str(upper),
        [screen(front, t, upper) for t in samples(-1, 1, 48)],
        0.009,
        m['seal'],
        sight,
      )
    for s, key in ((-1, 'L'), (1, 'R')):
      sheet(
        tag + 'Black' + key,
        [
          [screen(front, s * mix(0.946, 1, t), v) for t in samples(0, 1, 4)]
          for v in samples(0, 1, 28)
        ],
        m['black'],
        sight,
        flip=(s > 0) == front,
      )
      rail(
        tag + 'Bond' + key,
        [screen(front, s, v) for v in samples(0, 1, 32)],
        0.012,
        m['gloss'],
        sight,
      )
  # At the base of the windshield the plastic plenum closes the swept corners.
  sheet(
    'Tray',
    [
      [
        blend((0.764 * t, stamp(0.764 * t, COWL) - 0.002, COWL - 0.001), screen(True, t, 0.031), v)
        for t in samples(-1, 1, 43)
      ]
      for v in samples(0, 1, 5)
    ],
    m['seal'],
    sight,
    flip=True,
  )
  for j, (x, h, length) in enumerate([(-0.312, 0.07, 0.42), (0.413, 0.082, 0.475)]):
    rail(
      'Blade' + str(j),
      [screen(True, x + length * t, h + 0.012 * t * t) for t in samples(-1, 1, 22)],
      0.007,
      m['seal'],
      sight,
    )
    rail(
      'Strut' + str(j),
      [
        screen(True, x + 0.29, 0.018),
        screen(True, x + 0.194, h + 0.009),
        screen(True, x, h + 0.009),
      ],
      0.005,
      m['seal'],
      sight,
    )
  for i, h in enumerate(samples(0.172, 0.84, 12)):
    rail(
      'Copper' + str(i),
      [screen(False, t, h) for t in samples(-0.906, 0.906, 32)],
      0.00043,
      m['oxide'],
      sight,
      steps=5,
    )
  # Shark-fin mounted well back, below the crown of the steel roof.
  closed(
    'Aerial',
    [
      [(r * u, y, z + 0.071 * v) for u, v in oval(18, 0.76)]
      for y, z, r in [(1.418, 0.883, 0.028), (1.449, 0.886, 0.029), (1.472, 0.914, 0.023)]
    ]
    + [[(0.008 * u, 1.517, 0.976 + 0.025 * v) for u, v in oval(18, 0.76)]],
    m['coat'],
    sight,
  )


def start(u):
  # The top rolls into the cant rail, stopping forward of the B pillar.
  return -0.754 + 0.748 * u - 0.021 * sin(pi * u) - 0.034 * sin(pi * u) ** 2


quarter = stations(
  [
    (0, 1.388),
    (0.121, 1.412),
    (0.268, 1.432),
    (0.322, 1.421),
    (0.442, 1.355),
    (0.554, 1.287),
    (0.72, 1.135),
    (0.887, 0.975),
    (1, 0.867),
  ]
)


def finish(u):
  return quarter(u)[0]


def post(u):
  return 0.315 + 0.105 * u


def side(s, z, u, inset=0):
  b, w, _ = datum(z)
  top = max(TOPA, min(TOPC, z))
  x, y, _ = roof(1, top)
  return s * (mix(w, x, u) + 0.022 * sin(u * pi) - inset), mix(b, y, u), z


def pillars(sight, trim, m, s, key):
  for front, tag, limit in [(True, 'A', start), (False, 'C', finish)]:
    # Vary the C-post sweep independently of the openable door.
    def cross(u, v, s=s, limit=limit, front=front):
      a = screen(front, s, u if front else u - 0.184 * sin(pi * u))
      b = side(s, limit(u), u)
      x, y, z = blend(a, b, v)
      return (
        x + s * (0.009 if front else 0.029) * sin(pi * v) * sin(pi * u),
        y + 0.008 * sin(pi * v) * sin(pi * u),
        z,
      )

    row = [[cross(u, t) for t in samples(0, 1, 9)] for u in samples(0, 1, 41)]
    sheet('Stile' + tag + key, row, m['coat'], sight, flip=(s > 0) == front)
    sheet(
      'PostPad' + tag + key,
      [[(x - s * 0.017, y - 0.011, z) for x, y, z in points] for points in row],
      m['liner'],
      trim,
      flip=(s < 0) == front,
    )
    rail('Lintel' + tag + key, [points[-1] for points in row], 0.011, m['coat'], sight)
    rail(
      'Inside' + tag + key,
      [(points[-1][0] - s * 0.032, points[-1][1] - 0.014, points[-1][2]) for points in row],
      0.016,
      m['liner'],
      trim,
    )
    rail(
      'InsideGlass' + tag + key,
      [(points[0][0] - s * 0.009, points[0][1] - 0.01, points[0][2]) for points in row],
      0.014,
      m['seal'],
      trim,
    )
    # Cap the sliver between the shoulder, the outer corner of the
    # windscreen and the rounded top of the door.
    z0 = COWL if front else TRUNK
    for end, j in ((0, 'Hip'), (1, 'Brow')):
      z1 = limit(end)

      def inner(t, z0=z0, z1=z1, front=front, end=end, s=s):
        z = mix(z0 if end == 0 else (TOPA if front else TOPC), z1, t)
        if end:
          return roof(s, z)
        return s * datum(z)[1], datum(z)[0], z

      band = []
      for t in samples(0, 0.999, 21):
        band.append([blend(cross(end, t), inner(t), q) for q in (0, 0.55, 1)])
      sheet(tag + j + key, band, m['coat'], sight, flip=front == (s > 0))
  for name, front, base in [('Front', True, start), ('Rear', False, post)]:
    lower = base
    upper = post if front else finish

    def run(tag, v0, v1, f, g, mat, parent, c=0, s=s, key=key, name=name):
      pts = []
      for u in samples(v0, v1, 22):
        pts.append([side(s, z, u, c) for z in samples(f(u), g(u), 32)])
      sheet(tag + name + key, pts, m[mat], parent, flip=(s > 0) ^ (c > 0.012))

    run('Rail', 0.924, 1, lower, upper, 'coat', sight)
    run('Lining', 0.914, 1, lower, upper, 'liner', trim, 0.018)
    rail(
      'WeatherStrip' + name + key,
      [side(s, z, 0.92) for z in samples(lower(0.92), upper(0.92), 26)],
      0.009,
      m['seal'],
      sight,
    )
  sheet(
    'FixedB' + key,
    [
      [side(s, post(u) + x, u, 0.027) for x in (-0.043, -0.026, 0.032, 0.074)]
      for u in samples(0, 1, 15)
    ],
    m['seal'],
    trim,
    flip=s < 0,
  )


def sideglass(frame, sight, m, s, key):
  for name, p, f, g, mat in [
    ('Front', frame, start, post, 'windshield'),
    ('Rear', sight, post, finish, 'smoked'),
  ]:

    def strip(label, v0, v1, left, right, kind, offset=0, p=p, name=name):
      pts = []
      for u in samples(v0, v1, 21):
        pts.append([side(s, z, u, offset) for z in samples(left(u), right(u), 25)])
      sheet(label + name + key, pts, m[kind], p, flip=s > 0)

    strip('Window', 0.035, 0.89, f, g, mat, 0.003)
    strip('BlackTop', 0.884, 0.928, f, g, 'gloss')
    strip('BlackSill', 0, 0.048, f, g, 'gasket')
    strip('PillarLeft', 0.023, 0.894, f, lambda u, f=f: f(u) + 0.042, 'gloss')
    strip('PillarRight', 0.023, 0.894, lambda u, g=g: g(u) - 0.051, g, 'gloss')
    rail(
      'Weather' + name + key,
      [side(s, z, 0.014) for z in samples(f(0.014), g(0.014), 45)],
      0.006,
      m['gasket'],
      p,
    )
    for i, edge1 in enumerate((f, g)):
      rail(
        'Piping' + name + key + str(i),
        [side(s, edge1(u), u, 0.008) for u in samples(0, 0.922, 21)],
        0.008,
        m['seal'],
        p,
      )
    if name == 'Rear':

      def bar(u):
        return 1.071 + 0.051 * u

      strip('Fixed', 0.019, 0.754, bar, lambda u: bar(u) + 0.018, 'black')
      rail(
        'CornerGlass' + key,
        [side(s, bar(u), u, 0.006) for u in samples(0, 0.722, 15)],
        0.007,
        m['seal'],
        p,
      )
    else:
      strip(
        'Triangle', 0.032, 0.249, lambda u: start(u) + 0.018, lambda u: -0.541 + 0.006 * u, 'black'
      )
