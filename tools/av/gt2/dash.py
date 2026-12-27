"""Five-port binnacle, raked console, leather rim and clock on the passenger bridge."""

from interior import cabin, vent
from kit import block, rail, lathe
from pit import dial, watch, shift
from arches import HANDS


def curved(spec, p, m, x, half):
  block('DeepDash', (x, -0.414, -0.778), (1.621, 0.298, 0.318), m['fabric'], p, 0.061)
  block('Peak', (0, -0.299, -0.636), (0.526, 0.188, 0.161), m['liner'], p, 0.065)
  block('Bridge', (x, -0.334, -0.66), (1.577, 0.086, 0.101), m['seat'], p, 0.034)
  for h, k in HANDS:
    dial('Aux' + k, p, m, h * 0.174, -0.321, -0.568, 0.042)
    vent('Wing' + k, p, m, x + 0.671 * h, -0.334, -0.599, 0.093, 0.127)
    vent('Tower' + k, p, m, x + h * 0.126, -0.401, -0.576, 0.059, 0.147)
  block('PCM', (x, -0.421, -0.583), (0.181, 0.148, 0.054), m['gloss'], p, 0.012)
  rail(
    'StitchPC',
    [
      (u, -0.273, v)
      for u, v in [
        (-0.374, -0.713),
        (-0.162, -0.689),
        (0, -0.653),
        (0.239, -0.701),
        (0.85, -0.635),
        (1.06, -0.683),
      ]
    ],
    0.003,
    m['needle'],
    p,
  )
  watch(p, m, x, -0.248, -0.73)


def install(spec, body, m, alt=None):
  group = cabin(spec, body, m, alt.panel if alt else curved, 'lower', pillar=alt)
  hub = shift(group, m, 'needle')
  for h, k in HANDS:
    block(
      'Rail' + k, (h * 0.103, 0.01, 0.016), (0.077, 0.04, 0.016), m['dark'], hub, 0.007, (0, 0, 0.083 * h)
    )
    for i in range(3):
      block(
        'Switch' + k + str(i),
        (h * (0.076 + 0.022 * i), 0.012, 0.024),
        (0.014, 0.018, 0.009),
        m['carbon'],
        hub,
        0.004,
      )
  lathe(
    'Knurl',
    [(-0.013, 0.005), (-0.013, 0.033), (0.008, 0.029), (0.01, 0.017)],
    m['carbon'],
    hub,
    axis=2,
    center=(0.083, -0.053, 0.018),
  )
