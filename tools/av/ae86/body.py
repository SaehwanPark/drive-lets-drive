from importlib import import_module
from math import pi
from kit import block, rail, lathe
from interior import cabin
from . import fascia, dash


def assemble(spec, body, p, m, variant):
  forms = ('skin', 'press')
  module = import_module('ae86.' + variant)
  profile = module if variant in forms else import_module('ae86.' + getattr(module, 'base', 'press'))
  if variant in forms:
    profile.build(p, m)
  else:
    profile.build(p, m, module)
  fascia.build(p, m, getattr(module, 'device', None))
  if hasattr(module, 'fixed'):
    module.fixed(p, m)
  block('Pan', (0, 0.206, 0.01), (0.822, 0.066, 3.661), m['liner'], p, 0.027)
  block('Transom', (0, 0.294, -0.026), (1.438, 0.281, 1.596), m['liner'], p, 0.052)
  for s, t in [(-1, 'L'), (1, 'R')]:
    block(
      'MirrorBase' + t,
      (s * 0.757, 0.896, -0.541),
      (0.079, 0.132, 0.135),
      m['gasket'],
      p,
      0.026,
      (-0.414, 0, 0),
    )
    rail('Arm' + t, [(s * 0.733, 0.856, -0.583), (s * 0.848, 0.887, -0.56)], 0.029, m['seal'], p)
    block(
      'Mirror' + t,
      (s * 0.857, 0.931, -0.555),
      (0.193, 0.115, 0.119),
      m['black'],
      p,
      0.028,
      (0, s * 0.16, 0),
    )
    block(
      'MirrorFace' + t,
      (s * 0.864, 0.93, -0.500),
      (0.175, 0.098, 0.016),
      m['lens'],
      p,
      0.007,
      (0, s * 0.16, 0),
    )
    block('Rocker' + t, (s * 0.743, 0.208, 0), (0.06, 0.083, 1.581), m['dark'], p, 0.018)
    lathe(
      'Flange' + t,
      [(-0.021, 0.0001), (-0.017, 0.013), (0.003, 0.013), (0.004, 0.001)],
      m['foil'],
      p,
      center=(s * 0.782, 0.712, 0.474),
      steps=20,
    )
  cabin(
    spec,
    body,
    m,
    getattr(module, 'panel', dash.panel),
    'lower',
    spokes=(0.145, pi - 0.145, 1.5 * pi),
    pillar=module if hasattr(module, 'side') else dash,
  )
