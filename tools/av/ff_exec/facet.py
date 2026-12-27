"""Separate angular light shelves and smoked horizontal grating."""

from arches import HANDS
from street import lens
from kit import rail


def smoke(p, m, f, panel, front, rear):
  lens('Comb', p, f, -1, 0, 0.619, 0.39, 0.115, m['gasket'], exp=0.495, rim=(0.008, m['trim']))
  for n in range(-9, 10):
    x = n * 0.034
    rail(
      'Blade' + str(n),
      [f(-1, x, 0.538 + 0.031 * (x / 0.31) ** 2, 0.021), f(-1, x * 1.128, 0.726, 0.02)],
      0.005,
      m['dark'],
      p,
    )
  lens('Intake', p, front, -1, 0, 0.316, 0.488, 0.103, m['gasket'], exp=0.524)
  for h, k in HANDS:
    lens('Fog' + k, p, front, -1, h * 0.667, 0.325, 0.142, 0.091, m['trim'], slope=0.021 * h)
    lens('Foglight' + k, p, front, -1, h * 0.674, 0.311, 0.096, 0.032, m['reflector'], lift=0.021)
    lens(
      'Rim' + k,
      p,
      f,
      -1,
      h * 0.604,
      0.65,
      0.222,
      0.079,
      m['seal'],
      skew=0.035 * h,
      slope=0.034 * h,
      exp=0.42,
    )
    lens(
      'Head_' + k,
      p,
      f,
      -1,
      h * 0.575,
      0.655,
      0.144,
      0.047,
      m['head'],
      skew=0.03 * h,
      slope=0.021 * h,
      exp=0.43,
      lift=0.025,
    )
    lens('Signal_F' + k, p, f, -1, h * 0.76, 0.682, 0.032, 0.048, m['signal'], lift=0.019)
    lens(
      'Case' + k,
      p,
      f,
      1,
      h * 0.593,
      0.835,
      0.241,
      0.108,
      m['lacquer'],
      skew=0.047 * h,
      rim=(0.004, m['dark']),
    )
    lens('Brake_' + k, p, f, 1, h * 0.607, 0.867, 0.218, 0.05, m['stop'], skew=0.041 * h, lift=0.023)
    lens('Signal_R' + k, p, f, 1, h * 0.69, 0.788, 0.087, 0.021, m['signal'], skew=0.013 * h, lift=0.023)
    lens('Reverse' + k, p, f, 1, h * 0.485, 0.751, 0.088, 0.022, m['reverse'], skew=0.014 * h, lift=0.02)
    lens('Marker' + k, p, rear, 1, h * 0.631, 0.24, 0.09, 0.019, m['run'])
