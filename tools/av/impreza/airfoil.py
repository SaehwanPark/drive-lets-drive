"""A single suspended wing above the brake strip on the boot lid."""

from math import pi, sin

from kit import block, mount, rail, sheet

from .metal import SIDES, mix, press, profile, steps
from .quarters import brow, edge
from .teardrop import span


def boot(u, t):
  start = span(False, u, 0)
  z = mix(1.549, 2.065, t)
  xx = edge(z) * u
  x = mix(xx, 0.729 * u, t**7)
  crown = mix(0.024, 0.019, t) * (1 - u * u)
  return x, brow(z) + crown + 0.021 * sin(t * pi), mix(start[2], 2.065 + 0.05 * (1 - u * u), t)


def lid(chassis, m):
  tray = mount('Deck', parent=chassis)
  sheet(
    'Pressing',
    [[boot(u, t) for u in steps(-1, 1, 49)] for t in steps(0, 1, 22)],
    m['coat'],
    tray,
    flip=True,
  )
  for s, k in SIDES:
    rail(
      'Trunk' + k,
      [boot(s * 0.804, t) for t in steps(0.04, 1, 27)],
      0.0027,
      m['cord'],
      tray,
      steps=6,
    )
  rail('Key bead', [boot(u, 0.054) for u in steps(-0.8, 0.8, 31)], 0.0026, m['cord'], tray, steps=6)
  lever = span(False, 0.073, 0.061)
  block('Pivot', lever, (0.042, 0.041, 0.054), m['cord'], tray, 0.009)
  rail('Back arm', [lever, (-0.022, 0.998, 1.599), (-0.233, 1.026, 1.578)], 0.009, m['crush'], tray)
  path = [span(False, u, 0.141) for u in steps(-0.78, 0.083, 24)]
  rail('Blade', [(x, y + 0.011, z + 0.008) for x, y, z in path], 0.007, m['cord'], tray)
  for i in range(2):
    rail('Back yoke' + str(i), [(-0.233, 1.026, 1.578), path[6 + i * 12]], 0.0048, m['sill'], tray)


def foot(x):
  r = abs(x)
  z = 1.856 - 0.06 * r * r
  y = 0.968 - 0.041 * r * r
  length = 0.213 + 0.034 * r * r
  return [
    (x, y + h, z + u * length)
    for u, h in [
      (-0.51, 0.004),
      (-0.49, 0.027),
      (-0.44, 0.04),
      (-0.29, 0.05),
      (-0.04, 0.052),
      (0.3, 0.046),
      (0.46, 0.034),
      (0.49, 0.021),
      (0.43, 0.007),
      (0.17, -0.019),
      (-0.47, -0.02),
    ]
  ]


def blade(x):
  k = abs(x / 0.758)
  y = 1.272 - 0.013 * k * k
  z = 1.999 - 0.019 * k * k
  return [
    (x, y + h, z + d)
    for d, h in [
      (-0.118, 0.012),
      (-0.117, 0.018),
      (-0.11, 0.024),
      (-0.088, 0.028),
      (-0.03, 0.025),
      (0.064, 0.031),
      (0.116, 0.035),
      (0.12, 0.033),
      (0.12, 0.023),
      (0.115, 0.021),
      (0.04, 0.009),
      (-0.014, -0.005),
      (-0.063, -0.009),
      (-0.099, -0.005),
      (-0.112, 0.002),
    ]
  ]


def stanchion(s, t):
  x = s * (0.663 + 0.079 * t - 0.016 * sin(pi * t))
  lead = profile(t, [(0, 1.667), (0.25, 1.673), (0.5, 1.714), (0.86, 1.824), (1, 1.864)])
  end = profile(t, [(0, 1.946), (0.24, 1.946), (0.52, 2.012), (0.904, 2.087), (1, 2.101)])
  thickness = 0.041 - 0.016 * sin(pi * t)
  y = mix(0.956, 1.283, t)
  return [
    (x + s * thickness * dx, y - 0.027 * (u - 0.5) * (1 - t), mix(lead, end, u))
    for dx, u in [
      (0, 0),
      (0.61, 0.008),
      (0.92, 0.044),
      (1, 0.16),
      (1, 0.749),
      (0.842, 0.956),
      (0.522, 0.998),
      (-0.31, 1),
      (-0.76, 0.975),
      (-0.844, 0.814),
      (-0.87, 0.361),
      (-0.81, 0.128),
      (-0.47, 0.03),
    ]
  ]


def wing(chassis, m):
  grouping = mount('Aero', parent=chassis)
  press('Bridge feet', [foot(x) for x in steps(-0.691, 0.691, 38)], m['coat'], grouping)
  press('Foil', [blade(x) for x in steps(-0.758, 0.758, 48)], m['coat'], grouping)
  for s, key in SIDES:
    press('Stanchion' + key, [stanchion(s, t) for t in steps(0, 1, 19)], m['coat'], grouping)
    rail('Cut line' + key, stanchion(s, 0.259), 0.0015, m['deep'], grouping, steps=6)
    for i, z in enumerate([1.747, 1.866]):
      block(
        'Stud' + key + str(i),
        (s * 0.66, 0.974, z),
        (0.067, 0.067, 0.071),
        m['deep'],
        grouping,
        0.018,
      )
  block('High bezel', (0, 0.981, 1.953), (0.377, 0.044, 0.017), m['dark'], grouping, 0.008)
  block('High stop', (0, 0.981, 1.961), (0.342, 0.028, 0.01), m['stop'], grouping, 0.004)
  for i, x in enumerate(steps(-0.161, 0.161, 16)):
    block('LED' + str(i), (x, 0.981, 1.967), (0.003, 0.026, 0.003), m['garnet'], grouping, 0.001)
