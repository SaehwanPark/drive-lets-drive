"""Assemble the 992.1 with a separate swept flap on the upper chord."""

from importlib import import_module
from kit import rail, block
from arches import HANDS
from pit import sealed
from surface import steps
from .roof import shell
from .stream import cool, dorsal
from .dash import install


def finish(spec, body, p, m, variant):
  option = import_module('gt3.' + variant)
  if hasattr(option, 'edging'):
    m['edging'] = option.edging
  if hasattr(option, 'arch'):
    m['arch'] = option.arch
  panel, at = shell(p, m)
  sealed(spec, p, m)
  cool(
    p,
    m,
    panel,
    at,
    lambda x, y, d: (
      x,
      y,
      (-2.242 if variant in ('pivot', 'link') else -2.248) + 0.219 * (x / 0.79) ** 4 - d,
    ),
  )
  dorsal(p, m, option.hinge)
  option.build(p, m, panel, at)
  install(spec, body, m, option if hasattr(option, 'panel') else None)
  for h, k in HANDS:
    rail(
      'Reverse' + k,
      [(h * x, 0.714, 2.216 - 0.32 * x**4) for x in steps(15, 0.406, 0.547)],
      0.006,
      m['reverse'],
      p,
    )
    rail(
      'HoodEdge' + k,
      [(h * x, y + 0.007, z) for x, y, z in (at(0.543, z) for z in steps(60, -2.114, -0.812))],
      0.0027,
      m['seal'],
      p,
    )
    rail(
      'SideExit' + k,
      [
        (x * h, y, z)
        for x, y, z in [(0.866, 0.128, -0.767), (0.872, 0.356, -0.758), (0.896, 0.665, -0.863)]
      ],
      0.035,
      m['carbon'],
      p,
    )
    block('Foot' + k, (h * 0.847, 0.107, 0.683), (0.123, 0.07, 0.187), m['trim'], p, 0.023)
