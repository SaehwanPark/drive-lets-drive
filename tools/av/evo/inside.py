"""Inside skin extends to the actual top of the front pods, seen over the dashboard."""

import bpy
from arches import HANDS
from kit import rail, block
from idr.forms import pod
from surface import steps


def shroud(body, m, variant, spec):
  trim = bpy.data.objects['InnerTrim']
  c = -spec['cameras']['Eye'][0]
  deep = variant != 'clamshell'
  block('Bulkhead', (c, -0.517, -0.827), (1.49, 0.59, 0.183), m['liner'], trim, 0.058)
  block(
    'Binnacle', (c, -0.256, -0.718), (1.281, 0.144, 0.323), m['hide'] if deep else m['carbon'], trim, 0.048
  )
  block('BrowBottom', (0, -0.313, -0.615), (0.397, 0.136, 0.104), m['gasket'], trim, 0.029)
  for k in ['DialFace', 'Display', 'Lip', 'DialMount']:
    o = bpy.data.objects[k]
    o.location.z += 0.022
    if k == 'DialMount':
      o.location.y -= 0.026
  rail(
    'ScreenLine',
    [(c + a, -0.172 + 0.019 * abs(a), -0.841 + 0.39 * a * a) for a in steps(44, -0.543, 0.543)],
    0.011,
    m['liner'],
    trim,
  )
  for s, k in HANDS:
    pod(
      'Outer' + k,
      [
        (-2.344, c + s * 0.584, 0.091, -0.389, 0.043),
        (-2.086, c + s * 0.691, 0.233, -0.295, 0.192),
        (-1.601, c + s * 0.737, 0.213, -0.213, 0.19),
        (-1.298, c + s * 0.733, 0.216, -0.202, 0.161),
        (-1.064, c + s * 0.72, 0.216, -0.225, 0.122),
        (-0.813, c + s * 0.635, 0.194, -0.273, 0.108),
      ],
      m['pearl'],
      trim,
      0.591,
    )
    rail(
      'PodLine' + k,
      [
        (c + s * 0.651, y, z)
        for y, z in [
          (-0.051, -1.772),
          (-0.024, -1.576),
          (-0.027, -1.451),
          (-0.052, -1.267),
          (-0.117, -1.014),
        ]
      ],
      0.008,
      m['carbon'],
      trim,
    )
    block('Trunk' + k, (c + s * 0.276, -0.375, -0.562), (0.222, 0.297, 0.111), m['carbon'], trim, 0.036)
    block('Kick' + k, (c + s * 0.386, -0.491, -0.447), (0.148, 0.534, 0.766), m['hide'], trim, 0.042)
    if deep:
      rail(
        'RailSide' + k,
        [(c + s * 0.357, -0.207, -0.7), (c + s * 0.331, -0.164, -0.532), (c + s * 0.329, -0.155, -0.036)],
        0.016,
        m['graphite'],
        trim,
      )
    else:
      rail(
        'SealSide' + k,
        [(c + s * 0.348, -0.178, -0.667), (c + s * 0.36, -0.183, -0.273), (c + s * 0.338, -0.182, 0.052)],
        0.006,
        m['hot'],
        trim,
      )
  if variant in ('vortex', 'delta', 'fillet', 'sweep', 'shield', 'hooded'):
    collar(trim, m, c, variant != 'vortex')
    if variant in ('fillet', 'sweep', 'shield', 'hooded'):
      from .edge import seal

      seal(trim, m, c, variant != 'sweep')
      if variant in ('hooded', 'shield'):
        from .edge import shield

        shield(trim, m, c, variant == 'hooded')
  elif deep:
    rail(
      'TrimLine',
      [(c + a, -0.19, -0.557 - 0.06 * a * a) for a in steps(20, -0.366, 0.4)],
      0.009,
      m['graphite'],
      trim,
    )
  else:
    block('TopDash', (c, -0.232, -0.794), (0.951, 0.097, 0.327), m['fabric'], trim, 0.041)


def collar(trim, m, c, flare):
  # Recess the display and its surround above the centre spar.
  for k in ['DialFace', 'Display', 'Lip', 'DialMount']:
    o = bpy.data.objects[k]
    o.location.z += 0.018 if flare else 0.024
    o.location.y -= 0.041 if flare else 0.018
  bpy.data.objects['DialMount'].location.y -= 0.012
  bpy.data.objects['InsideRoof'].location.z += 0.004
  block('Cluster', (0, -0.24, -0.599), (0.38, 0.118, 0.052), m['hide'], trim, 0.02)
  for s, k in HANDS:
    pod(
      'Wrap' + k,
      [
        (-1.756, c + s * 0.516, 0.228, -0.223, 0.108),
        (-1.3, c + s * 0.617, 0.316, -0.181, 0.083),
        (-0.94, c + s * 0.582, 0.378, -0.227, 0.096),
        (-0.618, c + s * 0.61, 0.405, -0.259, 0.087),
      ],
      m['pearl'] if flare else m['carbon'],
      trim,
      0.71,
      32,
    )
    block('Plinth' + k, (c + s * 0.322, -0.32, -0.474), (0.327, 0.224, 0.168), m['liner'], trim, 0.042)
    block(
      'SeatSwitch' + k,
      (c + s * 0.276, -0.309, -0.529),
      (0.17, 0.16, 0.048),
      m['carbon'],
      trim,
      0.019,
      (-0.236, 0, 0),
    )
    for j in range(6):
      o = bpy.data.objects['Breaker' + k + str(j)]
      o.location.y -= 0.011
    block('Speaker' + k, (c + s * 0.368, -0.202, -0.526), (0.074, 0.036, 0.192), m['gasket'], trim, 0.015)
    for j in range(6):
      block(
        'Rib' + k + str(j),
        (c + s * 0.367, -0.183, -0.59 + j * 0.023),
        (0.061, 0.006, 0.009),
        m['graphite'],
        trim,
        0.002,
      )
  if flare:
    rail(
      'Flash',
      [(c + a, -0.161, -0.646 + 0.324 * a * a) for a in steps(22, -0.496, 0.485)],
      0.004,
      m['hot'],
      trim,
    )
  else:
    block('Pad', (c, -0.249, -0.604), (0.926, 0.118, 0.21), m['gasket'], trim, 0.05)
