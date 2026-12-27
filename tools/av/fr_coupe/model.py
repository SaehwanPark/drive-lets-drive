"""Low sloping nose, long window and a distinct notch behind the rear glass."""

from importlib import import_module
from math import tau
from arches import HANDS, focus
from running import running, blade
from street import lens, registration, stitch


def dish(k, h, p, r, w, m):
  for i in range(5):
    blade(
      'Fin' + k + str(i),
      tau * (i + 0.11) / 5,
      h,
      [
        (0.04, 0.072, 0.037, 0.036, 0),
        (0.093, 0.081, 0.049, 0.021, 0.008),
        (0.147, 0.094, 0.036, 0.022, 0.011),
        (r, 0.078, 0.052, 0.024, 0.006),
      ],
      m['disc'],
      p,
      0.005,
    )


def assemble(spec, root, body, p, m, variant):
  m.update(mould=True, closure=True, blackPosts=True)
  running(spec, root, m, dish, (16, 16), studs=5, brakes=(0.14, 0.13))
  if variant in ('ledge', 'sickle'):
    panel, deck, f = import_module('fr_coupe.' + variant).shape(spec, p, m)
    for h, k in HANDS:
      lens(
        'Head_' + k,
        p,
        f,
        -1,
        0.533 * h,
        0.622,
        0.219,
        0.05,
        m['head'],
        skew=0.048 * h,
        exp=0.72,
        rim=(0.009, m['seal']),
      )
      lens('Signal_F' + k, p, f, -1, 0.764 * h, 0.651, 0.033, 0.037, m['signal'])
      lens(
        'Brake_' + k,
        p,
        f,
        1,
        0.579 * h,
        0.761,
        0.234,
        0.069,
        m['stop'],
        skew=0.036 * h,
        exp=0.54,
        rim=(0.008, m['seal']),
      )
      lens('Signal_R' + k, p, f, 1, 0.671 * h, 0.812, 0.112, 0.026, m['signal'], skew=0.016 * h, lift=0.022)
      stitch(
        'Shut' + k,
        panel,
        p,
        m,
        h,
        [(0.802, -0.818), (0.541, -0.871), (0.207, -0.823), (0.196, 0.5), (0.322, 0.572), (0.855, 0.682)],
      )
    lens('Inlet', p, f, -1, 0, 0.308, 0.448, 0.107, m['gasket'], exp=0.41)
    registration(p, m, 2.202, 0.661)
  else:
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
