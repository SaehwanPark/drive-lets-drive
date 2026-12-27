"""Large saloon. A curved spoke spreads into the satin rim."""

from importlib import import_module
from math import tau
from arches import focus
from running import running, blade
from street import registration
from fourdoor import preview, doors


def wheel(key, s, hub, r, w, m):
  for i in range(6):
    blade(
      'Arc' + key + str(i),
      tau * i / 6,
      s,
      [
        (0.043, 0.077, 0.058, 0.02, 0),
        (0.099, 0.09, 0.063, 0.023, 0.012),
        (0.168, 0.091, 0.049, 0.021, 0.023),
        (r, 0.076, 0.065, 0.021, 0.028),
      ],
      m['disc'],
      hub,
      0.008,
    )


def assemble(spec, root, body, p, m, variant):
  running(spec, root, m, wheel, (17, 17), studs=5, brakes=(0.151, 0.14))
  m.update(closure=True, mould=True)
  if variant in ('salon', 'wedge'):
    panel, deck, face = import_module('ff_exec.' + variant).shape(spec, p, m)
    preview(p, m, face, 0.895, False)
    registration(p, m, 2.327, 0.752)
    doors(p, m, panel, 0.334 if variant == 'salon' else 0.428, 1.38, -0.894, 0.879, belt_end=0.925)
  else:
    m.update(blackPosts=True, round=True, stopAt='bias')
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
