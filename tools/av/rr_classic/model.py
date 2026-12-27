"""Narrow-body, rear-mounted flat six. Cup wheels and five lug bores."""

from importlib import import_module
from math import tau
from running import running, blade
from arches import HANDS, focus
from street import registration, lens


def cup(key, s, pivot, r, w, m):
  for j in range(5):
    blade(
      'Paddle' + key + str(j),
      tau * (j + 0.04) / 5,
      s,
      [
        (0.04, 0.074, 0.052, 0.033, 0),
        (0.079, 0.086, 0.076, 0.026, 0.002),
        (0.137, 0.096, 0.061, 0.027, 0.003),
        (0.188, 0.094, 0.067, 0.021, 0.002),
        (r, 0.074, 0.087, 0.019, 0),
      ],
      m['disc'],
      pivot,
      0.0035 if m.get('mould') else 0.009,
    )


def assemble(spec, root, body, p, m, variant):
  m['mould'] = variant in ('peaks', 'slope', 'short', 'bias')
  running(spec, root, m, cup, (17, 17), studs=5, brakes=(0.161, 0.15))
  if variant in ('bow', 'torches'):
    panel, deck, face = import_module('rr_classic.' + variant).shape(spec, p, m)
    high = variant == 'torches'
    for h, k in HANDS:
      lens(
        'Head_' + k,
        p,
        face,
        -1,
        h * (0.681 if high else 0.624),
        0.726 if high else 0.637,
        0.11,
        0.122,
        m['head'],
        exp=1,
        rim=(0.016, m['gasket']),
      )
      lens('Signal_F' + k, p, face, -1, h * 0.617, 0.362, 0.113, 0.037, m['signal'])
      lens(
        'Brake_' + k,
        p,
        face,
        1,
        h * 0.547,
        0.649,
        0.192,
        0.065,
        m['stop'],
        skew=0.009 * h,
        rim=(0.009, m['gasket']),
      )
      lens('Signal_R' + k, p, face, 1, h * 0.76, 0.673, 0.046, 0.051, m['signal'])
    lens('Bridge', p, face, 1, 0, 0.65, 0.437, 0.063, m['lacquer'])
    lens('Slit', p, face, -1, 0, 0.237, 0.422, 0.051, m['gasket'])
    registration(p, m, 2.091, 0.427)
  else:
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
