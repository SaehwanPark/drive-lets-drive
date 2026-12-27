"""Fender led study. Twin shoulders rolled into a shallow bonnet."""

from kit import sheet, rail, block
from surface import steps, curve, well, arc, blend, mix
from math import exp


def build(p, m):
  centers = (-1.26, 1.26)

  def flare(z):
    return exp(-(((abs(z) - 1.26) / 0.376) ** 2))

  def x(y, z):
    return 0.822 + 0.023 * flare(z) - 0.127 * (y - 0.568) ** 2 - 0.084 * max(0, abs(z) - 1.684)

  deck = curve(
    [(-2.114, 0.697), (-1.26, 0.815), (-0.922, 0.868), (0.993, 0.934), (1.59, 0.961), (2.126, 0.881)]
  )

  def shoulder(z):
    return deck(z)[0] + 0.031 * flare(z)

  def row(u, z):
    return u * x(shoulder(z), z), deck(z)[0] + 0.02 * (1 - u * u) + 0.031 * flare(z) * u**8, z

  zs = steps(244, -2.114, 2.126)
  sheet('Clamp', [[row(u, z) for u in steps(32, -1, 1)] for z in zs], m['coat'], p, flip=True)
  for s, t in [(-1, 'L'), (1, 'R')]:
    sheet(
      'Hip' + t,
      [
        [(s * x(y, z), y, z) for y in steps(14, well(z, centers, 0.363, 0.154, 0.3057), shoulder(z))]
        for z in zs
      ],
      m['coat'],
      p,
      flip=s < 0,
    )
    rail('Fold' + t, [row(s, z) for z in zs], 0.007, m['coat'], p)
    for i, c in enumerate(centers):
      arc(c, s, 0.363, 0.3057, x, m['liner'], p, t + str(i))
    for z in (-0.706, 0.301, 1.12):
      rail(
        'Seal' + t + str(z),
        [(s * x(y, z), y, z) for y in steps(10, well(z, centers, 0.369, 0.207, 0.3057), shoulder(z))],
        0.004,
        m['seal'],
        p,
      )
    block('Pocket' + t, (s * 0.612, 0.343, -2.164), (0.303, 0.185, 0.045), m['gasket'], p, 0.021)
    block(
      'Heat' + t, (s * 0.49, 0.851, -1.275), (0.202, 0.035, 0.278), m['black'], p, 0.015, (-0.174, 0, 0)
    )

  def cab(s, t, u):
    a = (s * 0.785, 0.808 + u * 0.084, mix(-0.899, 1.616, u))
    b = (s * (0.643 - 0.034 * (u - 0.5) ** 2), 1.366 - 0.138 * (u - 0.5) ** 2, mix(-0.196, 0.922, u))
    return blend(a, b, t)

  for s in (-1, 1):
    for i, (a, b, mat) in enumerate(
      [
        (0, 0.042, 'coat'),
        (0.042, 0.473, 'glass'),
        (0.473, 0.512, 'black'),
        (0.512, 0.842, 'glass'),
        (0.842, 1, 'coat'),
      ]
    ):
      sheet(
        'Flank' + str(i) + str(s),
        [[cab(s, t, u) for t in steps(6)] for u in steps(19, a, b)],
        m[mat],
        p,
        flip=s < 0,
      )
    u = 1 if s > 0 else 0
    sheet(
      'Screen' + str(s),
      [[cab(x, t, u) for x in steps(15, -1, 1)] for t in steps(6)],
      m['glass'],
      p,
      flip=s < 0,
    )
  sheet(
    'Cap',
    [
      [(x, y + 0.039 * (1 - v * v), z) for v in steps(16, -1, 1) for x, y, z in [cab(v, 1, u)]]
      for u in steps(27)
    ],
    m['coat'],
    p,
    flip=True,
  )

  def duct(v, u):
    return (v * (0.287 - 0.068 * u), 0.904 - 0.081 * v**6 + 0.022 * u, mix(-1.644, -1.06, u))

  sheet('Inlet', [[duct(v, u) for v in steps(24, -1, 1)] for u in steps(9)], m['coat'], p, flip=True)
  block('Slot', (0, 0.84, -1.634), (0.502, 0.104, 0.021), m['black'], p, 0.009)
