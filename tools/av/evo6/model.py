"""CP9A street GSR 5MT. Metres from road plane, front toward negative Z."""

from importlib import import_module
from math import tau
from running import running, blade


def face(key, s, hub, radius, w, m):
  # Fifteen pale, slightly dished spokes, single web at the tyre side.
  for j in range(15):
    a = (j + 0.5) * tau / 15
    blade(
      'Rib' + key + str(j),
      a,
      s,
      [
        (0.054, 0.090, 0.020, 0.017, 0),
        (0.078, 0.098, 0.023, 0.020, 0),
        (0.141, 0.103, 0.017, 0.023, 0),
        (0.189, 0.102, 0.016, 0.019, 0),
        (0.215, 0.089, 0.029, 0.019, 0),
      ],
      m['rim'],
      hub,
      0.0026,
    )


def assemble(spec, root, body, coach, m, variant):
  running(spec, root, m, face, (17, 17), brakes=(0.160, 0.15))
  if variant in ('split', 'rounding'):
    import_module('evo6.' + ('charge' if variant == 'split' else 'wake')).build(coach, m, True)
  elif variant in ('charge', 'wake'):
    import_module('evo6.' + variant).build(coach, m)
  else:
    from .complete import build

    build(spec, body, coach, m, variant)
