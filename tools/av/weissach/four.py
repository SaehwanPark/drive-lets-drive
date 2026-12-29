"""Lightweight non-airbag wheel and two fixed combination stalks (B123, B127, B134)."""

from itertools import pairwise
from math import cos, pi, sin, tau

from kit import lathe, mesh, mount, rail
from profiles import closed, oval, samples
from stencil import Ink

tilt = -0.267
reach = -0.414


def grip(p, m, r):
  def point(a, b, dr=0):
    l = 0.0149 + 0.0012 * cos(2 * a) - 0.0007 * cos(4 * a)
    v = r + (l + dr) * cos(b)
    return cos(a) * v, sin(a) * v, (0.017 + dr) * sin(b)

  lathe(
    'WheelCord',
    [(0.017 * v, r + 0.0148 * u) for u, v in oval(24, 0.878)],
    m['skin'],
    p,
    axis=2,
    steps=152,
  )
  rail(
    'WheelBraid',
    [point(a, pi - 0.145, 0.00044) for a in samples(0, tau, 163)],
    0.00108,
    m['gasket'],
    p,
    steps=7,
  )
  seams, faces = [], []
  for i in range(208):
    a = i * tau / 208
    for k in (-1, 1):
      f = len(seams)
      for u, v in [(-0.011, -0.062), (0.002, -0.062), (0.013, 0.051), (-0.001, 0.051)]:
        b = pi - 0.145 + k * (0.072 + v) * 2
        radius = r + 0.01533 * cos(b)
        seams.append((radius * cos(a + u), radius * sin(a + u), 0.0175 * sin(b)))
      faces.extend([(f, f + 1, f + 2, f + 3), (f + 3, f + 2, f + 1, f)])
  mesh('WheelLacing', seams, faces, m['thread'], p)
  for j, a in enumerate(
    [0.36, pi - 0.36, pi + 0.36, tau - 0.36, 1.5 * pi - 0.323, 1.5 * pi + 0.323]
  ):
    rail(
      'Joint' + str(j),
      [point(a, b, 0.0007) for b in samples(-pi, pi, 20)],
      0.00092,
      m['gasket'],
      p,
      steps=6,
    )


def spoke(p, m, s, k):
  for j, sign in enumerate([1, -1]):
    closed(
      'Bridge' + k + str(j),
      [
        [(s * x, sign * (y + h * v), z + d * u) for u, v in oval(24, 0.632)]
        for x, y, h, z, d in [
          (0.067, 0.041, 0.016, -0.02, 0.016),
          (0.085, 0.046, 0.0123, -0.013, 0.017),
          (0.103, 0.049, 0.0096, -0.004, 0.015),
          (0.121, 0.051, 0.0092, 0, 0.014),
          (0.15, 0.052, 0.0092, 0, 0.0142),
          (0.163, 0.053, 0.0122, 0, 0.015),
          (0.17, 0.054, 0.0161, 0, 0.016),
          (0.176, 0.055, 0.0192, 0, 0.016),
          (0.181, 0.055, 0.0131, 0, 0.014),
        ]
      ],
      m['skin'],
      p,
    )
    rail(
      'BridgeSeam' + k + str(j),
      [(s * 0.101, sign * (0.048 + 0.01 * b), -0.005 + 0.015 * a) for a, b in oval(20, 0.65)],
      0.00097,
      m['gasket'],
      p,
      steps=5,
    )
  closed(
    'HornEar' + k,
    [
      [(s * x, v * h, z + d * u) for u, v in oval(30, 0.468)]
      for x, h, z, d in [
        (0.012, 0.054, -0.026, 0.022),
        (0.06, 0.053, -0.023, 0.024),
        (0.086, 0.052, -0.018, 0.025),
        (0.102, 0.043, -0.011, 0.02),
        (0.106, 0.039, -0.009, 0.013),
      ]
    ],
    m['gasket'],
    p,
  )


def stalk(stem, m, s, k):
  rail(
    'Pin' + k,
    [
      (s * x, y, z)
      for x, y, z in [(0.05, 0, -0.078), (0.094, 0.003, -0.071), (0.138, 0.004, -0.054)]
    ],
    0.0078,
    m['gasket'],
    stem,
  )
  closed(
    'Toggle' + k,
    [
      [(s * x, 0.004 + v * h, z + u * d) for u, v in oval(24, 0.385)]
      for x, h, z, d in [
        (0.112, 0.008, -0.064, 0.009),
        (0.122, 0.012, -0.063, 0.012),
        (0.146, 0.013, -0.061, 0.014),
        (0.158, 0.0127, -0.059, 0.015),
        (0.161, 0.0104, -0.058, 0.013),
      ]
    ],
    m['skin'],
    stem,
  )
  ink = Ink(-0.044)
  x = s * 0.141
  if s < 0:
    for y in [-0.001, 0.003, 0.007, 0.011]:
      ink.line((x - 0.017, y), (x - 0.011, y - 0.001), 0.00088)
    ink.line((x - 0.009, -0.002), (x - 0.009, 0.011), 0.0011)
    for a, b in pairwise(samples(-pi / 2, pi / 2, 8)):
      ink.line(
        (x - 0.009 + 0.007 * cos(a), 0.0045 + 0.0065 * sin(a)),
        (x - 0.009 + 0.007 * cos(b), 0.0045 + 0.0065 * sin(b)),
        0.0011,
      )
    for t in (-1, 1):
      for u in (-1, 1):
        ink.line((x + 0.008 + t * 0.006, 0.004), (x + 0.008 + t * 0.0031, 0.004 + u * 0.003), 0.001)
      ink.line((x + 0.008, 0.004), (x + 0.008 + 0.005 * t, 0.004), 0.001)
  else:
    for a, b in pairwise(samples(0.954, 2.187, 12)):
      ink.line(
        (x + 0.016 * cos(a), -0.006 + 0.016 * sin(a)),
        (x + 0.016 * cos(b), -0.006 + 0.016 * sin(b)),
        0.001,
      )
    for t in (-1, 1):
      ink.line((x - 0.003 * t, -0.002), (x - 0.009 * t, 0.007), 0.00112)
      ink.line((x, -0.003), (x - 0.004 * t, 0.006), 0.00091)
    ink.line((x - 0.004, -0.002), (x + 0.004, -0.002), 0.001)
  ink.apply('Pictogram' + k, m['stitch'], stem)


def wheel(cabin, m, spec):
  stem = mount('Column', (0, -spec['drop'], reach), cabin)
  stem.rotation_euler.x = tilt
  closed(
    'Jacket',
    [
      [(w * u, y + h * v, z) for u, v in oval(40, 0.671)]
      for z, y, h, w in [
        (-0.194, -0.005, 0.041, 0.069),
        (-0.172, -0.006, 0.047, 0.078),
        (-0.112, -0.009, 0.046, 0.073),
        (-0.072, -0.011, 0.042, 0.067),
        (-0.056, -0.009, 0.034, 0.058),
      ]
    ],
    m['skin'],
    stem,
  )
  p = mount('Handwheel', parent=stem)
  grip(p, m, spec['rim'])
  lathe(
    'HubBody',
    [
      (-0.086, 0.029),
      (-0.072, 0.039),
      (-0.043, 0.046),
      (-0.029, 0.042),
      (-0.011, 0.041),
      (-0.012, 0.002),
      (-0.084, 0.002),
    ],
    m['lug'],
    p,
    axis=2,
    steps=48,
  )
  for k, s in [('L', -1), ('R', 1)]:
    spoke(p, m, s, k)
    stalk(stem, m, s, k)
  for j, d in enumerate([-1, 1]):
    closed(
      'Crossbar' + str(j),
      [
        [(x, d * (0.052 + 0.00863 * v), -0.002 + 0.0146 * u) for u, v in oval(24, 0.591)]
        for x in [-0.11, -0.09, 0, 0.09, 0.11]
      ],
      m['skin'],
      p,
    )
  closed(
    'HornSwitch',
    [
      [(w * u, h * v, z - 0.0048 * u * u) for u, v in oval(60, 0.337)]
      for z, w, h in [
        (-0.008, 0.098, 0.036),
        (0.009, 0.106, 0.042),
        (0.018, 0.101, 0.042),
        (0.024, 0.096, 0.04),
        (0.026, 0.079, 0.036),
        (0.0266, 0.052, 0.022),
      ]
    ],
    m['rubber'],
    p,
  )
  stamp = Ink(0.02735)
  stamp.text('3.6', 0, 0.001, 0.017, aspect=0.91, weight=0.192, slope=0.269)
  stamp.apply('HornStamp', m['thread'], p)
