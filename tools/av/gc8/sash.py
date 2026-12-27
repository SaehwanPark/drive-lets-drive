"""Side elevation study. Specify height from the door opening outwards."""

from kit import sheet, rail, block
from surface import steps, curve, well, arc
from .model import fog


def build(p, m):
  crown = curve(
    [
      (-2.105, 0.681),
      (-1.273, 0.802),
      (-0.934, 0.867),
      (-0.26, 1.342),
      (-0.081, 1.388),
      (0.37, 1.405),
      (0.864, 1.37),
      (1.522, 0.948),
      (2.101, 0.906),
    ]
  )

  def sill(z):
    return min(0.906, 0.853 + 0.04 * z, crown(z)[0] - 0.008)

  def width(y, z):
    return 0.837 - 0.044 * (y - 0.526) ** 2 - 0.089 * max(0, abs(z) - 1.57) - 0.342 * max(0, y - sill(z))

  stations = steps(250, -2.102, 2.102)
  centers = (-1.26, 1.26)
  for s, t in [(-1, 'L'), (1, 'R')]:
    fog(p, m, s)

    def xy(y, z):
      return s * width(y, z), y, z

    sheet(
      'Door' + t,
      [[xy(y, z) for y in steps(6, well(z, centers, 0.363, 0.154, 0.3057), sill(z))] for z in stations],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, c in enumerate(centers):
      arc(c, s, 0.363, 0.3057, width, m['liner'], p, t + str(i))
    for i, (a, b, mat) in enumerate(
      [
        (-2.102, -0.801, 'coat'),
        (-0.801, 0.223, 'glass'),
        (0.223, 0.322, 'seal'),
        (0.322, 1.228, 'glass'),
        (1.228, 2.102, 'coat'),
      ]
    ):
      sheet(
        'Side' + str(i) + t,
        [[xy(y, z) for y in steps(4, sill(z), crown(z)[0] - 0.007)] for z in steps(42, a, b)],
        m[mat],
        p,
        flip=s < 0,
      )
    rail('Rubber' + t, [xy(sill(z), z) for z in steps(55, -0.861, 1.33)], 0.014, m['seal'], p)
    rail('Top' + t, [xy(crown(z)[0] - 0.007, z) for z in steps(70, -0.881, 1.269)], 0.017, m['coat'], p)
    for i, z in enumerate((-0.805, 0.256, 1.14)):
      rail(
        'Gap' + t + str(i),
        [xy(y, z) for y in steps(12, well(z, centers, 0.364, 0.226, 0.3057), sill(z))],
        0.004,
        m['seal'],
        p,
      )
    for z in (0.13, 0.998):
      block(
        'Handle' + t + str(z), (s * 0.834, 0.803 + 0.034 * z, z), (0.026, 0.037, 0.164), m['dark'], p, 0.011
      )
  for i, (a, b, mat) in enumerate(
    [
      (-2.102, -0.924, 'coat'),
      (-0.924, -0.286, 'glass'),
      (-0.286, 0.904, 'coat'),
      (0.904, 1.461, 'glass'),
      (1.461, 2.102, 'coat'),
    ]
  ):

    def top(x, z):
      h = crown(z)[0]
      return (x * width(h - 0.007, z), h - 0.007 * x * x, z)

    sheet(
      'Top' + str(i), [[top(x, z) for x in steps(22, -1, 1)] for z in steps(50, a, b)], m[mat], p, flip=True
    )
  block('Snout', (0, 0.845, -1.34), (0.51, 0.111, 0.47), m['coat'], p, 0.038, (-0.093, 0, 0))
  block('Duct', (0, 0.838, -1.577), (0.443, 0.056, 0.015), m['seal'], p, 0.005)
