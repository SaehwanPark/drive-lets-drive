"""Short five-door. Faceted double blades around the hub."""

from importlib import import_module
from math import tau
from arches import focus
from running import running, blade
from street import registration
from fourdoor import preview, doors


def wheel(key, s, hub, r, w, m):
  for i in range(5):
    for tag, delta in enumerate([-1, 1]):
      blade(
        'Vane' + key + str(i) + str(tag),
        tau * i / 5,
        s,
        [
          (0.045, 0.074, 0.032, 0.02, delta * 0.019),
          (0.101, 0.088, 0.036, 0.02, delta * 0.02),
          (0.164, 0.093, 0.029, 0.018, delta * 0.043),
          (r, 0.082, 0.046, 0.023, delta * 0.055),
        ],
        m['disc' if delta < 0 else 'dark'],
        hub,
        0.003,
      )


def assemble(spec, root, body, p, m, variant):
  running(spec, root, m, wheel, (18, 18), studs=5, brakes=(0.169, 0.154))
  m.update(closure=True, mould=True)
  if variant in ('vault', 'stump'):
    panel, deck, face = import_module('awd_hatch.' + variant).shape(spec, p, m)
    preview(p, m, face, 0.874, True)
    registration(p, m, 2.109, 0.499)
    doors(p, m, panel, 0.257 if variant == 'vault' else 0.306, 1.28, -0.841, 0.834, belt_end=0.899)
  else:
    m.update(blackPosts=True, round=True, stopAt='bias')
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
