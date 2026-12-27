"""Dark continuous bezels, with clear turn signals below the beam."""

from arches import HANDS
from street import lens


def smoked(p, m, panel, f, front, rear):
  lens('Grille', p, f, -1, 0, 0.592, 0.363, 0.049, m['seal'], slope=0.043)
  for h, k in HANDS:
    lens('Inner' + k, p, front, -1, 0.66 * h, 0.329, 0.102, 0.101, m['seal'], exp=0.76)
    lens('Fog' + k, p, front, -1, 0.66 * h, 0.351, 0.055, 0.055, m['reflector'], exp=1, lift=0.021)
    lens(
      'Liner' + k,
      p,
      f,
      -1,
      0.546 * h,
      0.619,
      0.241,
      0.066,
      m['gloss'],
      skew=0.032 * h,
      rim=(0.006, m['trim']),
    )
    lens(
      'Head_' + k, p, f, -1, 0.544 * h, 0.632, 0.143, 0.031, m['head'], exp=0.58, lift=0.027, skew=0.016 * h
    )
    lens('Signal_F' + k, p, f, -1, h * 0.71, 0.628, 0.036, 0.019, m['signal'], lift=0.023)
    lens(
      'Valley' + k, p, f, 1, 0.569 * h, 0.765, 0.225, 0.084, m['gasket'], skew=0.039 * h, slope=0.046 * h
    )
    lens('Brake_' + k, p, f, 1, 0.572 * h, 0.773, 0.21, 0.051, m['stop'], skew=0.033 * h, lift=0.028)
    lens('Signal_R' + k, p, f, 1, 0.663 * h, 0.725, 0.082, 0.022, m['signal'], skew=0.011 * h, lift=0.028)
    lens('Reverse' + k, p, f, 1, 0.493 * h, 0.7, 0.078, 0.021, m['reverse'], skew=0.016 * h, lift=0.027)
