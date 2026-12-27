"""Separate cut-outs in the painted body, with the four rear lights at constant height."""

from arches import HANDS
from street import lens


def sunken(p, m, f, front, rear, panel):
  for h, k in HANDS:
    lens('FogDuct' + k, p, front, -1, h * 0.656, 0.293, 0.134, 0.078, m['gasket'], skew=0.018 * h)
    lens('Upper' + k, p, f, -1, h * 0.587, 0.618, 0.219, 0.082, m['lens'], exp=0.92, rim=(0.007, m['rim']))
    for i, x in enumerate([0.5, 0.663]):
      lens(
        'Head_' + k if i else 'Main' + k,
        p,
        f,
        -1,
        h * x,
        0.606 + 0.019 * i,
        0.063,
        0.048,
        m['head'],
        lift=0.032,
        exp=1,
        rim=(0.005, m['foil']),
      )
    lens('Signal_F' + k, p, front, -1, h * 0.631, 0.432, 0.111, 0.021, m['signal'], lift=0.023)
    for i, x in enumerate([0.314, 0.459, 0.604, 0.749]):
      lens('Base' + k + str(i), p, f, 1, h * x, 0.758, 0.067, 0.067, m['gasket'], exp=1)
      lens(
        ['Reverse', 'Brake_', 'Bright', 'Signal_R'][i] + k,
        p,
        f,
        1,
        h * x,
        0.758,
        0.056,
        0.056,
        m[['reverse', 'stop', 'stop', 'signal'][i]],
        lift=0.018,
        exp=1,
        rim=(0.004, m['foil']),
      )
