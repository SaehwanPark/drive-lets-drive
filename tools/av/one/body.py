"""An undercut side channel between the wheel wells and a separate upper canopy."""

from kit import block, rail
from arches import HANDS, fin, canopy, monocoque
from surface import steps
from .skin import patch, crown
from importlib import import_module


def hull(p, m):
  def side(y, z, crest, d):
    a = crest - y
    waist = max(0, 1 - ((z - 0.163) / 0.937) ** 2)
    return (
      d * (1 - max(0, 1 - a / 0.158) ** 2)
      - (0.105 * waist + 0.043) * max(0, min(1, (a - 0.143) / 0.286)) ** 1.62
    )

  def curve(z):
    return 0.226 * max(0, (-1.802 - z) / 0.543) ** 2 - 0.153 * max(0, (z - 1.77) / 0.53) ** 2

  sides, top = monocoque(
    p,
    m,
    (-1.31, 1.41),
    0.412,
    [
      (-2.345, 0.378, 0.475, 0.824, 0.343, 0.036),
      (-2.284, 0.431, 0.528, 0.856, 0.411, 0.035),
      (-2.147, 0.497, 0.597, 0.898, 0.485, 0.045),
      (-1.938, 0.534, 0.662, 0.919, 0.587, 0.061),
      (-1.807, 0.557, 0.709, 0.93, 0.638, 0.061),
      (-1.607, 0.582, 0.779, 0.94, 0.728, 0.057),
      (-1.455, 0.595, 0.802, 0.945, 0.785, 0.055),
      (-1.284, 0.604, 0.807, 0.947, 0.789, 0.054),
      (-1.174, 0.613, 0.801, 0.943, 0.781, 0.053),
      (-0.958, 0.648, 0.759, 0.908, 0.703, 0.058),
      (-0.789, 0.676, 0.71, 0.86, 0.663, 0.052),
      (-0.441, 0.689, 0.728, 0.854, 0.694, 0.047),
      (-0.092, 0.699, 0.748, 0.859, 0.708, 0.044),
      (0.301, 0.741, 0.759, 0.869, 0.724, 0.041),
      (0.678, 0.771, 0.804, 0.892, 0.759, 0.044),
      (1.036, 0.8, 0.876, 0.931, 0.795, 0.049),
      (1.281, 0.801, 0.906, 0.946, 0.843, 0.055),
      (1.482, 0.789, 0.895, 0.949, 0.82, 0.056),
      (1.687, 0.754, 0.868, 0.933, 0.8, 0.056),
      (1.842, 0.718, 0.792, 0.914, 0.719, 0.048),
      (2.049, 0.676, 0.732, 0.892, 0.664, 0.044),
      (2.242, 0.645, 0.689, 0.856, 0.595, 0.043),
      (2.3, 0.616, 0.651, 0.829, 0.568, 0.045),
    ],
    side,
    curve,
    0.131,
  )
  return sides, top


def glass(p, m):
  canopy(
    p,
    m,
    [
      (-1.018, 0.62, 0.603, 0.024),
      (-0.856, 0.731, 0.672, 0.044),
      (-0.466, 0.939, 0.624, 0.059),
      (-0.163, 1.087, 0.573, 0.058),
      (0.095, 1.151, 0.537, 0.046),
      (0.278, 1.158, 0.521, 0.041),
      (0.591, 1.137, 0.491, 0.04),
      (0.982, 1.064, 0.457, 0.039),
      (1.47, 0.907, 0.438, 0.043),
      (1.972, 0.679, 0.353, 0.039),
    ],
    [
      (-1.018, 0.591, 0.709),
      (-0.551, 0.662, 0.794),
      (0.053, 0.699, 0.806),
      (0.442, 0.727, 0.789),
      (0.899, 0.767, 0.751),
      (1.431, 0.805, 0.618),
      (1.972, 0.637, 0.594),
    ],
    [],
    [
      [
        (-0.804, 0.336, 0.478),
        (-0.62, 0.158, 0.821),
        (-0.166, 0.086, 0.923),
        (0.188, 0.068, 0.93),
        (0.436, 0.069, 0.905),
        (0.757, 0.103, 0.756),
        (0.976, 0.151, 0.583),
        (1.166, 0.208, 0.271),
      ]
    ],
    [
      (-1.018, -0.947, 'gasket'),
      (-0.947, 0.021, 'glass'),
      (0.021, 0.469, 'coat'),
      (0.469, 1.972, 'carbon'),
    ],
    0.012,
  )
  # Radiused inlet with a dark tunnel, running into the dorsal fin.
  if p.get('finish'):
    from .repair import box

    box(p, m)
  else:
    fin(
      'Inlet',
      0,
      0.32,
      [
        (1.119, 0.109),
        (1.15, 0.063),
        (1.259, 0.052),
        (1.261, 0.155),
        (1.244, 0.395),
        (1.148, 0.859),
        (1.031, 1.028),
        (0.991, 0.976),
      ],
      m['carbon'],
      p,
      0.028,
    )
  block('Throat', (0, 1.197, 0.052), (0.257, 0.081, 0.038), m['gasket'], p, 0.017, (-0.138, 0, 0))
  rail(
    'Mouth',
    [(x, 1.236 - 0.005 * (x / 0.126) ** 4, 0.032) for x in steps(16, -0.121, 0.121)],
    0.006,
    m['alloy'],
    p,
  )
  fin(
    'Dorsal',
    0,
    0.027,
    [(0.706, 1.945), (0.725, 2.001), (1.101, 1.895), (1.211, 0.531), (1.14, 0.469)],
    m['carbon'],
    p,
    0.005,
  )
  for s, k in HANDS:
    # Elevated heat outlets either side of the spine.
    for j in range(5):
      z = 1.129 + 0.152 * j
      y = 1.023 - 0.047 * j - 0.0025 * j * j
      fin(
        'Cool' + k + str(j),
        s * (0.256 - 0.014 * j),
        0.316 - 0.019 * j,
        [(y - 0.051, z + 0.076), (y + 0.007, z - 0.046), (y + 0.022, z - 0.04), (y - 0.009, z + 0.063)],
        m['blade'],
        p,
        0.006,
      )
    rail(
      'Spine' + k,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.155, 1.147, 0.382),
          (0.149, 1.125, 0.602),
          (0.132, 1.06, 0.947),
          (0.083, 0.926, 1.412),
          (0.041, 0.759, 1.816),
        ]
      ],
      0.009,
      m['rim'],
      p,
    )


def bodywork(p, m, sides, top):
  for s, k in HANDS:
    at = crown(top, s)
    panel = lambda y, z, d: sides(s, y, z, d)
    # Deep scoops low down, disappearing into the door undercut.
    if p.get('finish'):
      from .repair import side

      side(p, m, k, s, sides)
    else:
      patch(
        'Rocker' + k,
        p,
        panel,
        [
          (0.166, -0.787),
          (0.263, -0.853),
          (0.311, -0.748),
          (0.276, -0.44),
          (0.292, 0.32),
          (0.511, 0.923),
          (0.195, 0.937),
          (0.127, 0.779),
        ],
        m['carbon'],
        (s, 0, 0),
        m['gloss'],
        0.008,
      )
    patch(
      'Inlet' + k,
      p,
      panel,
      [(0.297, -0.751), (0.424, -0.808), (0.426, -0.596), (0.311, -0.262)],
      m['gasket'],
      (s, 0, 0),
      m['carbon'],
      0.009,
    )
    rail(
      'Threshold' + k,
      [sides(s, 0.138 + 0.042 * t * t, -0.867 + 1.78 * t, 0.028) for t in steps(34)],
      0.032,
      m['carbon'],
      p,
    )
    rail(
      'Parting' + k,
      [
        sides(s, y, z, 0.003)
        for y, z in [
          (0.634, -0.738),
          (0.582, -0.72),
          (0.443, -0.571),
          (0.232, -0.497),
          (0.211, 0.514),
          (0.277, 0.618),
          (0.474, 0.654),
          (0.687, 0.607),
          (0.711, 0.56),
        ]
      ],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'Flash' + k,
      [sides(s, 0.265 + 0.023 * t, -0.559 + 1.29 * t, 0.009) for t in steps(19)],
      0.005,
      m['copper'],
      p,
    )
    rail('Catch' + k, [sides(s, 0.665, 0.375 + 0.135 * t, 0.011) for t in steps(7)], 0.012, m['trim'], p)
    rail(
      'Arm' + k,
      [(s * 0.814, 0.689, -0.508), (s * 0.962, 0.887, -0.601), (s * 1.016, 0.909, -0.608)],
      0.019,
      m['carbon'],
      p,
    )
    block(
      'Mirror' + k,
      (s * 1.03, 0.933, -0.635),
      (0.187, 0.095, 0.122),
      m['coat'],
      p,
      0.042,
      (0.045, s * -0.209, s * 0.148),
    )
    block(
      'MirrorGlass' + k,
      (s * 1.023, 0.932, -0.573),
      (0.139, 0.059, 0.014),
      m['lens'],
      p,
      0.005,
      (0.045, s * -0.209, s * 0.148),
    )
    patch(
      'Cove' + k,
      p,
      at,
      [
        (0.001, -1.914),
        (0.249, -1.841),
        (0.462, -1.655),
        (0.525, -1.333),
        (0.533, -1.025),
        (0.002, -1.073),
      ],
      m['carbon'],
      (0, 1, 0),
      m['gasket'],
      0.004,
    )
    for j in range(3):
      rail(
        'Strake' + k + str(j),
        [at(0.105 + j * 0.109, -1.693 + 0.172 * j + 0.389 * t, 0.024) for t in steps(10)],
        0.007,
        m['blade'],
        p,
      )
    rail(
      'Separator' + k,
      [at(0.006 + t * 0.5, -1.48 + 0.249 * t * t, 0.018) for t in steps(19)],
      0.01,
      m['blade'],
      p,
    )
    rail('Edge' + k, [at(0.559, -1.85 + 0.798 * t, 0.003) for t in steps(21)], 0.003, m['gasket'], p)


def finish(spec, body, p, m, variant):
  from .seat import install
  from .aero import rear, louvres

  if variant in ('flush', 'rail', 'halo', 'visor', 'saddle', 'podium'):
    from welting import bead
    from .repair import sill

    p['finish'] = 'lip'
    p['window'] = variant
    m['edging'] = sill if variant == 'flush' else bead
    variant = 'jewel'
  elif variant in ('bead', 'lip'):
    from welting import bead, gasket

    m['edging'] = bead if variant == 'bead' else gasket
    p['finish'] = variant
    variant = 'jewel'
  sides, top = hull(p, m)
  glass(p, m)
  bodywork(p, m, sides, top)
  rear(p, m)
  louvres(p, m, top)
  import_module('one.' + variant).build(p, m, top)
  install(spec, body, m, p.get('finish'), p.get('window'))
