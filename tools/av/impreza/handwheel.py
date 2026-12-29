"""Plain four-spoke, small metal annulus, column and two stalks."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail

from .metal import SIDES, press, roll, steps

RADIUS = 0.174


def circle(a, r, z):
  return r * cos(a), r * sin(a), z


def wheel(cabin, m):
  rake = mount('Spline', (0, -0.344, -0.418), cabin)
  rake.rotation_euler.x = -0.334
  rim = mount('Handwheel', parent=rake)
  column = mount('Steering shaft', parent=rake)
  block('Hush', (0, -0.037, -0.126), (0.128, 0.083, 0.187), m['vinyl'], column, 0.033)
  lathe(
    'Tilt',
    [(-0.146, 0.002), (-0.146, 0.042), (-0.015, 0.038), (-0.015, 0.002)],
    m['dot'],
    column,
    2,
    steps=36,
  )
  for s, key in SIDES:
    rail(
      'Control stem' + key,
      [(s * 0.036, 0, -0.094), (s * 0.087, 0.008, -0.093), (s * 0.152, 0.033, -0.082)],
      0.008,
      m['dot'],
      column,
    )
    rail(
      'Lever switch' + key,
      [(s * 0.101, 0.014, -0.091), (s * 0.143, 0.031, -0.083), (s * 0.155, 0.032, -0.085)],
      0.013,
      m['crush'],
      column,
      steps=18,
    )
    for j in range(4):
      block(
        'Lever ink' + key + str(j),
        (s * (0.114 + 0.006 * j), 0.025 + 0.0025 * j, -0.077 + 0.001 * j),
        (0.003, 0.006, 0.0016),
        m['pike'],
        column,
        0,
        (-0.2, 0, 0.344 * s),
      )
    lathe(
      'Stalk barrel' + key,
      [(-0.011, 0.001), (-0.011, 0.014), (0.01, 0.014), (0.011, 0.001)],
      m['handle'],
      column,
      0,
      (s * 0.157, 0.03, -0.084),
      28,
    )

  profile = [(0.0162 * sin(a), RADIUS + 0.0148 * cos(a)) for a in steps(0, tau, 16)[:-1]]
  lathe('Rim wrap', profile, m['handle'], rim, 2, steps=104)
  for s, key in SIDES:
    for bottom, letter in [(False, 'Arm'), (True, 'Heel')]:
      if bottom:
        sections = [
          (0.02, -0.042, -0.018, 0.047, 0.055),
          (0.064, -0.066, -0.012, 0.039, 0.048),
          (0.089, -0.103, -0.006, 0.032, 0.036),
          (0.121, -0.126, 0, 0.055, 0.028),
        ]
      else:
        sections = [
          (0.023, 0.005, -0.02, 0.071, 0.065),
          (0.077, 0.019, -0.013, 0.059, 0.058),
          (0.123, 0.015, -0.007, 0.042, 0.039),
          (0.146, 0.008, -0.001, 0.042, 0.031),
          (0.17, 0.008, 0, 0.074, 0.027),
        ]
      press(
        'Connection' + letter + key,
        [[(s * x, y + v, z + q) for v, q in roll(w, h, 0.011)] for x, y, z, w, h in sections],
        m['vinyl'],
        rim,
      )
      angle = 0.022 if s > 0 else pi - 0.022
      if bottom:
        angle = -0.76 if s > 0 else pi + 0.76
      for j in [-1, 1]:
        a = angle + j * 0.32
        rail(
          'Join' + letter + key + str(j),
          [circle(a, RADIUS + 0.015 * cos(t), 0.0164 * sin(t)) for t in steps(0, tau, 17)],
          0.0011,
          m['crush'],
          rim,
          steps=6,
        )
    a = 0 if s > 0 else pi
    for i in range(-12, 13):
      rail(
        'Lace' + key + str(i),
        [circle(a + 0.038 * i + j * 0.018, 0.161, 0.0074 + 0.0014 * j) for j in [0, 1]],
        0.0008,
        m['scar'],
        rim,
        steps=5,
      )
  press(
    'Airbag',
    [
      [(x * (1 + 0.13 * y / 0.088), y * 0.918 + dy - 0.009, z) for x, y in roll(w, h, r, 9)]
      for z, w, h, r, dy in [
        (-0.051, 0.141, 0.116, 0.043, -0.002),
        (-0.024, 0.164, 0.157, 0.059, -0.004),
        (0.006, 0.16, 0.153, 0.056, -0.005),
        (0.018, 0.139, 0.132, 0.054, -0.001),
        (0.022, 0.101, 0.099, 0.041, 0.002),
        (0.023, 0.065, 0.067, 0.032, 0.005),
      ]
    ],
    m['handle'],
    rim,
  )
  lathe(
    'Horn bright',
    [(0.021, 0.023), (0.019, 0.035), (0.023, 0.036), (0.026, 0.034), (0.026, 0.024)],
    m['file'],
    rim,
    2,
    (0, -0.005, 0),
    56,
  )
  lathe(
    'Horn key',
    [(0.014, 0.0007), (0.015, 0.024), (0.027, 0.024), (0.028, 0.02), (0.028, 0.001)],
    m['crush'],
    rim,
    2,
    (0, 0.004, 0),
    48,
  )
  for i, a in enumerate(steps(0, tau, 6)[:-1]):
    lathe(
      'Boss cap' + str(i),
      [(0.024, 0.0003), (0.024, 0.0025), (0.0266, 0.0021), (0.0266, 0.0004)],
      m['iron'],
      rim,
      2,
      (0.03 * cos(a), -0.005 + 0.03 * sin(a), 0),
      10,
    )
  block('Pad relief', (0, -0.049, 0.019), (0.05, 0.003, 0.002), m['dot'], rim, 0.0009)
  return rake
