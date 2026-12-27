from importlib import import_module
from math import tau
from kit import lathe, material
from arches import focus
from running import blade, running


def wheel(key, s, hub, rim, w, m):
  def turn(label, rows, kind, steps=84):
    lathe(label + key, [(s * x, r) for x, r in rows], m[kind], hub, steps=steps)

  face = 0.93 * w
  if key.startswith('R'):
    turn(
      'DiscCover',
      [
        (face - 0.019, rim - 0.009),
        (face + 0.003, rim - 0.019),
        (face + 0.006, rim - 0.028),
        (face + 0.006, 0.087),
        (face - 0.012, 0.076),
      ],
      'gloss',
    )
    turn(
      'Band',
      [(face + 0.004, 0.183), (face + 0.008, 0.186), (face + 0.008, 0.196), (face + 0.004, 0.199)],
      'alloy',
    )
    for j in range(12):
      blade(
        'Vent' + key + str(j),
        j * tau / 12,
        s,
        [(0.082, face + 0.009, 0.011, 0.007, 0), (0.145, face + 0.01, 0.017, 0.007, 0.017)],
        m['dark'],
        hub,
        0.001,
      )
  else:
    for i in range(5):
      for k, d in enumerate((-1, 1)):
        blade(
          'Spoke' + key + str(i) + str(k),
          i * tau / 5,
          s,
          [
            (0.046, face - 0.011, 0.022, 0.032, 0.011 * d),
            (0.086, face - 0.004, 0.019, 0.038, 0.013 * d),
            (0.172, face + 0.005, 0.017, 0.034, 0.038 * d),
            (rim - 0.004, face - 0.002, 0.024, 0.041, 0.065 * d),
          ],
          m['alloy'],
          hub,
        )
  turn(
    'HubRing',
    [(face - 0.044, 0.033), (face + 0.008, 0.036), (face + 0.01, 0.058), (face - 0.025, 0.074)],
    'alloy',
  )
  turn(
    'CentreLock',
    [(face - 0.023, 0.009), (face + 0.02, 0.012), (face + 0.023, 0.033), (face - 0.006, 0.037)],
    'gloss',
    12,
  )
  turn(
    'Safety',
    [(face + 0.014, 0.002), (face + 0.024, 0.003), (face + 0.024, 0.011), (face + 0.014, 0.013)],
    'foil',
    20,
  )


def assemble(spec, root, body, p, m, variant):
  m.update(
    alloy=material('Anodized', 0xB38A53, 0.26, 0.78), carbon=material('Carbon', 0x22242A, 0.24, 0.36)
  )
  running(spec, root, m, wheel, (20, 21), studs=0, brakes=(0.205, 0.195))
  if variant in ('roof', 'flow', 'stream', 'pods'):
    import_module('gt3.' + variant).build(p, m)
    focus(p)
    return
  from .body import finish

  finish(spec, body, p, m, variant)
  focus(p)
