"""Lenticular headlamp and folded full-width tunnel. One strip per reflector."""

from math import sin, pi
from kit import rail, sheet, block
from surface import steps
from .face import zed


def optic(p, m, s, t, patch):
  patch('Optic' + t, 0.539, 0.687, (0.351, 0.392), (0.836, 0.812), 'trim', 0.011, s)
  patch('Head_' + t, 0.568, 0.668, (0.384, 0.409), (0.698, 0.713), 'head', 0.016, s)
  patch('Line' + t, 0.553, 0.571, (0.387, 0.387), (0.708, 0.71), 'foil', 0.015, s)
  patch('Corner' + t, 0.554, 0.672, (0.712, 0.728), (0.829, 0.814), 'reflector', 0.018, s)
  patch('Signal_F' + t, 0.565, 0.623, (0.767, 0.762), (0.83, 0.824), 'signal', 0.024, s)
  for i, x in enumerate(steps(26, 0.394, 0.699)):

    def prism(u, v):
      y = 0.567 + v * 0.101
      h = x + 0.023 * v + 0.006 * u
      return h * s, y, zed(-1, h, y, 0.018 + 0.004 * sin(pi * u))

    sheet(
      'Rib' + t + str(i),
      [[prism(u, v) for u in steps(4)] for v in steps(9)],
      m['reflector' if i % 3 else 'trim'],
      p,
      flip=s > 0,
    )
  for k, y in enumerate([0.581, 0.632, 0.653]):
    rail(
      'Band' + t + str(k),
      [(s * x, y, zed(-1, x, y, 0.021)) for x in steps(34, 0.41, 0.791)],
      0.002,
      m['lens'],
      p,
    )
  for j, x in enumerate([0.531, 0.708]):
    rail(
      'Ledge' + t + str(j),
      [(s * (x + v * 0.014), 0.548 + v * 0.129, zed(-1, x, 0.548 + v * 0.129, 0.021)) for v in steps(17)],
      0.004,
      m['dark'],
      p,
    )


def inside(p, m):
  for i, c in enumerate([-1.255, 1.255]):
    block('Tunnel' + str(i), (0, 0.414, c), (0.88, 0.592, 0.856), m['liner'], p, 0.051)
    block('Crown' + str(i), (0, 0.742, c), (1.502, 0.067, 0.691), m['liner'], p, 0.031)
    for s, t in [(-1, 'L'), (1, 'R')]:
      for k, d in enumerate([-1, 1]):
        name = t + str(i) + str(k)
        section = [(0.128, 0.403), (0.283, 0.397), (0.407, 0.403), (0.591, 0.326), (0.72, 0.189)]
        sheet(
          'Insert' + name,
          [[(s * x, y, c + d * z) for x in steps(6, 0.415, 0.798)] for y, z in section],
          m['liner'],
          p,
          flip=s == d,
        )
  for s, t in [(-1, 'L'), (1, 'R')]:
    for j, y in enumerate(steps(6, 0.589, 0.699)):
      rail(
        'Prism' + t + str(j),
        [(x * s, y, zed(1, x, y, 0.024)) for x in steps(40, 0.528, 0.819)],
        0.0017,
        m['run'],
        p,
      )
    rail('Return' + t, [(s * 0.85, 0.697, z) for z in steps(10, 1.787, 1.833)], 0.012, m['signal'], p)
    block('Reflector' + t, (s * 0.85, 0.637, 1.829), (0.012, 0.101, 0.123), m['lacquer'], p, 0.005)
    block('Mount' + t, (s * 0.73, 0.936, 1.949), (0.063, 0.067, 0.204), m['coat'], p, 0.027)
