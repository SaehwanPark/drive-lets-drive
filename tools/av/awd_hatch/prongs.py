"""Paired U-shaped daytime lamps. Dark red folded edges continue into the hatch."""

from arches import HANDS
from kit import rail
from street import lens, turnback
from surface import steps


def forks(p, m, f, panel, front, rear):
  lens('Comb', p, f, -1, 0, 0.626, 0.412, 0.073, m['gloss'], exp=0.295)
  rail(
    'BrowChrome',
    [f(-1, x, 0.603 + 0.021 * (x / 0.39) ** 2, 0.024) for x in steps(36, -0.39, 0.39)],
    0.008,
    m['foil'],
    p,
  )
  cut = m.get('pattern')
  lens(
    'CenterDuct',
    p,
    front,
    -1,
    0,
    0.297,
    0.51,
    0.112,
    m['seal'],
    exp=0.32,
    lift=0.002 if cut else 0.007,
    bevel=0.003 if cut else 0.012,
  )
  for i in range(3):
    rail(
      'Rib' + str(i),
      [front(-1, x, 0.25 + i * 0.056, 0.007 if cut else 0.026) for x in steps(32, -0.462, 0.462)],
      0.008,
      m['dark'],
      p,
    )
  for h, k in HANDS:
    lens('Duct' + k, p, front, -1, 0.679 * h, 0.327, 0.128, 0.127, m['gloss'], exp=0.373, slope=0.027 * h)
    rail('Vein' + k, [front(-1, h * x, 0.328, 0.024) for x in steps(24, 0.568, 0.801)], 0.013, m['trim'], p)
    lens('Well' + k, p, f, -1, 0.588 * h, 0.638, 0.208, 0.072, m['gloss'], skew=0.019 * h, exp=0.408)
    for i, x in enumerate([0.487, 0.644]):
      lens(
        ('Head_' if i and not cut else 'Dip' + str(i)) + k,
        p,
        f,
        -1,
        x * h,
        0.643,
        0.043,
        0.039,
        m['lens'],
        exp=0.945,
        lift=0.026,
        rim=(0.004, m['trim']),
      )
      lens(
        ('Head_' + k if i and cut else 'Bulb' + k + str(i)),
        p,
        f,
        -1,
        x * h,
        0.649,
        0.022,
        0.021,
        m['head'],
        exp=1,
        lift=0.04,
      )
      rail(
        'Guide' + k + str(i),
        [
          f(-1, (x + u) * h, y, 0.037)
          for u, y in [
            (-0.061, 0.668),
            (-0.054, 0.61),
            (-0.04, 0.593),
            (0.042, 0.598),
            (0.059, 0.615),
            (0.066, 0.684),
          ]
        ],
        0.009,
        m['head'],
        p,
      )
    lens('Signal_F' + k, p, f, -1, 0.746 * h, 0.657, 0.028, 0.039, m['signal'], lift=0.019)
    lens(
      'Amber' + k,
      p,
      f,
      1,
      h * 0.585,
      0.806,
      0.218,
      0.084,
      m['lacquer'],
      skew=0.038 * h,
      slope=0.046 * h,
      rim=(0.004, m['seal']),
    )
    turnback(p, m, h, k, f, panel, 0.742, 1.821, 2.023, 0.782, 0.891, False)
    if cut:
      from .fold import light

      light(p, m, h, k, f, cut in ('braid', 'curve'))
    else:
      for i in [0, 1]:
        rail(
          ('Brake_' if i == 0 else 'Light') + k,
          [
            f(1, h * x, y - i * 0.029, 0.026)
            for x, y in [
              (0.401, 0.799),
              (0.452, 0.831),
              (0.71, 0.873),
              (0.75, 0.856),
              (0.765, 0.827),
              (0.716, 0.82),
            ]
          ],
          0.01,
          m['stop'],
          p,
        )
    lens('Signal_R' + k, p, f, 1, h * 0.636, 0.782, 0.096, 0.018, m['signal'], lift=0.029, skew=h * 0.016)
    lens('Reverse' + k, p, f, 1, 0.449 * h, 0.743, 0.06, 0.019, m['reverse'], lift=0.024, skew=h * 0.009)
    lens('Band' + k, p, rear, 1, 0.686 * h, 0.351, 0.103, 0.014, m['run'])
