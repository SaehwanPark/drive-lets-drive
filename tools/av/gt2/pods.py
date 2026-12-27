"""Separate nacelles aligned with the two outer radiators."""

from kit import block, rail
from arches import HANDS, projector, inset, door
from surface import steps
from tunnel import mouth
from .flow import foundation, cell, turbine


def face(p, m):
  def front(x, y, d):
    return x, y, -2.202 + 0.15 * (x / 0.822) ** 4 - d

  mouth('Cooler', p, m, front, 0, 0.295, 0.836, 0.261, 0.045, lip='carbon')
  for h, k in HANDS:
    projector(p, m, h, k, (0.637, 0.696, -1.934), 0.117, 0.199, 0.979, 0.277)
    mouth('Intercooler' + k, p, m, front, h * 0.641, 0.293, 0.337, 0.267, 0.053, lip='carbon')
    rail(
      'Signal_F' + k, [front(h * x, 0.451, 0.036) for x in steps(24, 0.509, 0.776)], 0.011, m['signal'], p
    )
    rail('Blade' + k, [front(h * x, 0.132, 0.046) for x in steps(48, 0, 0.901)], 0.026, m['carbon'], p)
    for j in range(2):
      rail(
        'Canard' + k + str(j),
        [
          (h * 0.783, 0.215 + j * 0.086, -2.115),
          (h * 0.868, 0.229 + j * 0.086, -2.01),
          (h * 0.921, 0.26 + j * 0.086, -1.869),
        ],
        0.017,
        m['dark'],
        p,
      )
    for j in range(3):
      block(
        'Slots' + k + str(j),
        (h * 0.718, 0.879 - j * 0.002, -1.139 - 0.053 * j),
        (0.151, 0.037, 0.043),
        m['gloss'],
        p,
        0.016,
        (-0.227, 0, -h * 0.059),
      )
    rail(
      'Scoop' + k,
      [
        (x * h, y, z)
        for x, y, z in [
          (0.202, 0.735, -1.33),
          (0.265, 0.772, -1.136),
          (0.376, 0.784, -1.097),
          (0.273, 0.735, -1.383),
        ]
      ],
      0.022,
      m['carbon'],
      p,
    )


def side(p, m, panel):
  for h, k in HANDS:
    door(p, m, panel, h, k, -0.631, 0.269, 0.749, 0.773)
    inset(
      'Core' + k,
      p,
      m,
      lambda y, z: panel(h, y, z, 0.033),
      [(0.716, 0.472), (0.416, 0.391), (0.451, 0.586), (0.727, 0.732)],
      m['gasket'],
      0.018,
      'carbon',
    )
    block('Rock' + k, (h * 0.837, 0.139, -0.014), (0.123, 0.081, 1.522), m['carbon'], p, 0.019)
    for j in range(2):
      rail(
        'Extract' + k + str(j),
        [panel(h, 0.511 + j * 0.084, z, 0.021) for z in steps(12, 1.715, 1.914)],
        0.014,
        m['dark'],
        p,
      )


def build(p, m):
  panel, _ = foundation(p, m)
  cell(p, m)
  face(p, m)
  side(p, m, panel)
  turbine(p, m)
