"""Nordschleife V4 sprint prototype. All stations in metres from the game datum."""

from math import tau
from importlib import import_module
from kit import material, lathe, block
from arches import focus
from running import running, blade


def wheel(key, s, hub, rim, w, m):
  off = w * 0.914
  for j in range(12):
    blade(
      'Arc' + key + str(j),
      j * tau / 12,
      s,
      [
        (0.036, off - 0.028, 0.018, 0.02, 0),
        (0.082, off - 0.018, 0.022, 0.018, 0.004),
        (0.144, off - 0.007, 0.018, 0.021, 0.009),
        (0.189, off + 0.003, 0.019, 0.017, 0.013),
        (rim - 0.005, off - 0.005, 0.032, 0.016, 0.009),
      ],
      m['graphite'],
      hub,
      0.0019,
    )
  for label, shape, finish, n in [
    (
      'Centre',
      [(off - 0.021, 0.012), (off, 0.013), (off + 0.005, 0.031), (off - 0.013, 0.034)],
      'dark',
      12,
    ),
    (
      'Lock',
      [(off + 0.007, 0.028), (off + 0.007, 0.03), (off + 0.003, 0.034), (off + 0.003, 0.027)],
      'hot' if s < 0 else 'cool',
      48,
    ),
    (
      'Key',
      [(off - 0.009, 0.005), (off + 0.004, 0.005), (off + 0.004, 0.012), (off - 0.009, 0.013)],
      'rim',
      12,
    ),
    ('Bead', [(w * 0.941, 0.233), (w * 0.985, 0.236), (w * 0.986, 0.239), (w * 0.948, 0.241)], 'gloss', 96),
    ('Code', [(w * 0.996, 0.29), (w * 1.001, 0.291), (w * 1.001, 0.294), (w * 0.994, 0.295)], 'amber', 96),
  ]:
    lathe(label + key, [(s * x, y) for x, y in shape], m[finish], hub, steps=n)


def assemble(spec, root, body, p, m, variant):
  m.update(
    carbon=material('Weave', 0x1B2229, 0.34, 0.48),
    graphite=material('Magnesium', 0x323739, 0.32, 0.72),
    pearl=material('CeramicWhite', 0xE0E3DF, 0.215, 0.38),
    hot=material('Vermilion', 0xE33C26, 0.26, 0.23),
    cool=material('Cerulean', 0x009BD6, 0.33, 0.28),
    amber=material('Code', 0xCDAB52, 0.44, 0.12),
    hide=material('Grip', 0x0D0F10, 0.87),
    mesh=material('Mesh', 0x0E1319, 0.52, 0.39),
    spine=material('Steel', 0x50565B, 0.19, 0.72),
    ice=material('Instrument', 0xF2FCFF, 0.24, 0.08, 0xC1E4FF),
  )
  if variant in ('fillet', 'sweep', 'shield', 'hooded'):
    p['trim'] = 'sweep' if variant == 'sweep' else 'fillet'
  running(spec, root, m, wheel, (18, 18), studs=0, brakes=(0.178, 0.173), slick=True)
  block('Registration', (0, 0.337, 2.152), (0.216, 0.052, 0.005), m['carbon'], p, 0.001)
  if variant in ('ravine', 'sail'):
    import_module('evo.' + variant).build(p, m)
  else:
    from .body import finish

    finish(spec, body, p, m, variant)
  focus(p)
