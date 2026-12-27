"""Wide slot intake and segmented straight lenses."""

from arches import HANDS
from street import lens
from kit import rail
from surface import steps


def bars(p, m, f, panel, front, rear):
  lens('Band', p, f, -1, 0, 0.632, 0.412, 0.081, m['seal'], exp=0.285)
  lens('Upper', p, f, -1, 0, 0.628, 0.391, 0.012, m['foil'], lift=0.023)
  lens('Lower', p, front, -1, 0, 0.32, 0.789, 0.13, m['gasket'], exp=0.299)
  for h, k in HANDS:
    for i in range(2):
      rail(
        'Louvre' + k + str(i),
        [front(-1, h * x, 0.265 + 0.1 * i, 0.03) for x in steps(21, 0.491, 0.795)],
        0.013,
        m['trim'],
        p,
      )
    lens('Housing' + k, p, f, -1, h * 0.605, 0.636, 0.208, 0.079, m['trim'], exp=0.487, skew=0.029 * h)
    lens('Head_' + k, p, f, -1, h * 0.556, 0.65, 0.104, 0.039, m['head'], exp=0.76, lift=0.023)
    lens('Blade' + k, p, f, -1, h * 0.578, 0.596, 0.156, 0.013, m['head'], lift=0.029, skew=0.021 * h)
    lens('Signal_F' + k, p, f, -1, h * 0.74, 0.66, 0.04, 0.047, m['signal'], lift=0.022)
    lens('Case' + k, p, f, 1, h * 0.58, 0.775, 0.234, 0.093, m['gloss'], skew=0.031 * h)
    lens('Brake_' + k, p, f, 1, h * 0.611, 0.806, 0.197, 0.043, m['stop'], lift=0.025, skew=h * 0.029)
    lens('Signal_R' + k, p, f, 1, h * 0.637, 0.739, 0.128, 0.019, m['signal'], lift=0.023, skew=h * 0.014)
    lens('Reverse' + k, p, f, 1, h * 0.44, 0.718, 0.054, 0.022, m['reverse'], lift=0.021)
