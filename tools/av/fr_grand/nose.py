"""Side-view contrast from the deep lens assembly or separate small slits."""

from street import lens
from kit import rail
from surface import steps


def glass(p, m, front, h, k, curved):
  if curved:
    lens(
      'Shade' + k,
      p,
      front,
      -1,
      h * 0.712,
      0.431,
      0.111,
      0.029,
      m['seal'],
      skew=h * 0.01,
      lift=0.013,
      exp=0.827,
    )
    lens(
      'Signal_F' + k,
      p,
      front,
      -1,
      h * 0.715,
      0.435,
      0.094,
      0.02,
      m['signal'],
      skew=h * 0.01,
      lift=0.026,
      exp=0.831,
    )
    lens(
      'Flash' + k, p, front, -1, h * 0.634, 0.426, 0.029, 0.017, m['reflector'], skew=h * 0.003, lift=0.033
    )
    rail(
      'Bench' + k,
      [front(-1, h * x, 0.293 + 0.013 * (x - 0.622), 0.022) for x in steps(24, 0.549, 0.768)],
      0.006,
      m['trim'],
      p,
    )
  else:
    lens(
      'Signal_F' + k,
      p,
      front,
      -1,
      h * 0.731,
      0.426,
      0.062,
      0.023,
      m['signal'],
      skew=h * 0.003,
      lift=0.025,
      exp=0.73,
    )
    lens('Clear' + k, p, front, -1, h * 0.625, 0.417, 0.036, 0.017, m['reflector'], lift=0.026)
    for j in range(3):
      rail(
        'Fin' + k + str(j),
        [front(-1, h * x, 0.249 + j * 0.045, 0.019) for x in steps(25, 0.552, 0.747)],
        0.006,
        m['trim'],
        p,
      )
