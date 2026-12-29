"""Top-mount air passage, twin pairs of extractor wells, wiper trough."""

from itertools import pairwise
from math import pi, sin

from kit import block, mount, rail, sheet

from .metal import SIDES, ease, mix, steps
from .quarters import NOSE, brow, edge
from .teardrop import span


def point(u, t, d=0):
  bow = 1 - u * u
  z0 = NOSE - 0.059 * bow
  zend = mix(NOSE, COWL, t)
  xend = edge(zend)
  z = mix(z0, COWL - 0.193 * bow, t)
  y = brow(zend) + mix(0.018, 0.017, t) * bow
  y += 0.021 * sin(pi * t) * bow
  y += 0.012 * ease((abs(u) - 0.716) / 0.102) * (1 - ease((abs(u) - 0.832) / 0.168)) * sin(pi * t)
  return xend * u, y + d, z


COWL = -0.703


def vent(m, hood, s, number, low, high):
  name = ('Port' if s < 0 else 'Starboard') + str(number)
  rows = []
  for t in steps(0.344, 0.574, 22):
    f = (t - 0.344) / 0.23
    a = 0.055 + 0.18 * (1 - ease(f / 0.136)) + 0.172 * ease((f - 0.76) / 0.24) + 0.047 * f
    rows.append(
      [
        point(s * mix(low, high, u), t, h)
        for u, h in [
          (0, 0),
          (a - 0.02, 0.0008),
          (a, 0),
          (a + 0.054, -0.013),
          (0.938 - a, -0.013),
          (1 - a, 0),
          (1.014 - a, 0.0009),
          (1, 0),
        ]
      ]
    )
  sheet('Pressed' + name, rows, m['deep'], hood, flip=s > 0)
  for j in range(2):
    t = 0.344 + 0.23 * j
    sheet(
      'Cut' + name + str(j),
      [[point(s * u, t, h) for u in steps(low, high, 7)] for h in [0, -0.018]],
      m['coat'],
      hood,
      flip=(s < 0) == bool(j),
    )
  sheet(
    'Mesh' + name,
    [
      [point(s * u, t, -0.0089) for u in steps(low + 0.005, high - 0.005, 7)]
      for t in steps(0.347, 0.572, 13)
    ],
    m['pit'],
    hood,
    flip=s > 0,
  )
  for i, t in enumerate(steps(0.361, 0.556, 8)):
    rail(
      name + 'Fin' + str(i),
      [point(s * u, t, -0.005) for u in [low + 0.014, (low + high) / 2, high - 0.014]],
      0.002,
      m['dark'],
      hood,
      steps=6,
    )


def duct(m, hood):
  entry = 0.54
  finish = 0.913
  scoop = mount('Ram mouth', parent=hood)
  lip = [
    (-0.352, 0),
    (-0.336, 0.004),
    (-0.321, 0.019),
    (-0.31, 0.05),
    (-0.293, 0.067),
    (-0.26, 0.075),
    (-0.146, 0.078),
    (0, 0.08),
    (0.146, 0.078),
    (0.26, 0.075),
    (0.293, 0.067),
    (0.31, 0.05),
    (0.321, 0.019),
    (0.336, 0.004),
    (0.352, 0),
  ]

  def cutout(u, y, t):
    x = mix(u, 0.974 * u, t)
    return point(
      x, mix(entry, finish, t) - 0.007 * sin(t * pi), y * (1 - t) ** 1.36 + 0.004 * sin(pi * t)
    )

  sheet(
    'Breather',
    [[cutout(u, y, t) for u, y in lip] for t in steps(0, 1, 22)],
    m['coat'],
    scoop,
    flip=True,
  )
  sheet(
    'Tunnel',
    [[point(u, t, y - 0.01) for u, y in lip[2:-2]] for t in [entry, 0.555, 0.576]],
    m['deep'],
    scoop,
  )
  sheet(
    'Nostril',
    [[point(u, entry + 0.019, h) for u in steps(-0.316, 0.316, 14)] for h in [-0.007, 0.056]],
    m['pit'],
    scoop,
    flip=True,
  )
  sheet(
    'Mouth',
    [
      [point(u * (1 - 0.023 * f), entry + z, y * (1 - 0.155 * f)) for u, y in lip]
      for z, f in [(0, 0), (-0.002, 0.28), (0.001, 0.83), (0.005, 1)]
    ],
    m['coat'],
    scoop,
  )
  for side, key in SIDES:
    sheet(
      'Cheek' + key,
      [
        [
          point(side * u, entry + t, h)
          for u, h in [(0.283, 0.052), (0.297, 0.04), (0.308, 0.017), (0.313, -0.003)]
        ]
        for t in [0, 0.01, 0.028]
      ],
      m['deep'],
      scoop,
      flip=side > 0,
    )
  sheet(
    'Duct floor',
    [
      [point(u, t, h) for u in steps(-0.352, 0.352, 15)]
      for t, h in [
        (0.536, -0.0007),
        (0.545, 0.005),
        (0.554, 0.002),
        (0.57, -0.005),
        (finish, -0.03),
      ]
    ],
    m['deep'],
    scoop,
    flip=True,
  )
  for s, key in SIDES:
    sheet(
      'Blend' + key,
      [
        [point(s * u, t, 0) for u in [mix(0.352, 0.343, q), 0.368]]
        for q, t in zip(steps(0, 1, 14), steps(entry, finish, 14))
      ],
      m['coat'],
      scoop,
      flip=s > 0,
    )
  x, y, z = point(0, entry)
  block('Vertical vane', (x, y + 0.021, z + 0.019), (0.008, 0.044, 0.037), m['deep'], scoop, 0.003)
  for i, u in enumerate(steps(-0.244, 0.244, 7)):
    x, y, z = point(u, entry)
    block(
      'Intake divider' + str(i),
      (x, y + 0.03, z + 0.018),
      (0.003, 0.051, 0.006),
      m['crush'],
      scoop,
      0.001,
    )


def wipers(hood, m):
  for i, (a, b) in enumerate(((-0.239, -0.801), (0.422, -0.253))):
    o = mount('Wiper' + str(i), parent=hood)
    p = span(True, a, 0.035)
    q = span(True, a + 0.11, 0.075)
    for j, k in enumerate([a, (a + b) / 2, b]):
      x, y, z = span(True, k, 0.09)
      block(
        'Claw' + str(i) + str(j),
        (x, y + 0.017, z - 0.013),
        (0.012, 0.012, 0.025),
        m['crush'],
        o,
        0.003,
      )
    rail(
      'Wet edge' + str(i),
      [
        (x, y + 0.01, z - 0.011)
        for x, y, z in [span(True, u, 0.09) for u in steps(a + 0.079, b, 16)]
      ],
      0.006,
      m['cord'],
      o,
    )
    rail(
      'Bridge' + str(i),
      [
        (x, y + 0.021, z - 0.016)
        for x, y, z in [span(True, u, 0.094) for u in steps(a + 0.062, b + 0.026, 16)]
      ],
      0.005,
      m['sill'],
      o,
    )
    x, y, z = span(True, (a + b) / 2, 0.092)
    rail(
      'Link' + str(i),
      [p, (q[0], q[1] + 0.003, q[2] - 0.029), (x, y + 0.029, z - 0.012)],
      0.007,
      m['sill'],
      o,
    )


def hood(waist, m):
  node = mount('Bonnet', parent=waist)
  cs = [0, 0.368, 0.508, 0.614, 0.651, 0.746, 0.803, 0.826, 0.912, 1]
  ts = [0, 0.096, 0.237, 0.344, 0.54, 0.574, 0.72, 0.913, 0.974, 1]
  for s, k in SIDES:
    for i, (a, b) in enumerate(pairwise(cs)):
      rows = []
      for j, (p, q) in enumerate(pairwise(ts)):
        if (i in (2, 4) and 0.344 <= p < 0.574) or (i == 0 and 0.54 <= p < 0.913):
          if rows:
            sheet(f'Wing{k}{i}_{j}', rows, m['coat'], node, flip=s > 0)
            rows = []
          continue
        for t in steps(p, q, 5)[1 if rows else 0 :]:
          rows.append([point(s * u, t) for u in steps(a, b, 7)])
      sheet('Wing' + k + str(i), rows, m['coat'], node, flip=s > 0)
    rail(
      'Bonnet joint' + k,
      [point(s * 0.803, t, 0.0006) for t in steps(0, 0.974, 60)],
      0.0023,
      m['cord'],
      node,
    )
    for no, (a, b) in enumerate([(0.508, 0.614), (0.651, 0.746)]):
      vent(m, node, s, no, a, b)
    x, y, z = point(s * 0.408, 0.78)
    block('Washer' + k, (x, y + 0.004, z), (0.023, 0.012, 0.028), m['sill'], node, 0.005)
  duct(m, node)
  rail('Lip seam', [point(u, 0, 0.001) for u in steps(-1, 1, 51)], 0.0026, m['cord'], node)
  rail('Drain', [point(u, 0.973, 0.002) for u in steps(-0.99, 0.99, 42)], 0.007, m['sill'], node)
  wipers(node, m)
