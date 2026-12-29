"""B56, B59. Clipped lower rim, broad lateral switches and a hanging key."""

from math import cos, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples, smooth
from stencil import Ink


def skin(a, u, v):
  c, s = cos(a), sin(a)
  hand = smooth((abs(c) - 0.81) / 0.14)
  thumb = smooth((s - 0.12) / 0.15) * smooth((0.57 - s) / 0.13)
  r = 0.176 + (0.016 + 0.0023 * hand) * u - 0.0054 * thumb * (1 - u)
  flat = smooth((-s - 0.759) / 0.173)
  x = r * c
  y = (1 - flat) * r * s - flat * (0.148 + 0.016 * u)
  return x, y, (0.017 + 0.0032 * hand) * v - 0.0021 * flat + 0.005 * thumb


def band(w, m):
  # The two side grips have a deeper section and a raised thumb stop.
  turns = [(-0.535, 0.581), (0.581, 2.56), (2.56, 3.677), (3.677, tau - 0.535)]
  for i, (a, b) in enumerate(turns):
    name = 'GripLeather' + str(i)
    n = 34 if i % 2 == 0 else 57
    sheet(
      name,
      [[skin(t, u, v) for u, v in oval(20)] for t in samples(a, b, n)],
      m['seal' if i % 2 else 'grain'],
      w,
      wrap=True,
      flip=True,
    )
    rail(
      'HandJoin' + str(i),
      [skin(a, 1.003 * u, 1.003 * v) for u, v in oval(20) + [(1, 0)]],
      0.00092,
      m['seal'],
      w,
      steps=6,
    )
  rail(
    'HandSeam',
    [skin(t, -0.784, 0.627) for t in samples(0, tau, 224)],
    0.001,
    m['barrel'],
    w,
    steps=6,
  )
  # Black herringbone binding on inner circumference.
  rail(
    'HandBinding',
    [
      skin(k * tau / 420, -0.877 if k % 2 else -0.713, 0.506 if k % 2 else 0.721)
      for k in range(421)
    ],
    0.00058,
    m['rubber'],
    w,
    steps=5,
  )


def switch(w, m, s, key):
  closed(
    'ThumbRest' + key,
    [
      [(s * x, y + h * u, z + 0.017 * v) for u, v in oval(16, 0.454)]
      for x, y, z, h in [
        (0.047, -0.008, -0.014, 0.038),
        (0.091, -0.007, -0.011, 0.034),
        (0.132, -0.008, -0.005, 0.031),
        (0.161, -0.018, -0.003, 0.027),
        (0.17, -0.02, -0.003, 0.018),
      ]
    ],
    m['gasket'],
    w,
  )
  p = mount('ThumbModule' + key, (s * 0.112, -0.006, 0.008), w)
  p.rotation_euler.z = -s * 0.116
  closed(
    'SeatRocker' + key,
    [[(x * 0.036, y * 0.026, z) for x, y in oval(20, 0.351)] for z in [-0.009, 0.002]],
    m['machine'],
    p,
    bevel=0.0019,
  )
  block('Keys' + key, (0, 0, 0.003), (0.068, 0.048, 0.005), m['black'], p, 0.0023)
  for j, (x, y, b, h) in enumerate(
    [
      (-0.017, 0.012, 0.026, 0.016),
      (0.011, 0.012, 0.025, 0.016),
      (0, -0.002, 0.054, 0.009),
      (-0.014, -0.015, 0.024, 0.012),
      (0.014, -0.015, 0.024, 0.012),
    ]
  ):
    block('Switch' + key + str(j), (x, y, 0.006), (b, h, 0.006), m['darkMesh'], p, 0.0022)
  t = Ink(0.0093)
  t.text('RES +' if s > 0 else 'VOL +', -0.017, 0.012, 0.00383)
  t.text('SET -' if s > 0 else 'VOL -', 0.011, 0.012, 0.00383)
  t.text('CANCEL' if s > 0 else 'SOURCE', 0, -0.002, 0.0032)
  for k in (-1, 1):
    for d in (-1, 1):
      t.line((k * 0.017, -0.015), (k * 0.012, -0.015 + d * 0.003), 0.00076)
  t.apply('ThumbInk' + key, m['pale'], p)


def centre(w, m):
  for name, offset, scale, mat in [
    ('Drop', -0.017, 1, 'seal'),
    ('Glint', -0.001, 0.897, 'machine'),
    ('Spine', 0.002, 0.766, 'black'),
  ]:
    closed(
      name,
      [
        [(b * u * scale, y, z + v * h + offset) for u, v in oval(16, 0.395)]
        for y, z, b, h in [
          (-0.164, -0.002, 0.026, 0.006),
          (-0.148, -0.003, 0.034, 0.011),
          (-0.109, -0.006, 0.036, 0.012),
          (-0.063, -0.013, 0.04, 0.012),
          (-0.049, -0.015, 0.046, 0.01),
        ]
      ],
      m[mat],
      w,
    )
  t = Ink(0.0106)
  t.text('AWD', 0, -0.122, 0.011, slope=0.22, weight=0.154)
  t.apply('Winglet', m['race'], w)
  lathe(
    'HubCore',
    [(-0.088, 0.001), (-0.086, 0.043), (-0.023, 0.057), (0, 0.052), (0, 0.001)],
    m['seal'],
    w,
    2,
  )
  closed(
    'Impact',
    [
      [(u * b, y + 0.002 * v, z + h * v) for u, v in oval(32, power)]
      for y, b, z, h, power in [
        (-0.093, 0.026, -0.008, 0.011, 0.523),
        (-0.086, 0.044, -0.006, 0.017, 0.495),
        (-0.064, 0.058, -0.006, 0.022, 0.551),
        (-0.034, 0.081, -0.006, 0.024, 0.461),
        (-0.004, 0.082, -0.008, 0.028, 0.466),
        (0.032, 0.073, -0.009, 0.025, 0.532),
        (0.05, 0.05, -0.01, 0.021, 0.674),
        (0.059, 0.032, -0.012, 0.017, 0.77),
        (0.063, 0.006, -0.014, 0.004, 0.882),
      ]
    ],
    m['dash'],
    w,
  )
  lathe(
    'HornGap',
    [(0.005, 0.001), (0.003, 0.052), (0.017, 0.051), (0.019, 0.046), (0.019, 0.001)],
    m['gasket'],
    w,
    2,
  )
  lathe(
    'HornPad',
    [
      (0.016, 0.001),
      (0.016, 0.047),
      (0.021, 0.046),
      (0.024, 0.041),
      (0.025, 0.034),
      (0.025, 0.001),
    ],
    m['grain'],
    w,
    2,
  )
  for name, z, b, h, mat in [
    ('Medal', 0.024, 0.033, 0.016, 'edge'),
    ('GlassBadge', 0.026, 0.031, 0.014, 'pearl'),
  ]:
    closed(
      name,
      [
        [(b * u * k, h * v * k, d + z) for u, v in oval(42)]
        for d, k in [(-0.002, 1), (0.002, 1), (0.003, 0.91)]
      ],
      m[mat],
      w,
    )
  crest = Ink(0.02925)
  for i in [-1, 0, 1]:
    crest.line(
      (-0.019 + i * 0.005, -0.004 + i * 0.002), (0.014 + i * 0.005, 0.005 + i * 0.002), 0.0013
    )
  crest.apply('Crown', m['edge'], w)
  t = Ink(0.0256)
  t.text('SRS AIRBAG', 0, -0.026, 0.004)
  t.apply('Emboss', m['seal'], w)


def steering(cabin, m):
  p = mount('Column', (0, -0.344, -0.482), cabin)
  p.rotation_euler.x = -0.249
  w = mount('Handwheel', parent=p)
  band(w, m)
  centre(w, m)
  closed(
    'BolsterCast',
    [
      [(u * b, y + h * v, z) for u, v in oval(20, 0.626)]
      for z, y, b, h in [
        (-0.258, -0.061, 0.088, 0.054),
        (-0.207, -0.045, 0.081, 0.052),
        (-0.128, -0.021, 0.074, 0.049),
        (-0.083, -0.006, 0.065, 0.048),
        (-0.068, 0, 0.045, 0.041),
      ]
    ],
    m['trim'],
    p,
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    switch(w, m, s, k)
    rail(
      'Wand' + k,
      [(s * 0.054, 0.002, -0.104), (s * 0.087, 0.006, -0.091), (s * 0.145, 0.016, -0.08)],
      0.0093,
      m['seal'],
      p,
    )
    q = mount('Handle' + k, (s * 0.146, 0.016, -0.08), p)
    q.rotation_euler.y = -s * 0.098
    for j, (a, b) in enumerate([(-0.019, 0.004), (0.005, 0.02), (0.021, 0.041)]):
      lathe(
        'Stalk' + k + str(j),
        [
          (s * a, 0.0002),
          (s * a, 0.012),
          (s * (a + 0.002), 0.0145),
          (s * (b - 0.002), 0.0144),
          (s * b, 0.012),
          (s * b, 0.0001),
        ],
        m['seal' if j != 1 else 'dash'],
        q,
        steps=24,
      )
    tick = Ink(0.01468)
    tick.text('AUTO' if s < 0 else 'INT', 0, 0, 0.0034)
    tick.apply('WandInk' + k, m['mark'], q)
  a = mount('BarrelKey', (0.074, -0.023, -0.111), p)
  a.rotation_euler.z = 0.95
  lathe(
    'Lock',
    [
      (-0.021, 0.001),
      (-0.02, 0.026),
      (0.004, 0.024),
      (0.005, 0.021),
      (0.008, 0.018),
      (0.008, 0.001),
    ],
    m['seal'],
    a,
    2,
    steps=28,
  )
  lathe(
    'LockLip',
    [(0.006, 0.017), (0.009, 0.017), (0.01, 0.015), (0.008, 0.013)],
    m['machine'],
    a,
    2,
    steps=23,
  )
  block('Key', (0, 0, 0.026), (0.032, 0.012, 0.041), m['gasket'], a, 0.005)
  # Two loops and the second key hang vertically below the lock.
  a = mount('Keyring', (0.103, -0.028, -0.090), p)
  a.rotation_euler.x = 0.249
  for j in range(2):
    lathe(
      'Ring' + str(j),
      [(-0.001, 0.01), (-0.001, 0.012), (0.001, 0.012), (0.001, 0.01)],
      m['edge'],
      a,
      2 if j == 0 else 0,
      (0, -0.01 - 0.018 * j, 0),
      steps=24,
    )
  block('Fob', (0, -0.057, 0), (0.025, 0.046, 0.011), m['seal'], a, 0.0053)
  block('KeyTooth', (0, -0.092, 0), (0.009, 0.041, 0.0032), m['salt'], a, 0.0014)
