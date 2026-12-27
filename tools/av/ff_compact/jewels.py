"""Rounded outer shoulder. Compare a flush lens with a stepped reflector."""

from arches import HANDS
from kit import rail, block
from surface import steps
from street import lens, bumper, stitch


def lamps(p, m, face, panel, flush):
  inset = 0.012 if m.get('tuck') else 0
  front = bumper(
    p,
    m,
    -1,
    2.15,
    0.829,
    0.205,
    [
      (0.142, 0.021, 'seal'),
      (0.159, 0.014, 'coat'),
      (0.203, 0.009 + inset, 'coat'),
      (0.298, 0.014 + inset, 'coat'),
      (0.413, inset, 'coat'),
      (0.479, 0 if inset else 0.018, 'coat'),
      (0.528, 0.056, 'seal'),
      (0.536, 0.076, None),
    ],
  )
  bumper(
    p,
    m,
    1,
    2.15,
    0.831,
    0.224,
    [
      (0.199, 0.091, 'dark'),
      (0.237, 0.051, 'coat'),
      (0.301, 0.017, 'coat'),
      (0.436, 0, 'coat'),
      (0.53, 0.024, 'coat'),
      (0.562, 0.063, 'seal'),
      (0.568, 0.092, None),
    ],
  )
  lens(
    'Intake',
    p,
    front,
    -1,
    0,
    0.291,
    0.441,
    0.084,
    m['gasket'],
    exp=0.286,
    bevel=0.003,
    lift=0.004,
    rim=(0.004, m['seal']),
  )
  if m.get('tuck') == 'crop':
    for y in [0.251, 0.305, 0.349]:
      rail(
        'Batten' + str(y), [front(-1, x, y, 0.011) for x in steps(38, -0.426, 0.426)], 0.005, m['trim'], p
      )
  for j in range(-8, 9, 4 if m.get('tuck') == 'crop' else 1):
    x = j * 0.047
    rail('Bar' + str(j), [front(-1, x, y, 0.009) for y in steps(6, 0.228, 0.355)], 0.0037, m['trim'], p)
  rail(
    'NoseEdge',
    [face(-1, x, 0.687 + 0.022 * (x / 0.426) ** 2, 0.002) for x in steps(52, -0.421, 0.421)],
    0.003,
    m['seal'],
    p,
  )
  rail('Latch', [face(1, x, 0.608, 0.004) for x in steps(48, -0.517, 0.517)], 0.003, m['dark'], p)
  for h, k in HANDS:

    def at(d, x, y, r):
      return face(d, x, y, r * (0.43 if flush else 0.65) + 0.004)

    for j in range(2):
      lens(
        'Inlet' + k + str(j),
        p,
        front,
        -1,
        h * 0.639,
        0.26 + j * 0.05,
        0.107,
        0.018,
        m['gasket'],
        exp=0.34,
        bevel=0.003,
      )
    lens(
      'Case' + k,
      p,
      at,
      -1,
      0.577 * h,
      0.614,
      0.222,
      0.078,
      m['gasket'],
      exp=0.647,
      skew=0.018 * h,
      rim=(0.004, m['seal']),
    )
    lens(
      'Bowl' + k,
      p,
      at,
      -1,
      0.53 * h,
      0.613,
      0.167,
      0.059,
      m['reflector'],
      exp=0.63,
      skew=0.016 * h,
      lift=0.019,
    )
    if flush:
      lens(
        'Head_' + k,
        p,
        at,
        -1,
        0.523 * h,
        0.614,
        0.151,
        0.051,
        m['head'],
        exp=0.61,
        skew=0.016 * h,
        lift=0.035,
      )
    else:
      lens(
        'Head_' + k,
        p,
        at,
        -1,
        0.576 * h,
        0.613,
        0.101,
        0.046,
        m['head'],
        exp=0.735,
        skew=0.012 * h,
        lift=0.035,
      )
      lens('High' + k, p, at, -1, 0.424 * h, 0.604, 0.044, 0.039, m['head'], exp=0.79, lift=0.034)
    lens('Signal_F' + k, p, at, -1, 0.736 * h, 0.633, 0.045, 0.056, m['signal'], lift=0.023, exp=0.64)
    for j in range(8):
      x = 0.417 + j * 0.033
      y = 0.612 + (x - 0.53) * 0.09
      rail(
        'Flute' + k + str(j),
        [at(-1, x * h, y + t, 0.048) for t in [-0.035, 0.035]],
        0.0014,
        m['reflector'],
        p,
      )
    lens('Tail' + k, p, at, 1, 0.58 * h, 0.729, 0.221, 0.109, m['gasket'], exp=0.57)
    lens('Lens' + k, p, at, 1, 0.58 * h, 0.731, 0.212, 0.1, m['lacquer'], exp=0.55, lift=0.022)
    lens('Brake_' + k, p, at, 1, 0.643 * h, 0.684, 0.119, 0.038, m['stop'], exp=0.50, lift=0.042)
    lens('Reverse' + k, p, at, 1, 0.451 * h, 0.773, 0.052, 0.035, m['reverse'], lift=0.041)
    lens('Signal_R' + k, p, at, 1, 0.644 * h, 0.778, 0.115, 0.041, m['signal'], lift=0.043)
    lens('Glow' + k, p, at, 1, 0.452 * h, 0.69, 0.053, 0.037, m['run'], lift=0.042)
    rail('Gate' + k, [at(1, h * 0.517, y, 0.059) for y in steps(17, 0.606, 0.832)], 0.004, m['seal'], p)
    rail(
      'GateEdge' + k,
      [at(1, h * (0.517 + 0.132 * t), 0.831 + 0.055 * t, 0.009) for t in steps(8)],
      0.003,
      m['seal'],
      p,
    )
    if m.get('lens'):
      from street import turnback

      turnback(p, m, h, k, face, panel, 0.68, 1.807, 1.998, 0.668, 0.814, m['lens'] == 'corner')
    for j in range(0 if m.get('lens') else 6):
      y = 0.664 + 0.024 * j
      stitch(
        'Return' + k + str(j),
        panel,
        p,
        m,
        h,
        [(y, 1.785 + 0.002 * (j - 3) ** 2), (y, 1.897), (y, 1.995)],
        0.013,
        'pin' if j >= 4 else 'lacquer',
        0.009,
      )
    block('SideKey' + k, panel(h, 0.764, 0.505, 0.032), (0.007, 0.021, 0.019), m['dark'], p, 0.003)
