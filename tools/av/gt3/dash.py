"""Broad shelf, centre mechanical tachometer, horizontal controls and four thumb wheels."""

from interior import cabin, vent
from kit import block, rail, lathe
from pit import watch, shift
from arches import HANDS


def ribbon(spec, p, m, x, half):
  block('DeepDash', (x, -0.416, -0.775), (1.618, 0.303, 0.304), m['seat'], p, 0.042)
  block('Brow', (0, -0.313, -0.663), (0.534, 0.179, 0.191), m['fabric'], p, 0.062)
  block('Rail', (x, -0.399, -0.618), (1.597, 0.132, 0.084), m['gloss'], p, 0.034)
  block('PassengerScreen', (x + 0.276, -0.335, -0.596), (0.686, 0.143, 0.066), m['gloss'], p, 0.018)
  block('Spar', (x + 0.28, -0.41, -0.558), (0.734, 0.02, 0.027), m['rim'], p, 0.009)
  for h, k in HANDS:
    vent('Air' + k, p, m, x + h * 0.07, -0.494, -0.577, 0.121, 0.054)
    vent('Outer' + k, p, m, x + h * 0.688, -0.355, -0.583, 0.116, 0.087)
  for i in range(7):
    block(
      'Toggle' + str(i),
      (x - 0.116 + i * 0.038, -0.439, -0.557),
      (0.031, 0.018, 0.031),
      m['dark' if i != 3 else 'run'],
      p,
      0.005,
      (-0.176, 0, 0),
    )
  rail(
    'Piping',
    [
      (u, -0.26, v)
      for u, v in [(-0.328, -0.767), (0, -0.72), (0.28, -0.666), (0.921, -0.651), (1.099, -0.706)]
    ],
    0.002,
    m['needle'],
    p,
  )
  watch(p, m, x, -0.249, -0.733)


def install(spec, body, m, alt=None):
  group = cabin(spec, body, m, alt.panel if alt else ribbon, 'lower', (0.02, 3.121, 4.712), pillar=alt)
  hub = shift(group, m, 'pin')
  for h, k in HANDS:
    block('Pad' + k, (h * 0.093, 0.011, 0.016), (0.071, 0.046, 0.021), m['gloss'], hub, 0.009)
    for i in range(2):
      x, y = h * (0.091 - 0.027 * i), -0.035 - 0.035 * i
      block('Panel' + k + str(i), (x, y, -0.003), (0.067, 0.061, 0.022), m['seat'], hub, 0.009)
      lathe(
        'Mode' + k + str(i),
        [(-0.009, 0.001), (-0.009, 0.023), (0.013, 0.022), (0.017, 0.017), (0.017, 0.001)],
        m['dark'],
        hub,
        axis=2,
        center=(x, y, 0.012),
        steps=28,
      )
      block('Notch' + k + str(i), (x, y + 0.012, 0.03), (0.004, 0.01, 0.002), m['reflector'], hub, 0)
