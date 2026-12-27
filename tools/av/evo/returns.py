"""Curved inner returns, splitters, fasteners and a light-catching band around the nose."""

from math import cos, pi
from arches import HANDS, fin
from kit import lathe, block, rail, sheet
from surface import steps, curve, mix
from idr.forms import pod


def decorate(p, m, tucked):
  # Wrap around the blunt carbon face, not across the intake.
  line = curve(
    [
      (0, 0.334, -2.466),
      (0.24, 0.339, -2.463),
      (0.324, 0.356, -2.457),
      (0.372, 0.408, -2.403),
      (0.455, 0.464, -2.362),
      (0.519, 0.483, -2.36),
      (0.64, 0.482, -2.36),
      (0.779, 0.469, -2.36),
      (0.835, 0.476, -2.342),
      (0.9, 0.472, -2.269),
    ]
  )
  for band, start, end, mat in (
    [] if p.get('trim') else [('Lower', -0.03, 0.035, m['hot']), ('Upper', 0.035, 0.052, m['pearl'])]
  ):
    layers = []
    for x in steps(116, -0.9, 0.9):
      y, z = line(abs(x))
      slope = min(1, max(0, (abs(x) - 0.302) / 0.191))
      layers.append(
        [(x, y + q * (0.61 + 0.38 * slope), z - 0.003 + q * (1 - slope) * 0.47) for q in (start, end)]
      )
    sheet(band + 'Chevron', layers, mat, p)
  if p.get('trim'):
    from .edge import bumper

    bumper(p, m, p.get('trim') == 'fillet')
  for s, k in HANDS:
    # Centre transom and wheel pod meet over a closed curved ramp.
    shape = curve(
      [
        (-2.14, 0.411, 0.523, 0.516, 0.691),
        (-1.955, 0.376, 0.547, 0.524, 0.747),
        (-1.772, 0.363, 0.541, 0.536, 0.792),
        (-1.49, 0.351, 0.54, 0.548, 0.82),
        (-1.213, 0.337, 0.579, 0.559, 0.795),
        (-1.064, 0.327, 0.609, 0.522, 0.734),
        (-0.922, 0.325, 0.632, 0.508, 0.696),
        (-0.803, 0.333, 0.65, 0.493, 0.667),
      ]
    )

    def arch(z, u):
      x, y, b, h = shape(z)
      return (s * mix(x, b, u), mix(y, h, (u**1.34 if tucked else (1 - cos(u * pi)) * 0.5)), z)

    rows = [[arch(z, u) for u in steps(14)] for z in steps(93, -2.14, -0.803)]
    if p.get('trim'):
      from .edge import returnwall

      returnwall(p, m, s, k, shape, p.get('trim') == 'fillet')
    else:
      sheet('Alcove' + k, rows, m['pearl'] if tucked else m['coat'], p, flip=s > 0)
      rail(
        'Seam' + k,
        [arch(z, 0.49 if tucked else 0.33) for z in steps(63, -2.018, -0.911)],
        0.004,
        m['graphite'],
        p,
      )
    # Narrow highlight along each end fence and its fasteners.
    fin(
      'Foil' + k,
      s * 0.94965,
      0.0014,
      [(0.528, 2.498), (0.936, 2.5), (1.035, 2.306), (1.037, 2.256), (0.913, 2.481)],
      m['spine'],
      p,
      0.0006,
    )
    fin(
      'AftStripe' + k,
      s * 0.94963,
      0.00144,
      [(0.642, 2.05), (0.698, 2.035), (0.945, 2.032), (0.991, 2.061), (0.721, 2.077)],
      m['hot'],
      p,
      0.0005,
    )
    for j in range(4):
      z = 2.21 + 0.041 * j
      lathe(
        'Boss' + k + str(j),
        [(s * 0.949, 0.003), (s * 0.95, 0.004), (s * 0.9499, 0.009), (s * 0.947, 0.01)],
        m['foil'],
        p,
        0,
        (0, 0.92 - 0.036 * j, z),
        20,
      )
    rail(
      'AftBridge' + k,
      [(0.93 * s, 0.752, 2.066), (0.913 * s, 0.8, 2.096), (0.851 * s, 0.819, 2.175)],
      0.017,
      m['graphite'],
      p,
    )
    # The centre rear face stays clear of the wing's rotation.
    block('RailTail' + k, (s * 0.553, 0.329, 2.144), (0.076, 0.048, 0.164), m['carbon'], p, 0.016)
    rail(
      'Split' + k,
      [
        (s * 0.669, 0.634, 2.213),
        (s * 0.663, 0.653, 2.21),
        (s * 0.66, 0.677, 2.11),
        (s * 0.628, 0.759, 1.818),
      ],
      0.009,
      m['hot'],
      p,
    )
    for i in range(6):
      block(
        'Index' + k + str(i),
        (s * 0.683, 0.391 + 0.036 * i, 2.271),
        (0.041, 0.004, 0.004),
        m['lacquer'],
        p,
        0.001,
      )
    # Rear-axle extraction blisters behind the pinched waist.
    pod(
      'Intake' + k,
      [
        (0.589, s * 0.429, 0.046, 0.559, 0.035),
        (0.703, s * 0.434, 0.128, 0.579, 0.087),
        (0.906, s * 0.453, 0.137, 0.584, 0.076),
        (1.495, s * 0.465, 0.141, 0.55, 0.048),
      ],
      m['carbon'],
      p,
      0.62,
      34,
    )
    block(
      'IntakeGate' + k,
      (s * 0.44, 0.601, 0.644),
      (0.16, 0.085, 0.045),
      m['gasket'],
      p,
      0.022,
      (-0.447, 0, 0),
    )
    for i in range(5):
      block(
        'InletBar' + k + str(i),
        (s * (0.383 + 0.027 * i), 0.602, 0.625),
        (0.006, 0.054, 0.01),
        m['spine'],
        p,
        0.002,
        (-0.448, 0, 0),
      )
    rail(
      'Collector' + k,
      [
        (s * 0.516, 0.51, 0.447),
        (s * 0.564, 0.54, 0.621),
        (s * 0.559, 0.587, 0.787),
        (s * 0.605, 0.701, 1.017),
      ],
      0.007,
      m['graphite'],
      p,
    )
    block(
      'KeelSeat' + k,
      (s * 0.189, 0.457, 1.961),
      (0.157, 0.089, 0.307),
      m['graphite'],
      p,
      0.037,
      (-0.132, 0, 0),
    )
    lathe(
      'Tip' + k,
      [(2.1, 0.028), (2.176, 0.029), (2.19, 0.038), (2.18, 0.044), (2.104, 0.042)],
      m['rim'],
      p,
      2,
      (s * 0.158, 0.452, 0),
      48,
    )
    block(
      'PipeFoot' + k,
      (s * 0.158, 0.451, 2.108),
      (0.084, 0.077, 0.062),
      m['liner'],
      p,
      0.021 if p.get('trim') else 0.031,
    )
    block(
      'Key' + k + 'Gate',
      (s * 0.592, 0.777, 1.383),
      (0.045, 0.032, 0.167),
      m['graphite'],
      p,
      0.014,
      (0.029, 0, 0),
    )
  rail(
    'SailRidge',
    [(0, 0.99, 0.659), (0, 0.928, 0.783), (0, 0.885, 1.083), (0, 0.863, 1.534)],
    0.019,
    m['spine'],
    p,
  )
