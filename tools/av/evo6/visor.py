"""One long rolled hood with a recessed dash all the way across."""

from kit import rail, block, sheet
from surface import steps
from math import sin, cos, pi


def side(p, m, x, s, t):
  spine = [
    (x - s * k, y, z)
    for k, y, z in [
      (0.183, 0.151, -0.234),
      (0.154, 0.112, -0.346),
      (0.06, -0.169, -0.719),
      (0.044, -0.263, -0.861),
      (0.031, -0.347, -0.919),
      (0.022, -0.423, -0.933),
    ]
  ]
  rail('Pillar' + t, spine, 0.043, m['cloth'], p, steps=16)
  rail('Trim' + t, [(a - s * 0.032, b - 0.011, c + 0.018) for a, b, c in spine], 0.014, m['seal'], p)
  rail('Bead' + t, [(a - s * 0.021, b - 0.003, c + 0.036) for a, b, c in spine], 0.002, m['stitch'], p)


def instrument(spec, p, m, c, half):
  rows = []
  for x in steps(107, c - half, c + half):
    rise = max(0, 1 - (x / 0.255) ** 4)
    y = -0.301 + 0.091 * rise
    z = -0.552 - 0.081 * min(1, 1.55 * rise)
    rows.append(
      [
        (x, -0.33, -0.956),
        (x, y - 0.026, -0.803),
        (x, y, -0.704),
        (x, y - 0.007, z),
        (x, y - 0.156, z + 0.002),
        (x, -0.542, z - 0.015),
      ]
    )
  sheet('InstrumentPad', rows, m['seat'], p)
  block('Cassette', (0, -0.316, -0.604), (0.383, 0.194, 0.061), m['gasket'], p, 0.027)
  block('Panel', (0, -0.319, -0.581), (0.318, 0.133, 0.029), m['gloss'], p, 0.014, (-0.191, 0, 0))
  shape = [
    (0.19 * cos(a), -0.316 + 0.093 * sin(a), -0.57 + 0.012 * sin(a)) for a in steps(43, -0.54, pi + 0.54)
  ]
  rail('CowlEdge', shape, 0.011, m['trim'], p)
  for i in [-1, 1]:
    block('Pocket' + str(i), (0.185 * i, -0.38, -0.564), (0.093, 0.105, 0.126), m['seat'], p, 0.026)
