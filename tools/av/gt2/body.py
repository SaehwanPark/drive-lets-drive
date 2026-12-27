"""Install a stand-alone fascia on the selected 991.2 glasshouse."""

from importlib import import_module
from kit import rail, block
from surface import steps
from pit import sealed
from arches import HANDS
from .roof import shell
from .stream import channel
from .dash import install


def finish(spec, body, p, m, variant):
  option = import_module('gt2.' + variant)
  if hasattr(option, 'edging'):
    m['edging'] = option.edging
  revised = variant not in ('cells', 'bridge')
  panel, at = shell(p, m, 0.90186 if revised else 0.901)
  channel(p, m, panel, at)
  sealed(spec, p, m)
  option.build(p, m, panel, at)
  install(spec, body, m, option if hasattr(option, 'panel') else None)
  for h, k in HANDS:
    if not revised:
      rail(
        'Reverse' + k,
        [(x * h, 0.681, 2.298 - 0.219 * (x / 0.805) ** 4) for x in steps(15, 0.311, 0.414)],
        0.007,
        m['reverse'],
        p,
      )
    rail(
      'Screen' + k,
      [(x * h, y + 0.007, z) for x, y, z in (at(0.475, z) for z in steps(55, -2.122, -0.754))],
      0.003,
      m['seal'],
      p,
    )
    block('Knife' + k, (h * 0.835, 0.117, -0.008), (0.103, 0.043, 1.513), m['carbon'], p, 0.018)
    for j in range(3):
      rail(
        'Scavenge' + k + str(j),
        [panel(h, 0.481 + j * 0.037, z, 0.008) for z in steps(14, 1.693, 1.888)],
        0.011,
        m['carbon'],
        p,
      )
