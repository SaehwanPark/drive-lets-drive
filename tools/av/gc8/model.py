"""GF four-door, 1:1 guide. Positive Z points towards the boot."""

from importlib import import_module
from math import tau
from kit import block, lathe
from running import running, blade
from interior import cabin


def face(key, s, hub, radius, w, m):
  # Six narrow cast branches, the bead seat is 16 inches.
  for i in range(6):
    a = tau * (i + 0.5) / 6
    blade(
      'Branch' + key + str(i),
      a,
      s,
      [
        (0.044, 0.081, 0.051, 0.022, 0),
        (0.065, 0.088, 0.046, 0.024, 0),
        (0.119, 0.094, 0.032, 0.019, 0),
        (0.173, 0.094, 0.033, 0.022, 0),
        (0.206, 0.088, 0.062, 0.022, 0),
      ],
      m['rim'],
      hub,
      0.003,
    )


def fixture(parent, m):
  for s, name, y in [(-1, 'Chin', 0.451), (1, 'Apron', 0.515)]:
    block(name, (0, y, 1.922 * s), (1.624, 2 * (y - 0.152), 0.506), m['coat'], parent, 0.076)
  for s, label in [(-1, 'L'), (1, 'R')]:
    block('Head_' + label, (s * 0.515, 0.607, -2.145), (0.37, 0.146, 0.068), m['head'], parent, 0.027)
    block('Signal_F' + label, (s * 0.71, 0.594, -2.115), (0.092, 0.115, 0.098), m['signal'], parent, 0.022)
    block('Signal_R' + label, (s * 0.67, 0.624, 2.166), (0.171, 0.046, 0.027), m['signal'], parent, 0.008)
    block('Brake_' + label, (s * 0.532, 0.718, 2.151), (0.462, 0.121, 0.063), m['stop'], parent, 0.026)
    block(
      'Pylon' + label,
      (s * 0.608, 0.994, 1.972),
      (0.093, 0.313, 0.274),
      m['coat'],
      parent,
      0.04,
      (-0.23, 0, 0),
    )
  block('Grille', (0, 0.622, -2.169), (0.639, 0.111, 0.022), m['gasket'], parent, 0.009)
  block('Mouth', (0, 0.313, -2.16), (0.846, 0.21, 0.047), m['seal'], parent, 0.02)
  block('Foil', (0, 1.135, 2.036), (1.393, 0.069, 0.24), m['coat'], parent, 0.03)
  block('StopBar', (0, 1.133, 2.152), (0.482, 0.027, 0.013), m['stop'], parent, 0.004)
  block('Registration', (0, 0.353, 2.172), (0.33, 0.165, 0.008), m['disc'], parent, 0.003)


def fog(p, m, s):
  lathe(
    'Well' + str(s),
    [(-0.067, 0.125), (-0.067, 0.109), (-0.015, 0.078), (0.015, 0.094), (-0.021, 0.129)],
    m['dark'],
    p,
    axis=2,
    center=(s * 0.601, 0.329, -2.124),
  )
  block('Spot' + str(s), (s * 0.601, 0.329, -2.165), (0.129, 0.131, 0.027), m['lens'], p, 0.013)


def assemble(spec, root, body, coach, m, variant):
  running(spec, root, m, face, (16, 16), brakes=(0.147, 0.133))
  if variant in ('sash', 'shoulder'):
    fixture(coach, m)
    import_module('gc8.' + variant).build(coach, m)
  else:
    from .complete import finish

    dash = finish(coach, m, variant)
    pillar = import_module('gc8.' + variant) if variant in ('press', 'frame') else None
    if variant in ('arch', 'saddle', 'cove', 'jewel', 'hem', 'inlay'):
      from . import press as pillar
    cabin(spec, body, m, dash, 'lower', spokes=(0.23, 2.9124, 4.7124), pillar=pillar)
