"""Sweep the trailing edge inboard from two short spanwise ribs."""

from kit import mount, rail, lathe, sheet
from arches import HANDS, fin
from surface import steps
from .stream import tail


def hinge(p, m):
  axis = mount('FlapPivot', (0, 1.347, 2.113), p)
  axis['openRadians'] = -0.392
  rows = []
  for x in steps(52, -0.888, 0.888):
    d = x * x
    rows.append(
      [
        (x, y - d * 0.013, z + d * 0.024)
        for y, z in [(-0.034, -0.062), (-0.02, -0.063), (0.037, 0.138), (0.028, 0.141), (-0.026, 0.003)]
      ]
    )
  sheet('UpperPlane', rows, m['carbon'], axis, wrap=True)
  for h, k in HANDS:
    fin(
      'Rib' + k,
      h * 0.889,
      0.016,
      [(-0.05, -0.069), (-0.038, -0.061), (0.039, 0.166), (0.019, 0.174), (-0.034, 0.037)],
      m['trim'],
      axis,
    )
    lathe(
      'Bearing' + k,
      [(h * 0.881, 0.006), (h * 0.881, 0.016), (h * 0.931, 0.016), (h * 0.931, 0.006)],
      m['dark'],
      p,
      axis=0,
      center=(0, 1.347, 2.113),
    )


def build(p, m, panel, at):
  tail(p, m)
  for h, k in HANDS:
    rail(
      'Spacer' + k,
      [(h * x, 0.317, 2.271 - 0.44 * x**4) for x in steps(43, 0.178, 0.737)],
      0.021,
      m['trim'],
      p,
    )
    rail(
      'Vent' + k,
      [(h * x, 0.45, 2.268 - 0.553 * x**4) for x in steps(36, 0.439, 0.747)],
      0.023,
      m['gloss'],
      p,
    )
    fin(
      'Spat' + k,
      h * 0.919,
      0.069,
      [(0.113, 0.732), (0.211, 0.498), (0.507, 0.662), (0.368, 0.781)],
      m['carbon'],
      p,
    )
    for j in range(5):
      rail(
        'Slot' + k + str(j),
        [(h * x, 0.897 - 0.011 * j, 1.816 + 0.054 * j) for x in steps(26, 0.055, 0.414)],
        0.009,
        m['carbon'],
        p,
      )
    for j in range(2):
      rail(
        'Extract' + k + str(j),
        [panel(h, 0.35 + j * 0.089, z, 0.013) for z in steps(12, 1.725, 1.995)],
        0.027,
        m['gloss'],
        p,
      )
