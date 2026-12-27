"""Chrome V and multi-reflector lamps over separate circular fog lights."""

from kit import rail
from street import lens
from surface import steps
from arches import HANDS


def bright(p, m, f, panel, front, rear):
  lens('Face', p, f, -1, 0, 0.627, 0.361, 0.114, m['gloss'], slope=0, rim=(0.009, m['foil']))
  for n in range(4):
    rail(
      'Blade' + str(n),
      [
        f(-1, x, 0.544 + n * 0.048 + 0.033 * (x / 0.317) ** 2, 0.022)
        for x in steps(24, -0.288 - 0.018 * n, 0.288 + 0.018 * n)
      ],
      0.006,
      m['trim'],
      p,
    )
  lens('Intake', p, front, -1, 0, 0.32, 0.498, 0.084, m['gasket'], exp=0.315)
  rail(
    'LicenseRail',
    [f(1, x, 0.882 + 0.028 * (x / 0.44) ** 2, 0.025) for x in steps(30, -0.48, 0.48)],
    0.013,
    m['foil'],
    p,
  )
  for h, k in HANDS:
    lens('MistCase' + k, p, front, -1, 0.671 * h, 0.302, 0.125, 0.073, m['seal'], exp=0.42)
    lens(
      'Mist' + k,
      p,
      front,
      -1,
      0.678 * h,
      0.306,
      0.045,
      0.045,
      m['reflector'],
      exp=1,
      lift=0.02,
      rim=(0.004, m['foil']),
    )
    lens(
      'Bucket' + k,
      p,
      f,
      -1,
      0.584 * h,
      0.647,
      0.229,
      0.072,
      m['foil'],
      exp=0.66,
      skew=0.044 * h,
      rim=(0.006, m['seal']),
    )
    lens(
      'Head_' + k, p, f, -1, 0.609 * h, 0.648, 0.076, 0.055, m['head'], lift=0.021, exp=0.84, skew=0.014 * h
    )
    lens('Aux' + k, p, f, -1, 0.463 * h, 0.619, 0.058, 0.041, m['head'], lift=0.021, exp=0.8)
    lens('Signal_F' + k, p, f, -1, 0.743 * h, 0.673, 0.046, 0.038, m['signal'], lift=0.018, skew=0.013 * h)
    lens(
      'Well' + k,
      p,
      f,
      1,
      0.589 * h,
      0.857,
      0.247,
      0.094,
      m['lacquer'],
      skew=h * 0.039,
      exp=0.634,
      rim=(0.006, m['gasket']),
    )
    for i, x in enumerate([0.532, 0.695]):
      lens(
        ('Brake_' if not i else 'Outer') + k,
        p,
        f,
        1,
        x * h,
        0.851 + 0.024 * i,
        0.076,
        0.065,
        m['stop'],
        lift=0.022,
        exp=0.913,
      )
    lens('Signal_R' + k, p, f, 1, 0.685 * h, 0.878, 0.049, 0.026, m['signal'], lift=0.039, exp=0.815)
    lens('Reverse' + k, p, f, 1, 0.42 * h, 0.84, 0.054, 0.024, m['reverse'], lift=0.02, skew=h * 0.006)
    lens('Fog' + k, p, rear, 1, 0.71 * h, 0.325, 0.078, 0.015, m['run'], lift=0.003)
