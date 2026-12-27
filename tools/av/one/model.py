"""Race Plus. Only wheel kinematics and the crew datum come from the preset."""

from importlib import import_module
from math import tau
from kit import block, lathe, material
from arches import focus
from running import blade, running


def forged(key, s, hub, rim, w, m):
  face = 0.933 * w

  def turn(tag, shape, finish, steps=96):
    lathe(tag + key, [(s * (face + dx), r) for dx, r in shape], m[finish], hub, steps=steps)

  turn(
    'FlowCover',
    [
      (-0.017, rim - 0.006),
      (-0.009, rim - 0.011),
      (0.004, rim - 0.043),
      (0.007, rim - 0.053),
      (0.004, rim - 0.059),
      (-0.008, rim - 0.055),
      (-0.015, rim - 0.019),
    ],
    'carbon',
  )
  turn(
    'Lip',
    [(-0.004, rim - 0.011), (-0.001, rim - 0.012), (-0.001, rim - 0.008), (-0.004, rim - 0.007)],
    'foil',
  )
  for j in range(10):
    a = tau * j / 10
    blade(
      'Yoke' + key + str(j),
      a,
      s,
      [
        (0.043, face - 0.042, 0.026, 0.022, 0),
        (0.075, face - 0.02, 0.028, 0.023, -0.007),
        (0.095, face - 0.009, 0.024, 0.022, -0.01),
        (0.183, face - 0.005, 0.015, 0.02, 0.009),
        (rim - 0.035, face - 0.011, 0.029, 0.015, 0.021),
      ],
      m['dark'],
      hub,
      0.0024,
    )
    blade(
      'Tip' + key + str(j),
      a,
      s,
      [
        (0.124, face - 0.02, 0.009, 0.019, -0.005),
        (0.173, face - 0.018, 0.012, 0.018, -0.026),
        (rim - 0.029, face - 0.009, 0.018, 0.012, -0.035),
      ],
      m['rim'],
      hub,
      0.0019,
    )
  turn(
    'Clamp', [(-0.077, 0.01), (-0.008, 0.01), (0.001, 0.041), (-0.017, 0.051), (-0.045, 0.059)], 'dark', 12
  )
  turn('Ring', [(-0.003, 0.034), (0.002, 0.034), (0.003, 0.039), (-0.006, 0.043)], 'copper')
  turn(
    'Nut', [(-0.013, 0.004), (0.003, 0.005), (0.005, 0.019), (-0.003, 0.031), (-0.015, 0.032)], 'alloy', 12
  )


def assemble(spec, root, body, p, m, variant):
  m.update(
    carbon=material('Carbon', 0x1B2026, 0.37, 0.42),
    alloy=material('Aluminium', 0x838991, 0.29, 0.76),
    copper=material('Copper', 0xEA6225, 0.25, 0.65),
    warm=material('Exhaust', 0x65503C, 0.26, 0.74),
    blade=material('Graphite', 0x262930, 0.28, 0.53),
    line=material('Ray', 0xC8F6FF, 0.11, 0.09, 0xADD8ED),
    weave=material('Basket', 0x323842, 0.64, 0.16),
  )
  running(spec, root, m, forged, (19, 20), studs=0, brakes=(0.199, 0.19))
  block('Registration', (0, 0.511, 2.327), (0.432, 0.097, 0.006), m['gasket'], p, 0.002)
  if variant in ('valley', 'beacons'):
    import_module('one.' + variant).study(p, m)
  else:
    from .body import finish

    finish(spec, body, p, m, variant)
  focus(p)
