"""Two stacked lens colours form one swept plane across the boot seam."""

from arches import HANDS
from street import lens, turnback
from surface import steps
from kit import rail


def layered(p, m, panel, f, front, rear):
  lens('Upper', p, f, -1, 0, 0.621, 0.319, 0.032, m['gasket'], exp=0.74)
  for h, k in HANDS:
    lens('Duct' + k, p, front, -1, 0.664 * h, 0.315, 0.125, 0.085, m['gasket'], skew=h * 0.02)
    lens(
      'Fog' + k,
      p,
      front,
      -1,
      0.663 * h,
      0.309,
      0.046,
      0.046,
      m['reflector'],
      exp=1,
      lift=0.026,
      rim=(0.007, m['trim']),
    )
    lens(
      'Ring' + k,
      p,
      f,
      -1,
      0.539 * h,
      0.609,
      0.245,
      0.068,
      m['lens'],
      exp=0.676,
      skew=0.038 * h,
      slope=h * 0.021,
      rim=(0.005, m['seal']),
    )
    for i, x in enumerate([0.43, 0.553, 0.668]):
      y = 0.596 + i * 0.019
      lens(
        'Cup' + k + str(i),
        p,
        f,
        -1,
        x * h,
        y,
        0.055,
        0.041,
        m['reflector'],
        exp=0.84,
        skew=0.012 * h,
        lift=0.019,
      )
      lens(
        'Head_' + k if i == 1 else 'Hi' + k + str(i),
        p,
        f,
        -1,
        h * x,
        y,
        0.032,
        0.032,
        m['head'] if i != 2 else m['lens'],
        exp=1,
        lift=0.03,
      )
    lens('Signal_F' + k, p, f, -1, 0.739 * h, 0.643, 0.031, 0.027, m['signal'], lift=0.021)
    lens(
      'Buckle' + k,
      p,
      f,
      1,
      0.553 * h,
      0.76,
      0.246,
      0.089,
      m['lacquer'],
      skew=0.042 * h,
      slope=0.044 * h,
      rim=(0.005, m['gasket']),
    )
    lens(
      'Brake_' + k, p, f, 1, h * 0.557, 0.735, 0.227, 0.04, m['stop'], skew=0.033 * h, exp=0.44, lift=0.022
    )
    lens(
      'Signal_R' + k,
      p,
      f,
      1,
      0.641 * h,
      0.815,
      0.141,
      0.033,
      m['signal'],
      skew=0.015 * h,
      slope=0.036 * h,
      lift=0.025,
    )
    lens(
      'Reverse' + k,
      p,
      f,
      1,
      h * 0.437,
      0.782,
      0.062,
      0.023,
      m['reverse'],
      skew=0.012 * h,
      slope=0.022 * h,
      lift=0.023,
    )
    turnback(p, m, h, k, f, panel, 0.712, 1.83, 2.017, 0.728, 0.853, True)
    rail(
      'Notch' + k,
      [f(1, h * (0.24 + 0.089 * t), 0.62 + 0.247 * t, 0.005) for t in steps(23)],
      0.0036,
      m['seal'],
      p,
    )
  rail(
    'Fold',
    [f(1, x, 0.624 + 0.006 * (x / 0.28) ** 2, 0.005) for x in steps(31, -0.255, 0.255)],
    0.004,
    m['seal'],
    p,
  )
