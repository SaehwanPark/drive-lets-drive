"""Sunken centre panel, shoulder creases and the open intercooler duct."""

from math import exp

from kit import rail, sheet
from profiles import mix, samples, smooth, stations

from .side import START, datum

COWL = -0.818
THROAT = -1.514
END = -0.894
FLOOR = 0.822
CURVE = 0.203
EXP = 3.53
CENTRE = stations(
  [
    (-2.15, 0.818),
    (-2.121, 0.822),
    (-2.082, 0.836),
    (-1.972, 0.846),
    (-1.8, 0.86),
    (-1.51, 0.891),
    (-1.20, 0.921),
    (-0.956, 0.934),
    (COWL, 0.944),
  ]
)
EDGE = datum(START)[1]


def leading(x):
  return START - CURVE * (1 - abs(x / EDGE) ** EXP)


def stamp(x, z):
  a = abs(x)
  high, w, _ = datum(z)
  b = a / w
  c = CENTRE(z)[0]
  arch = 0.02 * exp(-(((b - 0.855) / 0.138) ** 2)) * smooth((z + 2.102) / 0.33)
  dish = (
    0.014
    * smooth((z + 2.026) / 0.23)
    * (1 - smooth((z + 1.25) / 0.421))
    * exp(-(((b - 0.609) / 0.11) ** 2))
  )
  return (
    mix(c, high, smooth(b**2))
    + (arch - dish) * (1 - smooth((b - 0.896) / 0.104))
    - 0.003 * b * (1 - b)
  )


def stamped(x, z, dy=0):
  return x, stamp(x, z) + dy, z


def cover(z, f):
  w = mix(0.289, 0.315, f)
  height = 0.086 * (1 - smooth(f**1.31)) + 0.004 * f
  return [stamped(w * t, z, height * (1 - 0.052 * t * t)) for t in samples(-1, 1, 56)]


def skin(sight, m):
  # Lofts share the four edges of the duct. Air sees the dark inclined
  # ramp and the upper fins through the front opening.
  for key, zone in [('Leading', 0), ('Trailing', 1)]:
    rows = []
    for v in samples(0, 1, 31):
      row = []
      for t in samples(-1, 1, 56):
        x = (0.315 if zone else 0.351) * t
        z = mix(END, COWL, v) if zone else mix(leading(x), THROAT, v)
        row.append(stamped(x, z, 0.004 * (1 - v) * (1 - 0.052 * t * t) if zone else 0))
      rows.append(row)
    sheet(key + 'Deck', rows, m['coat'], sight, flip=True)
  for s, key in ((-1, 'L'), (1, 'R')):
    for j, (u0, u1, w0, w1) in enumerate(
      ((START, THROAT, 0.351, 0.351), (THROAT, END, 0.351, 0.315), (END, COWL, 0.315, 0.315))
    ):
      rows = []
      gap = []
      for v in samples(0, 1, [27, 33, 8][j]):
        w = mix(w0, w1, v)
        row = []
        for u in samples(0, 1, 39):
          # Parameterize the outer edge down the shoulder, compensating
          # for the swept-back corners of the hood shut line.
          z = mix(u0, u1, v)
          if j == 0:
            x0 = mix(w0, EDGE, u)
            z = mix(leading(x0), u1, v)
          x = s * mix(w, datum(z)[1], u)
          row.append(stamped(x, z, 0.004 * (1 - smooth(u * 7)) * (1 - v) if j == 2 else 0))
        rows.append(row)
        slot = mix(leading(0.754 * EDGE), u1, v) if j == 0 else z
        gap.append(stamped(s * datum(slot)[1] * 0.754, slot, 0.001))
      sheet('Shoulder' + str(j) + key, rows, m['coat'], sight, flip=s > 0)
      rail('TopGap' + str(j) + key, gap, 0.00185, m['gasket'], sight, steps=7)
    wall = []
    for v in samples(0, 1, 33):
      z = mix(THROAT, END, v)
      w = mix(0.289, 0.315, v)
      h = (0.086 * (1 - smooth(v**1.31)) + 0.004 * v) * 0.948
      wall.append(
        [
          stamped(s * (w + offset * (1 - v)), z, h * u)
          for u, offset in [
            (0, 0.099),
            (0.058, 0.081),
            (0.174, 0.072),
            (0.55, 0.057),
            (0.776, 0.046),
            (0.91, 0.032),
            (0.976, 0.017),
            (1, 0),
          ]
        ]
      )
    sheet('Cheek' + key, wall, m['coat'], sight, flip=s < 0)
  roof = [cover(mix(THROAT, END, f), f) for f in samples(0, 1, 33)]
  sheet('Scoop', roof, m['coat'], sight, flip=True)
  lip = []
  for fall, step in [(0, 0), (0.003, -0.006), (0.009, -0.007), (0.013, 0.002)]:
    lip.append([(x, y - fall, z + step) for x, y, z in roof[0]])
  sheet('RolledIntake', lip, m['coat'], sight)
  under = [[(x, y - 0.013, z + 0.002) for x, y, z in row] for row in roof]
  sheet('ScoopInside', under, m['gasket'], sight)
  for s, key in ((-1, 'L'), (1, 'R')):
    # Sweep the rolled upper corners into the painted floor.
    section = [
      (0.351, 0),
      (0.354, 0.007),
      (0.349, 0.026),
      (0.337, 0.047),
      (0.325, 0.059),
      (0.307, 0.066),
      (0.289, 0.0685),
    ]
    outer = [
      (0.389, 0),
      (0.37, 0.004),
      (0.36, 0.014),
      (0.346, 0.045),
      (0.335, 0.063),
      (0.321, 0.074),
      (0.289, 0.0815),
    ]
    band = [
      [
        stamped(
          s * mix(a, c, u), THROAT - (0.006 * (1 - u) + 0.0006) * min(1, d * 70), mix(b, d, u)
        )
        for (a, b), (c, d) in zip(section, outer, strict=True)
      ]
      for u in (0, 0.41, 1)
    ]
    sheet('Curve' + key, band, m['coat'], sight, flip=s < 0)
    sheet(
      'SideReturn' + key,
      [band[0], [(x, y, z + 0.036) for x, y, z in band[0]]],
      m['pearl'],
      sight,
      flip=s > 0,
    )
    rail('UpperRoll' + key, band[0], 0.004, m['coat'], sight)
    rows = []
    for v in samples(0, 1, 24):
      z = THROAT + 0.535 * v
      w = 0.352 - 0.038 * v
      rows.append(
        [
          stamped(s * (w - 0.054 * u * u), z, mix(-0.18 * v - 0.001, 0.077 * (1 - v) + 0.012, u))
          for u in samples(0, 1, 5)
        ]
      )
    sheet('Passage' + key, rows, m['liner'], sight, flip=s > 0)
  ramp = [
    [stamped(x, THROAT + 0.404 * v, -0.084 * v**1.5) for x in samples(-0.362, 0.362, 56)]
    for v in samples(0, 1, 19)
  ]
  sheet('Ramp', ramp, m['pearl'], sight, flip=True)
  for i, x in enumerate(samples(-0.286, 0.286, 28)):
    rail(
      'IntercoolerGuard' + str(i),
      [stamped(x, z, y) for z, y in [(-1.154, -0.061), (-1.119, 0.011)]],
      0.0036,
      m['liner'],
      sight,
      steps=6,
    )
  rail(
    'ScoopBreak',
    [
      stamped(x, THROAT - 0.066 + 0.012 * abs(x / 0.365) ** 12, 0.002)
      for x in samples(-0.365, 0.365, 60)
    ],
    0.0016,
    m['seal'],
    sight,
    steps=7,
  )

  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'ReturnBreak' + k,
      [
        stamped(s * x, THROAT + d, 0.0016)
        for x, d in [
          (0.365, -0.054),
          (0.378, -0.049),
          (0.388, -0.037),
          (0.392, -0.022),
          (0.389, 0),
          (0.382, 0.043),
          (0.365, 0.137),
          (0.343, 0.286),
        ]
      ],
      0.0016,
      m['seal'],
      sight,
      steps=7,
    )
  sheet('ToCore', [ramp[-1], under[23]], m['liner'], sight, flip=True)
  rail(
    'LipLine',
    [stamped(x, leading(x), 0.001) for x in samples(-EDGE, EDGE, 98)],
    0.0023,
    m['seal'],
    sight,
  )
