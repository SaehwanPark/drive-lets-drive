"""Prismatic rectangular lamps and small oblique hexagons."""

from math import cos, pi, sin

from kit import block, mesh, mount, rail, sheet

from .bonnet import point
from .chin import skin
from .metal import SIDES, ease, mix, profile, steps


def position(sign, u, t, d=0):
  # Bend the outer position lamp back onto the wing.
  ex = profile(
    u, [(0, 0.314), (0.21, 0.429), (0.57, 0.606), (0.775, 0.717), (0.93, 0.784), (1, 0.802)]
  )
  x = ex + 0.042 * t * (1 - u) ** 2
  h = 0.719 + 0.012 * ease(u / 0.491) + 0.015 * ease(u / 0.704) - 0.013 * ease((u - 0.9) / 0.1)
  y = mix(0.554 + 0.017 * u, h, t)
  z = -2.095 + 0.064 * u**1.94 + 0.228 * ease((u - 0.68) / 0.38) - 0.004 * sin(t * pi)
  # The corner lens follows the front guard and returns over it.
  return (
    sign * (x - 0.91 * d * ease((u - 0.656) / 0.34)),
    y,
    z + d * (1 - 0.67 * ease((u - 0.656) / 0.34)),
  )


def aperture(node, m, s, key):
  for t, name in ((0, 'Under'), (1, 'Over')):
    rows = []
    for u in steps(0, 1, 47):
      p = position(s, u, t)
      if t:
        e = point(s * mix(0.506, 1, min(1, u / 0.73)), max(0, u - 0.73) * 0.755)
      else:
        e = skin(s * (0.306 + 0.646 * u), 0.547)
      rows.append(
        [tuple(mix(x, y, j) for x, y in zip(p, e)) for j in [0, 0.041, 0.12, 0.7, 0.95, 1]]
      )
    sheet(name + ' surround' + key, rows, m['coat'], node, flip=(s < 0) == bool(t))
  block(
    'Shell black' + key, (s * 0.628, 0.631, -1.858), (0.21, 0.19, 0.126), m['crush'], node, 0.044
  )
  sheet(
    'Outside corner' + key,
    [[position(s, 1, t, d) for d in (0, 0.018, 0.091)] for t in steps(0, 1, 16)],
    m['deep'],
    node,
    flip=s < 0,
  )
  for c, (a, b) in enumerate(((0.0, 0.666), (0.677, 1.0))):
    name = key + str(c)
    lon = steps(a, b, 27)
    lat = steps(0, 1, 13)
    for j, u in enumerate([a, b]):
      rail(
        'Head seal' + name + str(j),
        [position(s, u, t, -0.002) for t in lat],
        0.005,
        m['cord'],
        node,
        steps=6,
      )
    for j, t in enumerate([0, 1]):
      rail(
        'Head flange' + name + str(j),
        [position(s, u, t, -0.001) for u in lon],
        0.005,
        m['cord'],
        node,
        steps=6,
      )
    sheet(
      'Lens' + name,
      [[position(s, u, t, -0.005) for u in lon] for t in lat],
      m['clear'],
      node,
      flip=s > 0,
    )
    sheet(
      'Bowl' + name,
      [
        [position(s, u, t, 0.019 + sin((u - a) / (b - a) * pi) * 0.026 * sin(pi * t)) for u in lon]
        for t in lat
      ],
      m['steel'],
      node,
      flip=s > 0,
    )
    for j, t in enumerate([0, 1]):
      sheet(
        'Reflector edge' + name + str(j),
        [[position(s, u, t, d) for u in lon] for d in [0, 0.013, 0.043]],
        m['foil'],
        node,
        flip=(s < 0) == bool(j),
      )
    for j, u in enumerate(steps(a + 0.014, b - 0.014, 19 if not c else 15)):
      sheet(
        'Groove' + name + '_' + str(j),
        [
          [
            position(s, q, t, h)
            for q, h in [(u, -0.0004), (u + 0.002, -0.0011), (u + 0.004, -0.0002)]
          ]
          for t in [0.035, 0.22, 0.49, 0.82, 0.966]
        ],
        m['smoked' if j % 3 else 'file'],
        node,
        flip=s > 0,
      )
    for j, h in enumerate([0.115, 0.158, 0.21, 0.306, 0.357, 0.621, 0.668, 0.771, 0.819, 0.882]):
      rail(
        'Cut rib' + name + str(j),
        [position(s, u, h, 0.004) for u in lon],
        0.00185,
        m['steel'],
        node,
        steps=5,
      )

  for j, (w, c, r) in enumerate(
    ((0.21, 0.491, 0.167), (0.504, 0.518, 0.164), (0.831, 0.53, 0.142))
  ):
    optic = 'Parabola' + key + str(j)
    rows = []
    for f, deep in [
      (0.1, 0.033),
      (0.3, 0.038),
      (0.56, 0.03),
      (0.91, 0.012),
      (1, 0.008),
      (1.08, 0.011),
    ]:
      rows.append(
        [
          position(
            s,
            w + r * f * cos(a) * (1 + 0.27 * abs(sin(a))),
            c + 0.373 * f * sin(a) * (1 + 0.27 * abs(cos(a))),
            deep,
          )
          for a in steps(0, 2 * pi, 32)[:-1]
        ]
      )
    sheet(optic, rows, m['reflector2' if j < 2 else 'iron'], node, flip=s < 0, wrap=True)
    rail('Focal ring' + optic, rows[-2] + rows[-2][:1], 0.002, m['steel'], node)
    centre = position(s, w, c, 0.013)
    points = [
      position(s, w + 0.052 * cos(a), c + 0.111 * sin(a), 0.018) for a in steps(0, 2 * pi, 22)[:-1]
    ]
    vertices = [(0, 0, 0)] + [tuple(x - y for x, y in zip(pt, centre)) for pt in points]
    faces = [(0, 1 + i, 1 + (i + 1) % len(points))[::(-s)] for i in range(len(points))]
    mesh(
      'Head_' + key if not j else 'Additional' + optic,
      vertices,
      faces,
      m['head'],
      node,
      center=centre,
    )
  rail(
    'Corner cut' + key, [position(s, 0.681, t) for t in steps(0, 1, 13)], 0.004, m['vinyl'], node
  )


def grille(node, m):
  core = mount('Hexagons', parent=node)

  def p(x, t, d=0):
    return (x, 0.562 + 0.142 * t, -2.109 + 0.015 * (x / 0.31) ** 2 + d)

  for side, key in SIDES:
    sheet(
      'Pillar' + key,
      [
        [
          p(side * (0.259 + 0.061 * t + h), t, d)
          for h, d in [
            (-0.009, 0.039),
            (-0.004, 0.008),
            (0, 0),
            (0.007, -0.002),
            (0.014, -0.001),
            (0.021, 0.004),
            (0.044, 0.012),
            (0.05, 0.036),
          ]
        ]
        for t in steps(0, 1, 10)
      ],
      m['coat'],
      core,
      flip=side > 0,
    )
    sheet(
      'Outer cheeks' + key,
      [[p(side * (0.297 + 0.046 * t), t, 0.016), position(side, 0, t)] for t in steps(0, 1, 12)],
      m['sill'],
      core,
      flip=side > 0,
    )
  sheet(
    'Header',
    [[p(u, 1, 0.001), p(u, 1.04, 0.006), point(u / 0.692, 0)] for u in steps(-0.36, 0.36, 48)],
    m['coat'],
    core,
    flip=False,
  )
  sheet(
    'Bridge',
    [
      [
        skin(x, 0.541),
        p(x, -0.029, 0.003),
        p(x, 0, -0.001),
        p(x, 0.032, 0),
        p(x, 0.084, 0.008),
        p(x, 0.088, 0.033),
      ]
      for x in steps(-0.322, 0.322, 32)
    ],
    m['coat'],
    core,
  )
  block('Inset', (0, 0.634, -2.035), (0.702, 0.185, 0.061), m['pit'], core, 0.023)
  for row in range(5):
    y = 0.581 + 0.026 * row
    stop = 0.233 + row * 0.012
    for j, x in enumerate(steps(-0.293 + (row % 2) * 0.023, 0.293 + (row % 2) * 0.023, 13)):
      if abs(x) > stop:
        continue
      rail(
        'Cell' + str(row) + '_' + str(j),
        [
          p(x + 0.025 * cos(a), (y + 0.015 * sin(a) - 0.562) / 0.142, 0.033)
          for a in steps(0, 2 * pi, 6)
        ],
        0.00185,
        m['dark'],
        core,
        steps=5,
      )
  # The real oval carries a trademark. Use a recessed, unlettered enamel.
  block('Seal', (0, 0.638, -2.096), (0.081, 0.044, 0.011), m['black'], core, 0.005)
  rail(
    'Keyline',
    [(0.037 * cos(a), 0.638 + 0.018 * sin(a), -2.104) for a in steps(0, 2 * pi, 28)],
    0.0016,
    m['steel'],
    core,
    steps=6,
  )
  block('Red pin', (0, 0.638, -2.102), (0.046, 0.013, 0.005), m['scar'], core, 0.002)
  for s, k in SIDES:
    aperture(node, m, s, k)
