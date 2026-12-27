"""Wheel-led stance. Work outwards from both centres and over the tyres."""

from math import exp
from kit import block, rail, sheet
from surface import arc, well, curve, steps


def build(p, m):
  ax = (-1.2, 1.2)
  radius = 0.348
  up = curve(
    [
      (-1.987, 0.617),
      (-1.618, 0.699),
      (-1.255, 0.748),
      (-0.693, 0.805),
      (-0.036, 1.266),
      (0.111, 1.325),
      (0.674, 1.335),
      (0.845, 1.319),
      (1.662, 0.961),
      (1.87, 0.897),
      (2.019, 0.827),
    ]
  )

  def level(z):
    return min(up(z)[0] - 0.017, 0.823 + 0.015 * z)

  def lat(y, z):
    dz = min(abs(z - a) for a in ax)
    return (
      0.786
      + 0.0265 * exp(-((dz / 0.426) ** 6))
      - 0.044 * (abs(z) / 2) ** 7
      - 0.41 * max(0, y - level(z))
      - 0.118 * max(0, 0.51 - y)
    )

  for hand, tag in [(-1, 'L'), (1, 'R')]:

    def point(y, z, dx=0):
      return hand * (lat(y, z) + dx), y, z

    for n, z in enumerate(ax):
      arc(z, hand, radius, 0.2946, lat, m['seal'], p, tag + str(n))
    for n, (start, end) in enumerate([(-1.987, -0.771), (-0.771, 0.566), (0.566, 2.019)]):

      def bottom(z):
        return well(z, ax, radius, 0.179, 0.2946)

      sheet(
        'Stamped' + tag + str(n),
        [[point(y, z) for y in steps(12, bottom(z), up(z)[0] - 0.01)] for z in steps(138, start, end)],
        m['coat'],
        p,
        flip=hand < 0,
      )
    for n, z in enumerate([-0.771, 0.566]):
      rail('Gap' + tag + str(n), [point(y, z) for y in steps(38, 0.186, level(z))], 0.003, m['seal'], p)
    for n, (start, end) in enumerate([(-1.946, -1.562), (-0.843, 0.842), (1.562, 1.993)]):
      sheet(
        'Moulding' + tag + str(n),
        [[point(y, z, 0.004) for y in [0.537, 0.568]] for z in steps(60, start, end)],
        m['seal'],
        p,
        flip=hand < 0,
      )
    block('Knob' + tag, (hand * 0.783, 0.733, 0.413), (0.023, 0.051, 0.163), m['dark'], p, 0.008)
    for n, (u, v, c, d) in enumerate([(-0.673, 0.465, 0.068, 0.405), (0.593, 1.618, 0.555, 0.772)]):
      grid = []
      for f in steps(38):
        y = 0.839 + 0.427 * f
        grid.append([point(y, z, 0.008) for z in steps(31, (1 - f) * u + f * c, (1 - f) * v + f * d)])
      sheet('Daylight' + tag + str(n), grid, m['glass'], p, flip=hand > 0)
      rail('Low' + tag + str(n), grid[0], 0.014, m['seal'], p)
  for n, (u, v, k) in enumerate(
    [
      (-1.987, -0.682, 'coat'),
      (-0.682, 0.008, 'glass'),
      (0.008, 0.828, 'coat'),
      (0.828, 1.746, 'glass'),
      (1.746, 2.019, 'coat'),
    ]
  ):
    sheet(
      'Canopy' + str(n),
      [
        [(x * lat(up(z)[0] - 0.01, z), up(z)[0] - 0.01 * x * x, z) for x in steps(24, 1, -1)]
        for z in steps(64, u, v)
      ],
      m[k],
      p,
    )
