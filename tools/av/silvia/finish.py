"""Aero lip ducts, brackets, boot furniture and the three-leg wing."""

from math import cos, sin, tau

from kit import block, lathe, rail, sheet
from profiles import closed, oval, samples, smooth, stations
from stencil import Ink

from .lamps import form
from .stamp import at, skin, split


def liner(body, m, s, label, cx, cy, w, h, r):
  def point(a, b, depth):
    return at(False, s * (cx + a * (w - 0.112 * h * b if not cx else w)), cy + b * h, depth)

  contour = oval(56, r)

  def cavity(a, b):
    return [point(u * a, v * a, b) for u, v in contour]

  sheet(
    'Duct' + label,
    [cavity(0.995, -0.008), cavity(0.953, -0.031), cavity(0.842, -0.084), cavity(0.79, -0.099)],
    m['gasket'],
    body,
    wrap=True,
    flip=s < 0,
  )
  closed(
    'Screen' + label, [cavity(0.92, -0.104), cavity(0.92, -0.0995)], m['shield'], body, soft=False
  )
  if cx:
    for i, t in enumerate(samples(0.033, 0.676, 6)):
      rail(
        f'FogVein{label}{i}',
        [point(t - 0.097 * v, v, -0.081) for v in [-0.66, 0.15, 0.663]],
        0.003,
        m['coal'],
        body,
        steps=6,
      )
    for i, v in enumerate(samples(-0.644, 0.644, 6)):
      rail(
        f'FogGrid{label}{i}',
        [point(u, v, -0.084) for u in [0.112, 0.32, 0.666]],
        0.0023,
        m['seal'],
        body,
        steps=6,
      )


def fog(body, s, a, m):
  center = 0.637
  for label, key, shape in [
    ('Socket', 'seal', [(0.066, -0.086), (0.066, -0.047), (0.062, -0.042), (0.055, -0.042)]),
    ('Trim', 'ash', [(0.056, -0.044), (0.053, -0.038), (0.048, -0.037), (0.046, -0.04)]),
    (
      'Dish',
      'face',
      [(0.048, -0.04), (0.042, -0.052), (0.031, -0.058), (0.018, -0.062), (0.002, -0.064)],
    ),
    ('Shutter', 'lens', [(0.039, -0.053), (0.033, -0.049), (0.026, -0.051)]),
    ('Bulb', 'reflector', [(0.016, -0.057), (0.014, -0.048), (0.003, -0.047)]),
    ('Cover', 'clear', [(0.046, -0.04), (0.042, -0.036), (0.028, -0.032), (0.002, -0.03)]),
  ]:
    sheet(
      'Fog' + label + a,
      [
        [
          at(False, s * (center + r * cos(q)), 0.286 + r * sin(q), z)
          for q in [j * tau / 36 for j in range(36)]
        ]
        for r, z in shape
      ],
      m[key],
      body,
      wrap=True,
      flip=s > 0,
    )
  for i, t in enumerate(samples(-0.026, 0.026, 7)):
    rail(
      f'FogReed{a}{i}',
      [at(False, s * (center + t), y, -0.033) for y in [0.261, 0.284, 0.311]],
      0.0011,
      m['ash'],
      body,
      steps=5,
    )


def front(body, m):
  liner(body, m, 1, 'Centre', 0, 0.279, 0.43, 0.081, 0.242)
  for j, y in enumerate(samples(0.232, 0.33, 14)):
    rail(
      'CoreFin' + str(j),
      [at(False, x, y, -0.095) for x in samples(-0.369, 0.369, 19)],
      0.0019,
      m['trim'],
      body,
      steps=5,
    )
  block('Strut', (0, 0.273, -2.167), (0.013, 0.166, 0.053), m['dark'], body, 0.004)
  block('PlateMount', (0, 0.391, -2.231), (0.371, 0.068, 0.032), m['seal'], body, 0.009)
  block('NumberPlinth', (0, 0.388, -2.2458), (0.398, 0.081, 0.008), m['oxide'], body, 0.003)
  for a, s in [('L', -1), ('R', 1)]:
    liner(body, m, s, a, 0.685, 0.287, 0.137, 0.077, 0.635)
    fog(body, s, a, m)
    rail(
      'BonnetGap' + a,
      [
        split(False, s * 0.485),
        form(False, s, 0.492, 0.959, 0.013),
        form(False, s, 0.448, 0.926, 0.024),
      ],
      0.0047,
      m['gasket'],
      body,
    )
    block(
      'MountSlot' + a,
      (s * 0.112, 0.388, -2.2498),
      (0.072, 0.018, 0.0004),
      m['gasket'],
      body,
      0.00012,
    )
  # Inset emblem on the centre bevel.
  rail(
    'NoseInsignia',
    [
      skin(False, z, x)
      for x, z in [(0.018, -1.813), (-0.024, -1.859), (0.016, -1.847), (-0.018, -1.895)]
    ],
    0.005,
    m['dark'],
    body,
  )


def rear(body, m):
  rail(
    'BootLip',
    [at(True, x, 0.666, 0.002) for x in samples(-0.369, 0.369, 46)],
    0.0015,
    m['dark'],
    body,
  )
  for x, y, r, a in [(0, 0.788, 0.034, 'Shield'), (0.249, 0.773, 0.016, 'Lock')]:
    center = at(True, x, y, 0.004)
    lathe(
      'Trunk' + a,
      [(-0.008, r * 0.02), (-0.005, r), (0.003, r), (0.006, r * 0.84), (0.006, r * 0.01)],
      m['dark'],
      body,
      axis=2,
      center=center,
      steps=32,
    )
    lathe(
      'TrunkEdge' + a,
      [(0.004, r * 0.68), (0.004, r * 0.98), (0.007, r * 0.89), (0.007, r * 0.697)],
      m['shine'],
      body,
      axis=2,
      center=center,
      steps=32,
    )
  block('Escutcheon', (0, 0.792, 2.182), (0.088, 0.018, 0.014), m['ash'], body, 0.005)
  ink = Ink(2.179)
  ink.text('BROAD ST', 0, 0.731, 0.031, aspect=0.79, tracking=0.286, slope=0.64, weight=0.131)
  ink.line((-0.144, 0.708), (0.14, 0.708), 0.004)
  ink.apply('Script', m['dark'], body)
  block('RailPlate', (0, 0.414, 2.161), (0.379, 0.162, 0.015), m['shield'], body, 0.005)
  block('Registration', (0, 0.417, 2.18), (0.33, 0.165, 0.012), m['reflector'], body, 0.005)
  for s, a in [(-1, 'L'), (1, 'R')]:
    block(
      'CanopyLight' + a, (s * 0.122, 0.502, 2.176), (0.056, 0.011, 0.033), m['reverse'], body, 0.004
    )
    block('Carrier' + a, (s * 0.142, 0.424, 2.159), (0.018, 0.191, 0.014), m['rim'], body, 0.003)
  closed(
    'LowerApron',
    [
      [
        (x, y + u, z + v)
        for u, v in [(0.026, -0.06), (0.026, 0), (0.013, 0.019), (-0.035, 0.008), (-0.041, -0.071)]
      ]
      for x in samples(-0.631, 0.623, 32)
      for _, y, z in [at(True, x, 0.22, 0.004)]
    ],
    m['dark'],
    body,
  )


def spoiler(body, m):
  # The planform grows in chord as it curls back inward at either end.
  spar = stations(
    [
      (0, 1.119, 2.053, 0.171, 0.038),
      (0.377, 1.114, 2.047, 0.175, 0.041),
      (0.564, 1.101, 2.014, 0.186, 0.043),
      (0.643, 1.084, 1.976, 0.214, 0.041),
      (0.701, 1.055, 1.927, 0.24, 0.039),
      (0.737, 1.015, 1.87, 0.235, 0.035),
      (0.754, 0.977, 1.817, 0.174, 0.022),
      (0.756, 0.959, 1.796, 0.094, 0.009),
    ]
  )
  shape = [
    (-0.536, -0.011),
    (-0.521, 0.332),
    (-0.466, 0.5),
    (-0.323, 0.582),
    (0.02, 0.582),
    (0.274, 0.55),
    (0.45, 0.421),
    (0.482, 0.344),
    (0.481, 0.092),
    (0.443, 0.03),
    (0.182, -0.226),
    (-0.131, -0.433),
    (-0.366, -0.467),
    (-0.491, -0.379),
  ]
  ribs = []
  for x in sorted(
    [*samples(-0.6, 0.6, 34), *[s * t for s in [-1, 1] for t in samples(0.611, 0.756, 16)]]
  ):
    y, z, c, t = spar(abs(x))
    ribs.append(
      [
        (x, y + t * v + (u + 0.031) * 0.041 * smooth((abs(x) - 0.533) / 0.218), z + c * u)
        for u, v in shape
      ]
    )
  closed('Aerofoil', ribs, m['coat'], body)
  for a, s in [('L', -1), ('R', 1)]:
    closed(
      'Buttress' + a,
      [
        [(s * (x + u * w), y, z + v * r) for u, v in oval(32, 0.656)]
        for x, y, z, w, r in [
          (0.573, 0.909, 1.934, 0.057, 0.111),
          (0.574, 0.924, 1.937, 0.061, 0.116),
          (0.586, 0.942, 1.943, 0.047, 0.106),
          (0.613, 0.989, 1.982, 0.03, 0.073),
          (0.633, 1.053, 2.007, 0.023, 0.054),
          (0.638, 1.087, 2.001, 0.037, 0.063),
        ]
      ],
      m['coat'],
      body,
    )
    closed(
      'TipStay' + a,
      [
        [(s * (x + u * w), y, z + v * r) for u, v in oval(28, 0.577)]
        for x, y, z, w, r in [
          (0.711, 0.908, 1.774, 0.015, 0.114),
          (0.721, 0.938, 1.819, 0.024, 0.119),
          (0.741, 0.978, 1.862, 0.016, 0.091),
          (0.733, 1.007, 1.894, 0.016, 0.085),
        ]
      ],
      m['coat'],
      body,
    )
  closed(
    'StopStand',
    [
      [(u * w, y, z + v * l) for u, v in oval(28, 0.392)]
      for y, z, w, l in [
        (0.915, 1.984, 0.054, 0.095),
        (0.946, 1.989, 0.046, 0.094),
        (0.969, 2.012, 0.023, 0.076),
        (1.003, 2.039, 0.014, 0.063),
        (1.027, 2.057, 0.021, 0.056),
        (1.109, 2.056, 0.137, 0.076),
      ]
    ],
    m['coat'],
    body,
  )
  for name, dx, y, h, z, mat in [
    ('TriangleMask', 0.124, 1.109, 0.094, 2.136, 'dark'),
    ('TriangleStop', 0.102, 1.098, 0.068, 2.143, 'stop'),
    ('TriangleFilm', 0.1, 1.097, 0.066, 2.147, 'candy'),
  ]:
    closed(
      name,
      [
        [
          (b * dx, y + u * h, z + q + u * 0.023)
          for b, u in [(-0.981, 0), (0.981, 0), (1, -0.041), (0.04, -1), (-0.04, -1), (-1, -0.041)]
        ]
        for q in [-0.021, 0]
      ],
      m[mat],
      body,
      soft=False,
    )


def build(body, m):
  front(body, m)
  rear(body, m)
  spoiler(body, m)
