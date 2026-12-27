"""Closed leading edge from the central nose to the outer fender."""

import bpy
from kit import sheet, block, rail, lathe
from arches import HANDS
from surface import curve, steps
from idr.forms import pod


def bumper(p, m, short):
  # X, bright line, fore-aft, return depth to the upper clamshell.
  edge = curve(
    [
      (0, 0.313, -2.485, 0.121),
      (0.241, 0.327, -2.48, 0.131),
      (0.324, 0.345, -2.465, 0.15),
      (0.383, 0.381, -2.416, 0.129),
      (0.459, 0.427, -2.388, 0.186),
      (0.582, 0.46, -2.384, 0.132),
      (0.796, 0.454, -2.376, 0.142),
      (0.862, 0.451, -2.343, 0.169),
      (0.906, 0.45, -2.26, 0.165),
    ]
  )

  def section(a):
    y, z, d = edge(abs(a))
    outer = min(1, max(0, (abs(a) - 0.309) / 0.134))
    return [
      (a, y - 0.044, z + 0.026),
      (a, y - 0.026, z),
      (a, y + 0.023, z + 0.005),
      (a, y + 0.031, z + 0.016),
      (a, y + 0.035 + outer * 0.025, z + 0.036),
      (a, y + 0.053 + outer * 0.09, z + 0.097),
      (a, y + 0.068 + outer * 0.136, z + d),
      (a, y + 0.039 + outer * 0.158, z + d + 0.062),
    ]

  points = [section(a) for a in steps(182, -0.906, 0.906)]
  for k, n, j, color in [
    ('Mouth', 0, 2, 'graphite'),
    ('Belt', 1, 4, 'hot' if short else 'coat'),
    ('Roll', 3, 8, 'pearl'),
  ]:
    sheet(k + 'Return', [row[n:j] for row in points], m[color], p)
  if not short:
    rail('TagLine', [q[2] for q in points], 0.005, m['hot'], p)
  for s, k in HANDS:
    for i in range(3):
      rail(
        'EndBar' + k + str(i),
        [
          (s * 0.738, 0.222 + i * 0.052, -2.369),
          (s * 0.789, 0.235 + i * 0.052, -2.368),
          (s * 0.855, 0.271 + i * 0.052, -2.319),
        ],
        0.005,
        m['graphite'],
        p,
      )


def returnwall(p, m, s, k, shape, short):
  wall = []
  groove = []
  for z in steps(130, -2.133, -0.812):
    _, y, b, h = shape(z)
    d = abs(z + 1.44)
    cap = 0.393 + 0.389 * max(0, 1 - (d / 0.412) ** 2.4) ** (1 / 2.4)
    high = max(cap + 0.018, h - 0.008)
    base = 0.319 if short else 0.262
    half = [
      (0.213, y - 0.034),
      (0.28, y - 0.004),
      (base + 0.037, y + 0.052),
      (0.41, high - 0.028),
      (0.421, high),
      (0.461, high),
      (0.508, h - 0.013),
      (0.554, h - 0.051),
    ]
    ramp = [
      (0.213, y - 0.034),
      (0.311, y - 0.01),
      (0.359, y + 0.041),
      (0.392, high - 0.051),
      (0.428, high + 0.008),
      (0.461, high + 0.002),
      (0.498, h),
      (0.551, h - 0.027),
    ]
    line = [(a, j) for a, j in (half if short else ramp)]
    wall.append([(s * x, v, z) for x, v in line])
    groove.append((s * line[3][0], line[3][1] + 0.002, z))
  sheet('Riser' + k, wall, m['pearl'], p, flip=s > 0)
  rail('WellSeal' + k, groove[9:-9], 0.003, m['graphite'], p)


def seal(trim, m, c, short):
  # Skin and instrument mounts overlap the full display rim. The sides
  # wrap around both peripheral sightlines instead of a floating dash rail.
  for k in ('Flash', 'ScreenLine'):
    bpy.data.objects.remove(bpy.data.objects[k], do_unlink=True)
  block('FirewallTrim', (c, -0.348, -0.657), (1.686, 0.327, 0.396), m['gasket'], trim, 0.034)
  block('ShoulderTrim', (c, -0.379, -0.493), (1.186, 0.246, 0.124), m['liner'], trim, 0.023)
  block('Collar', (0, -0.292, -0.632), (0.394, 0.144, 0.129), m['hide'], trim, 0.032)
  for k in ('Display', 'DialFace', 'DialMount', 'Lip'):
    bpy.data.objects[k].location.y -= 0.057
  for s, k in HANDS:
    block('SideBox' + k, (c + s * 0.288, -0.29, -0.447), (0.192, 0.184, 0.053), m['graphite'], trim, 0.014)
    for j in range(6):
      ob = bpy.data.objects['Breaker' + k + str(j)]
      ob.location.y -= 0.054
      ob.location.z += 0.025
    block('SealBottom' + k, (c + s * 0.376, -0.28, -0.521), (0.093, 0.213, 0.292), m['hide'], trim, 0.031)
    rail(
      'Frame' + k,
      [
        (c + s * x, y, z)
        for x, y, z in [
          (0.508, -0.217, -0.849),
          (0.464, -0.189, -0.633),
          (0.36, -0.182, -0.503),
          (0.348, -0.171, -0.289),
        ]
      ],
      0.018,
      m['gasket'],
      trim,
    )
    for j in range(5):
      a = c + s * (0.307 + 0.011 * j)
      block(
        'Intake' + k + 'Key' + str(j),
        (a, -0.181, -0.636),
        (0.006, 0.014, 0.058),
        m['spine'],
        trim,
        0.002,
        (0, s * 0.19, 0),
      )
  if not short:
    rail('Stitch', [(c + a, -0.189, -0.471) for a in steps(24, -0.387, 0.387)], 0.0027, m['hot'], trim)
  pod(
    'Forebody',
    [
      (-2.495, c, 0.242, -0.521, 0.033),
      (-2.126, c, 0.44, -0.464, 0.111),
      (-1.687, c, 0.471, -0.399, 0.127),
      (-1.023, c, 0.449, -0.292, 0.081),
      (-0.801, c, 0.535, -0.239, 0.045),
    ],
    m['pearl'],
    trim,
    0.54,
    42,
  )
  block('BridgeTrim', (0, -0.354, -0.39), (0.297, 0.128, 0.175), m['carbon'], trim, 0.026)
  block('BridgeEdge', (0, -0.279, -0.494), (0.379, 0.021, 0.099), m['graphite'], trim, 0.007)


def shield(trim, m, c, hooded):
  # The lower valance must sit aft of neither dial nor steering shaft.
  for tag in ('BridgeTrim', 'BridgeEdge'):
    bpy.data.objects.remove(bpy.data.objects[tag], do_unlink=True)
  for name in ('FirewallTrim', 'ShoulderTrim'):
    bpy.data.objects[name].location.z -= 0.106 if hooded else 0.091
  for name in ('Cluster', 'BrowBottom', 'Collar'):
    bpy.data.objects[name].location.y += 0.035
  for name in ('DialFace', 'Lip', 'Display', 'DialMount'):
    bpy.data.objects[name].location.z += 0.022 if hooded else 0.009
    bpy.data.objects[name].location.y -= 0.019
  for s, k in HANDS:
    bpy.data.objects['SideBox' + k].location.z += 0.015
    for j in range(6):
      pad = bpy.data.objects['Breaker' + k + str(j)]
      pad.location.y -= 0.012
      pad.location.z += 0.009
    x = c + s * 0.28
    for j in range(3):
      lathe(
        'Readout' + k + str(j),
        [(-0.423, 0.008), (-0.404, 0.008), (-0.401, 0.005), (-0.401, 0.001)],
        m[('navy', 'cool', 'hot')[j]],
        trim,
        2,
        (x + s * (j - 1) * 0.034, -0.213, 0),
        24,
      )
    rail(
      'Collar' + k,
      [(s * 0.144, -0.232, -0.489), (s * 0.173, -0.227, -0.463), (s * 0.203, -0.217, -0.453)],
      0.008,
      m['dark'],
      trim,
    )
  if hooded:
    block('Shield', (0, -0.101, -0.544), (0.353, 0.013, 0.155), m['hide'], trim, 0.006)
    for k in (-1, 1):
      block('Shade' + str(k), (k * 0.181, -0.162, -0.538), (0.012, 0.138, 0.106), m['gasket'], trim, 0.004)
  else:
    block('Line', (0, -0.263, -0.453), (0.369, 0.011, 0.053), m['spine'], trim, 0.004)
