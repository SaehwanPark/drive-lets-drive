"""Short hatch with two-piece tailgate, four-stud wheels and flush lenses."""

from math import tau
from importlib import import_module
from arches import focus, HANDS
from running import blade, running
from street import lens, registration


def disk(key, s, hub, r, w, m):
  for j in range(7):
    blade(
      'Petal' + key + str(j),
      tau * j / 7,
      s,
      [
        (0.042, 0.082, 0.034, 0.021, 0),
        (0.096, 0.087, 0.054, 0.019, 0.005),
        (r - 0.023, 0.082, 0.041, 0.022, 0.009),
        (r, 0.071, 0.036, 0.021, 0.011),
      ],
      m['disc'],
      hub,
      0.005,
    )


def assemble(spec, root, body, p, m, variant):
  running(spec, root, m, disk, (15, 15), studs=4, brakes=(0.129, 0.12))
  if variant in ('quarter', 'brow'):
    panel, deck, face = import_module('ff_compact.' + variant).shape(spec, p, m)
    compact = variant == 'brow'
    for h, k in HANDS:
      lens(
        'Head_' + k,
        p,
        face,
        -1,
        h * 0.548,
        0.614 if compact else 0.64,
        0.163,
        0.059 if compact else 0.073,
        m['head'],
        skew=0.015 * h,
        rim=(0.01, m['gasket']),
      )
      lens('Signal_F' + k, p, face, -1, h * 0.747, 0.637, 0.046, 0.062, m['signal'])
      lens('Brake_' + k, p, face, 1, h * 0.568, 0.706, 0.179, 0.066, m['stop'], rim=(0.008, m['seal']))
      lens('Signal_R' + k, p, face, 1, h * 0.67, 0.808, 0.087, 0.032, m['signal'])
    lens('Mouth', p, face, -1, 0, 0.331, 0.439, 0.087, m['gasket'], slope=0.0)
    registration(p, m, 1.99, 0.731)
  else:
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
