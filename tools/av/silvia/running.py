"""Longitudinal sump, shaft tunnel, final drive and paired left outlets."""

from kit import block, lathe, rail
from profiles import closed, oval


def chassis(body, m):
  block('Footbox', (0, 0.284, -0.631), (1.49, 0.197, 0.31), m['shield'], body, 0.054)
  block('Tunnel', (0, 0.237, 0.194), (1.404, 0.099, 1.551), m['mat'], body, 0.044)
  block('Tank', (0, 0.28, 0.93), (1.056, 0.183, 0.377), m['oxide'], body, 0.072)
  block('SpareWell', (0.21, 0.368, 1.719), (0.673, 0.221, 0.666), m['oxide'], body, 0.087)
  block('TrunkFloor', (0, 0.476, 1.567), (1.102, 0.085, 1.068), m['shield'], body, 0.037)
  block('FrontTray', (0, 0.22, -1.451), (0.964, 0.065, 1.167), m['shield'], body, 0.026)
  block('Intercooler', (0, 0.318, -1.975), (0.854, 0.205, 0.074), m['dark'], body, 0.022)
  block('CamChest', (0, 0.431, -1.246), (0.613, 0.388, 0.938), m['trim'], body, 0.074)
  block('Diff', (0, 0.292, 1.333), (0.252, 0.219, 0.367), m['oxide'], body, 0.056)
  rail('Prop', [(0, 0.213, -0.683), (0, 0.219, 0.127), (0, 0.274, 1.359)], 0.046, m['dark'], body)
  for a, s in [('L', -1), ('R', 1)]:
    block('Rail' + a, (s * 0.644, 0.239, 0.026), (0.274, 0.113, 1.841), m['mat'], body, 0.038)
    for name, z in [('Front', -1.38), ('Rear', 1.32)]:
      rail(
        name + 'Wishbone' + a,
        [
          (s * 0.327, 0.241, z - 0.247),
          (s * 0.599, 0.243, z - 0.06),
          (s * 0.641, 0.254, z),
          (s * 0.372, 0.218, z + 0.223),
        ],
        0.019,
        m['oxide'],
        body,
      )
      if z > 0:
        rail('HalfShaft' + a, [(0, 0.307, z), (s * 0.627, 0.322, z)], 0.033, m['dark'], body)
      block(
        name + 'Strut' + a, (s * 0.422, 0.451, z), (0.118, 0.372, 0.192), m['shield'], body, 0.023
      )
    # Liner above the valleys in the front and rear corners.
    block('TailBox' + a, (s * 0.564, 0.499, 1.866), (0.497, 0.444, 0.303), m['shield'], body, 0.076)
    block('NoseBox' + a, (s * 0.59, 0.402, -1.843), (0.367, 0.353, 0.181), m['shield'], body, 0.049)


def exhaust(body, m):
  rail(
    'DumpPipe',
    [
      (0.203, 0.5, -1.298),
      (0.192, 0.247, -1.156),
      (0.121, 0.184, -0.782),
      (0.097, 0.17, -0.487),
      (-0.087, 0.175, -0.065),
      (-0.133, 0.174, 0.314),
      (-0.193, 0.163, 0.921),
      (-0.253, 0.214, 1.171),
      (-0.263, 0.234, 1.373),
      (-0.394, 0.211, 1.546),
      (-0.49, 0.218, 1.666),
    ],
    0.033,
    m['oxide'],
    body,
    steps=20,
  )
  for a, x, y, z, l, r in [
    ('Catalyst', 0.111, 0.176, -0.667, 0.209, 0.056),
    ('Resonator', -0.129, 0.174, 0.309, 0.39, 0.063),
  ]:
    lathe(
      a,
      [
        (dz * l, dr * r)
        for dz, dr in [
          (-0.5, 0.49),
          (-0.46, 0.927),
          (-0.39, 1),
          (0.418, 1),
          (0.468, 0.914),
          (0.5, 0.49),
        ]
      ],
      m['ash'],
      body,
      axis=2,
      center=(x, y, z),
      steps=28,
    )
  closed(
    'Silencer',
    [
      [(-0.469 + x * 0.139 * u, 0.221 + y * 0.071 * u, z) for x, y in oval(36, 0.663)]
      for z, u in [
        (1.722, 0.74),
        (1.735, 0.959),
        (1.775, 1),
        (1.99, 1),
        (2.013, 0.914),
        (2.021, 0.821),
      ]
    ],
    m['oxide'],
    body,
  )
  for i, z in enumerate([1.783, 1.952]):
    rail(
      'Keeper' + str(i),
      [(-0.469 + x * 0.141, 0.221 + y * 0.072, z) for x, y in oval(36, 0.663)]
      + [(-0.328, 0.221, z)],
      0.005,
      m['ash'],
      body,
    )
  for name, x in [('Outer', -0.538), ('Inner', -0.433)]:
    base = (x, 0.203, 2.215)
    lathe(
      'Split' + name,
      [(-0.217, 0.028), (-0.213, 0.0365), (-0.083, 0.0375), (-0.046, 0.038), (-0.042, 0.034)],
      m['oxide'],
      body,
      axis=2,
      center=base,
      steps=48,
    )
    lathe(
      'Tip' + name,
      [
        (-0.069, 0.037),
        (-0.068, 0.04),
        (-0.009, 0.041),
        (-0.003, 0.0405),
        (0, 0.038),
        (-0.001, 0.0358),
        (-0.009, 0.0345),
        (-0.048, 0.033),
      ],
      m['ash'],
      body,
      axis=2,
      center=base,
      steps=48,
    )
    lathe(
      'Burnt' + name,
      [
        (-0.113, 0.001),
        (-0.111, 0.035),
        (-0.003, 0.0356),
        (-0.003, 0.034),
        (-0.08, 0.032),
        (-0.078, 0.001),
      ],
      m['coal'],
      body,
      axis=2,
      center=base,
      steps=48,
    )
  rail(
    'ValanceLip',
    [(-0.488 + u * 0.134, 0.215 + v * 0.044, 2.18) for u, v in oval(36, 0.451) if v >= 0],
    0.006,
    m['gasket'],
    body,
  )


def build(body, m):
  chassis(body, m)
  exhaust(body, m)
