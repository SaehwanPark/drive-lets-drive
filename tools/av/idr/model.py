"""2019 Nordschleife electric prototype, drawn at full scale."""

from math import tau
from importlib import import_module
from kit import material, lathe, block
from arches import focus
from running import running, blade


def wheel(key, s, hub, rim, w, m):
  face = w * 0.918
  for i in range(10):
    blade(
      'Socket' + key + str(i),
      i * tau / 10,
      s,
      [
        (0.041, face - 0.025, 0.022, 0.031, 0),
        (0.086, face - 0.011, 0.029, 0.035, 0.003),
        (0.154, face - 0.002, 0.022, 0.032, 0.008),
        (0.218, face + 0.003, 0.024, 0.024, 0.011),
        (rim - 0.003, face + 0.001, 0.042, 0.023, 0.012),
      ],
      m['graphite'],
      hub,
      0.0025,
    )
  for name, shape, mat, n in [
    (
      'Hatch',
      [(face - 0.026, 0.007), (face + 0.003, 0.008), (face + 0.005, 0.037), (face - 0.006, 0.041)],
      'rim',
      12,
    ),
    (
      'Crown',
      [(face - 0.005, 0.039), (face + 0.008, 0.04), (face + 0.008, 0.047), (face - 0.012, 0.05)],
      'gloss',
      48,
    ),
    ('Retainer', [(face, 0.007), (face + 0.012, 0.008), (face + 0.012, 0.017), (face, 0.018)], 'foil', 12),
    ('Line', [(w * 0.967, 0.265), (w * 1.002, 0.266), (w * 1.003, 0.271), (w * 0.97, 0.272)], 'aqua', 96),
    ('SeatLip', [(w * 0.956, 0.235), (w * 0.96, 0.241), (w * 0.96, 0.243), (w * 0.917, 0.242)], 'dark', 96),
  ]:
    lathe(name + key, [(s * x, y) for x, y in shape], m[mat], hub, steps=n)


def assemble(spec, root, body, p, m, variant):
  m.update(
    carbon=material('Carbon', 0x222930, 0.25, 0.38),
    graphite=material('Graphite', 0x343C48, 0.26, 0.75),
    aqua=material('Aqua', 0x26ACB6, 0.45, 0.05),
    satin=material('Smoke', 0x101921, 0.39, 0.14),
    ice=material('ColdLens', 0xF2FBFF, 0.19, 0.18, 0xCBDCFE),
    hide=material('Aramid', 0x101114, 0.84),
    led=material('LightGuide', 0xCFE8FC, 0.13, 0.13, 0xB0DDFF),
  )
  running(spec, root, m, wheel, (18, 18), studs=0, brakes=(0.176, 0.174), slick=True)
  # Recessed attachment guide. Competition numbers stay off both views.
  block('Registration', (0, 0.283, 2.035), (0.226, 0.065, 0.006), m['carbon'], p, 0.001)
  if variant in ('keel', 'channel'):
    import_module('idr.' + variant).build(p, m)
  else:
    from .body import finish

    finish(spec, body, p, m, variant)
  focus(p)
