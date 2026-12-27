"""Project the long canted hatch and shallow, straight shoulder from above."""

from kit import sheet, rail
from surface import arc, curve, well, steps


def build(p, m):
  top = curve(
    [
      (-1.979, 0.64),
      (-1.47, 0.725),
      (-0.808, 0.798),
      (-0.277, 1.219),
      (-0.103, 1.314),
      (0.189, 1.335),
      (0.691, 1.318),
      (0.954, 1.278),
      (1.799, 0.906),
      (1.953, 0.851),
      (2.026, 0.813),
    ]
  )

  def belt(z):
    return min(0.791 + 0.025 * z, top(z)[0] - 0.038)

  def width(y, z):
    return (
      0.807
      - 0.056 * max(0, (abs(z) - 1.56) / 0.47) ** 2
      - 0.309 * max(0, y - belt(z))
      - 0.059 * max(0, 0.54 - y)
    )

  ax = (-1.2, 1.2)
  for s, t in [(-1, 'L'), (1, 'R')]:

    def point(y, z):
      return (s * width(y, z), y, z)

    sheet(
      'Door' + t,
      [
        [point(y, z) for y in steps(7, well(z, ax, 0.36, 0.18, 0.2946), belt(z))]
        for z in steps(238, -1.979, 2.026)
      ],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, (start, end, mat) in enumerate(
      [
        (-1.979, -0.717, 'coat'),
        (-0.717, 0.505, 'glass'),
        (0.505, 0.585, 'coat'),
        (0.585, 1.694, 'glass'),
        (1.694, 2.026, 'coat'),
      ]
    ):
      sheet(
        'Sash' + t + str(i),
        [[point(y, z) for y in steps(8, belt(z), top(z)[0] - 0.018)] for z in steps(50, start, end)],
        m[mat],
        p,
        flip=s < 0,
      )
    for i, z in enumerate(ax):
      arc(z, s, 0.36, 0.2946, width, m['liner'], p, t + str(i))
    rail('Rubber' + t, [point(belt(z), z) for z in steps(72, -0.718, 1.7)], 0.012, m['gasket'], p)
    for i, z in enumerate([-0.692, 0.562]):
      rail('Gap' + t + str(i), [point(y, z) for y in steps(20, 0.181, belt(z))], 0.0026, m['gasket'], p)
    rail('Ridge' + t, [point(top(z)[0] - 0.018, z) for z in steps(108, -0.787, 1.785)], 0.021, m['coat'], p)
  for n, (lo, hi, key) in enumerate(
    [
      (-1.979, -0.797, 'coat'),
      (-0.797, -0.146, 'glass'),
      (-0.146, 0.854, 'coat'),
      (0.854, 1.778, 'glass'),
      (1.778, 2.026, 'coat'),
    ]
  ):
    sheet(
      'Archway' + str(n),
      [
        [(u * width(top(z)[0] - 0.018, z), top(z)[0] - 0.018 * u * u, z) for u in steps(25, -1, 1)]
        for z in steps(49, lo, hi)
      ],
      m[key],
      p,
      flip=True,
    )
