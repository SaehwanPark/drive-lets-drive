"""Wrap a single grille around the leading edge. Split the flow with deep piers."""

from kit import block, rail, sheet, lathe
from arches import HANDS
from surface import steps
from .stream import back


def build(p, m, panel, at):
  def line(x, y, d):
    return x, y, -2.236 + 0.212 * (x / 0.811) ** 4 - d

  grid = [
    [line(x, y, 0.005) for x in steps(64, -0.765 + (y - 0.292) ** 2, 0.765 - (y - 0.292) ** 2)]
    for y in steps(24, 0.145, 0.433)
  ]
  sheet('Bay', grid, m['gloss'], p, flip=True)
  for h, k in HANDS:
    for j, x in enumerate((0.42, 0.763)):
      rail(
        'Bridge' + k + str(j),
        [line(h * (x + (y - 0.29) * 0.109), y, 0.013) for y in steps(10, 0.134, 0.435)],
        0.029,
        m['coat'],
        p,
      )
    for j in range(9):
      x = 0.052 + j * 0.084
      rail(
        'Duct' + k + str(j), [line(h * x, y, 0.023) for y in steps(12, 0.155, 0.417)], 0.008, m['trim'], p
      )
    for j in range(2):
      rail(
        'Dive' + k + str(j),
        [line(h * x, 0.225 + 0.09 * j + 0.26 * (x - 0.738), 0.029) for x in steps(29, 0.746, 0.877)],
        0.014,
        m['gloss'],
        p,
      )
    rail('Signal_F' + k, [line(h * x, 0.461, 0.025) for x in steps(27, 0.506, 0.713)], 0.01, m['signal'], p)
    for j in range(3):
      rail(
        'ArchFin' + k + str(j),
        [panel(h, 0.46 + j * 0.051, z, 0.017) for z in steps(29, -1.821, -1.699)],
        0.011,
        m['carbon'],
        p,
      )
  for n, y, kind in [('Strip', 0.435, 'coat'), ('Lip', 0.132, 'carbon')]:
    rail(n, [line(x, y, 0.012) for x in steps(80, -0.867, 0.867)], 0.026, m[kind], p)
  back(p, m)
  block('Scoop', (0, 0.852, 1.783), (0.948, 0.049, 0.245), m['carbon'], p, 0.023)
  for j in range(5):
    rail(
      'AirSlot' + str(j),
      [(x, 0.873, 1.71 + j * 0.042) for x in steps(12, -0.394, 0.394)],
      0.009,
      m['trim'],
      p,
    )
  for h, k in HANDS:
    for i in range(3):
      lathe(
        'Anchor' + k + str(i),
        [(-0.029, 0.001), (-0.029, 0.017), (0.029, 0.017), (0.029, 0.001)],
        m['rim'],
        p,
        axis=0,
        center=(h * 0.477, 0.943 + 0.091 * i, 1.904 + 0.046 * i),
      )
    rail(
      'Diffuser' + k,
      [(x * h, 0.173, 2.223 - 0.201 * (x / 0.8) ** 4) for x in steps(31, 0.201, 0.78)],
      0.042,
      m['carbon'],
      p,
    )
