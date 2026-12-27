"""Common lamp and cabin datums used by both CP9A panel prototypes."""

from math import sin, pi
from importlib import import_module
from surface import steps, mix
from kit import block, rail, mesh, sheet, lathe, material
from interior import cabin, vent
from . import face


def deflector(p, m, top):
  for n, (height, chord, z, span) in enumerate(
    [(0.957, 0.244, 1.929, 0.751), (1.123, 0.181, 2.053, 0.722)]
  ):

    def wing(u, t, side):
      y = height + 0.013 * u * u + 0.017 * t - 0.014 * sin(pi * t) + side * (0.004 + 0.011 * sin(pi * t))
      return u * span, y, z + (t - 0.5) * chord - 0.044 * u * u

    sheet(
      'Blade' + str(n),
      [
        [wing(u, t, 1) for t in steps(15)] + [wing(u, t, -1) for t in steps(15, 1, 0)]
        for u in steps(42, -1, 1)
      ],
      m['coat'],
      p,
      wrap=True,
      smooth=False,
    )
    rail('Trip' + str(n), [wing(u, 1, 1) for u in steps(50, -1, 1)], 0.0047, m['coat'], p)
  for s, t in [(-1, 'L'), (1, 'R')]:
    profile = [
      (0.935, 1.69),
      (0.972, 1.826),
      (1.115, 1.987),
      (1.169, 2.064),
      (1.166, 2.139),
      (0.949, 2.109),
      (0.878, 1.963),
      (0.884, 1.727),
    ]
    path = [
      (s * (0.771 - 0.167 * (z - 1.69) + offset), y, z) for offset in [-0.015, 0.015] for y, z in profile
    ]
    k = len(profile)
    mesh(
      'EndFence' + t,
      path,
      [tuple(range(k)), tuple(range(k, 2 * k))]
      + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)],
      m['coat'],
      p,
      closed=True,
      bevel=0.006,
    )
    block('Saddle' + t, (s * 0.71, 0.91, 1.882), (0.143, 0.062, 0.299), m['coat'], p, 0.028)
    block('Bearer' + t, (s * 0.561, 0.935, 1.897), (0.091, 0.084, 0.177), m['coat'], p, 0.031)
    lathe(
      'Pivot' + t,
      [(-0.007, 0.001), (-0.007, 0.015), (0.007, 0.015), (0.009, 0.001)],
      m['trim'],
      p,
      center=(s * 0.726, 1.113, 2.044),
      steps=24,
    )
  rail(
    'HighCase',
    [(u, 0.952 + 0.015 * cosine(u), 2.051 - 0.026 * u * u) for u in steps(26, -0.284, 0.284)],
    0.023,
    m['coat'],
    p,
  )
  rail(
    'HighStop',
    [(u, 0.952 + 0.015 * cosine(u), 2.071 - 0.026 * u * u) for u in steps(26, -0.258, 0.258)],
    0.013,
    m['stop'],
    p,
  )


def cosine(u):
  return 1 - (u / 0.284) ** 2


def ducts(p, m, top):
  def hood(x, z, d):
    u = x / top(1, z)[0]
    x, y, z = top(u, z)
    return x, y + d, z

  for s, t in [(-1, 'L'), (1, 'R')]:

    def hole(u, v, r=0, d=0.01):
      z = mix(-1.568 + r, -1.214 - r, v)
      x = mix(0.048 + r, 0.305 + 0.069 * v - r, u)
      return hood(s * x, z, d)

    for i, (r, h, key) in enumerate(
      [(-0.021, 0.007, 'coat'), (-0.004, 0.012, 'dark'), (0.006, 0.016, 'gasket')]
    ):
      sheet(
        'HoodDuct' + t + str(i),
        [[hole(u, v, r, h) for u in steps(16)] for v in steps(19)],
        m[key],
        p,
        flip=s > 0,
      )
    for i, v in enumerate(steps(9, 0.04, 0.96)):
      rail(
        'VentGrid' + t + str(i),
        [hole(u, v, 0.009, 0.018) for u in steps(14)],
        0.0025,
        m['trim'],
        p,
        steps=6,
      )
    rail(
      'Fold' + t,
      [hood(s * (0.477 + 0.174 * v), mix(-1.684, -0.976, v), 0.002) for v in steps(34)],
      0.007,
      m['coat'],
      p,
    )
    rail(
      'Bonnet' + t,
      [hood(s * (0.62 + 0.094 * v), mix(-1.684, -0.924, v), 0.002) for v in steps(38)],
      0.003,
      m['seal'],
      p,
    )
  sheet(
    'Pickup',
    [[hood(-x, z, 0.011) for x in steps(8, 0.472, 0.556)] for z in steps(17, -1.37, -1.13)],
    m['seal'],
    p,
  )


def flanks(p, m):
  for s, t in [(-1, 'L'), (1, 'R')]:
    block('Skirt' + t, (s * 0.835, 0.178, 0), (0.091, 0.104, 1.656), m['coat'], p, 0.022)
    block('SkirtStep' + t, (s * 0.851, 0.147, 0), (0.067, 0.032, 1.651), m['coat'], p, 0.012)
    block('Backer' + t, (s * 0.824, 0.877, -0.678), (0.101, 0.105, 0.156), m['gloss'], p, 0.041)
    block('Foot' + t, (s * 0.891, 0.882, -0.623), (0.141, 0.049, 0.093), m['gasket'], p, 0.021)
    block(
      'Mirror' + t, (s * 0.953, 0.944, -0.618), (0.19, 0.126, 0.152), m['coat'], p, 0.047, (0, s * 0.13, 0)
    )
    block(
      'Mask' + t, (s * 0.955, 0.943, -0.554), (0.171, 0.107, 0.039), m['gloss'], p, 0.018, (0, s * 0.13, 0)
    )
    block(
      'Reflect' + t,
      (s * 0.956, 0.943, -0.534),
      (0.153, 0.086, 0.009),
      m['lens'],
      p,
      0.004,
      (0, s * 0.13, 0),
    )
    block('Flasher' + t, (s * 0.854, 0.698, -0.945), (0.021, 0.028, 0.078), m['signal'], p, 0.01)
    for j in range(3):
      block(
        'Exit' + t + str(j),
        (s * 0.85, 0.264 + j * 0.056, -1.78),
        (0.008, 0.026, 0.122),
        m['gasket'],
        p,
        0.003,
        (-0.116, 0, 0),
      )
  block('Undertray', (0, 0.153, -0.011), (1.399, 0.071, 1.604), m['liner'], p, 0.023)
  block('Spare', (0, 0.321, 1.836), (1.504, 0.174, 0.353), m['liner'], p, 0.032)


def cockpit(spec, p, m, c, half, hood=None):
  # Continuous brow with the vents mounted above the angled centre stack.
  if hood:
    hood.instrument(spec, p, m, c, half)
  else:
    rows = []
    for u in steps(86, -1, 1):
      x = c + half * u
      y = -0.303 + 0.061 * max(0, 1 - (x / 0.309) ** 4) - 0.014 * u * u
      rows.append(
        [
          (x, y - 0.028, -0.951),
          (x, y, -0.769),
          (x, y - 0.004, -0.621),
          (x, y - 0.041, -0.54),
          (x, y - 0.183, -0.539),
          (x, y - 0.29, -0.65),
        ]
      )
    sheet('Pad', rows, m['seat'], p)
    block('Box', (c, -0.479, -0.676), (half * 2, 0.296, 0.294), m['seat'], p, 0.051)
  block('Stack', (c, -0.456, -0.539), (0.263, 0.361, 0.119), m['trim'], p, 0.034, (-0.052, 0, 0))
  for s in [-1, 1]:
    vent('Console' + str(s), p, m, c + s * 0.055, -0.335, -0.479, 0.095, 0.056)
    vent('Riser' + str(s), p, m, c + s * (half - 0.105), -0.356, -0.523, 0.093, 0.103)
  block('Buttons', (c, -0.423, -0.467), (0.218, 0.076, 0.037), m['gasket'], p, 0.008)
  block('Screen', (c - 0.027, -0.418, -0.446), (0.119, 0.036, 0.011), m['display'], p, 0.004)
  block('Radio', (c, -0.506, -0.47), (0.211, 0.049, 0.04), m['black'], p, 0.006)
  for k, x in enumerate(steps(6, -0.084, 0.084)):
    block('Tuner' + str(k), (c + x, -0.512, -0.448), (0.021, 0.013, 0.009), m['trim'], p, 0.003)
  block('Hazard', (c, -0.335, -0.446), (0.015, 0.045, 0.013), m['lacquer'], p, 0.006)
  for s in (-1, 1):
    block('Switch' + str(s), (0.25 * s, -0.292, -0.526), (0.039, 0.066, 0.042), m['seal'], p, 0.009)


def build(spec, body, p, m, variant):
  trim = import_module('evo6.' + variant) if variant in ('cups', 'prisms') else None
  if trim:
    variant = 'pocket'
  hood = import_module('evo6.' + variant) if variant in ('visor', 'pocket') else None
  assembly = {'visor': 'draft', 'pocket': 'pressing'}.get(variant, variant)
  module = import_module('evo6.' + assembly)
  top = module.build(p, m, hood is not None)
  for s in [-1, 1]:
    face.make(p, m, s, trim)
  ducts(p, m, top)
  deflector(p, m, top)
  flanks(p, m)
  if trim:
    trim.inside(p, m)
  m['fabric'] = material('BolsterBlue', 0x203865, 0.814)

  def panel(*args):
    cockpit(*args, hood=hood)

  cabin(spec, body, m, panel, 'lower', spokes=(0.163, pi - 0.163, pi * 1.5), pillar=hood)
