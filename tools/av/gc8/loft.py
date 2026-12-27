"""Continuous longitudinal sections, with a window mask on each flank."""

from math import exp
from kit import sheet, rail
from surface import steps, curve, well, arc, mix
from .ends import join

belt = curve(
  [
    (-1.71, 0.764),
    (-1.372, 0.807),
    (-0.858, 0.862),
    (-0.157, 0.884),
    (0.693, 0.914),
    (1.22, 0.943),
    (1.71, 0.949),
  ]
)
roof = curve(
  [
    (-1.71, 0.791),
    (-0.994, 0.894),
    (-0.884, 0.927),
    (-0.331, 1.298),
    (-0.157, 1.368),
    (0.28, 1.405),
    (0.722, 1.394),
    (0.917, 1.352),
    (1.437, 1.045),
    (1.602, 0.984),
    (1.71, 0.976),
  ]
)


def width(y, z):
  blend = min(1, (join - abs(z)) * 4.97)
  hip = exp(-(((abs(z) - 1.26) / 0.328) ** 2))
  return 0.832 + blend * (
    0.013 * hip - 0.082 * (y - 0.591) ** 2 - 0.016 * (1 - hip) - 0.022 * ((y - 0.496) * 2) ** 6
  )


def build(p, m):
  axles = (-1.26, 1.26)
  zs = steps(224, -join, join)

  def upper(z):
    return roof(z)[0] - 0.027

  def glass(y, z):
    low = belt(z)[0]
    return width(low, z) - 0.358 * (y - low)

  for s, k in ((-1, 'L'), (1, 'R')):

    def lower(y, z):
      return s * width(y, z), y, z

    sheet(
      'Wings' + k,
      [[lower(y, z) for y in steps(23, well(z, axles, 0.365, 0.16, 0.3057), belt(z)[0])] for z in zs],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, c in enumerate(axles):
      arc(c, s, 0.365, 0.3057, width, m['liner'], p, k + str(i), 0.363)

    def high(t, z):
      h = mix(belt(z)[0], upper(z), t)
      return s * glass(h, z), h, z

    for i, (start, end, mat) in enumerate(
      [
        (-1.709, -0.808, 'coat'),
        (-0.808, 0.157, 'glass'),
        (0.157, 0.243, 'seal'),
        (0.243, 1.122, 'glass'),
        (1.122, 1.709, 'coat'),
      ]
    ):
      sheet(
        'Light' + k + str(i),
        [[high(t, z) for t in steps(4)] for z in steps(56, start, end)],
        m[mat],
        p,
        flip=s < 0,
      )
    rail('Window' + k, [high(0, z) for z in steps(68, -0.826, 1.132)], 0.014, m['seal'], p)
    rail('RainChannel' + k, [high(1, z) for z in steps(92, -0.91, 1.451)], 0.026, m['coat'], p)
    rail('Shutline' + k, [high(0.935, z) for z in steps(93, -0.804, 1.128)], 0.014, m['seal'], p)
    rail(
      'SidePress' + k, [lower(belt(z)[0] - 0.051, z) for z in steps(80, -1.698, 1.698)], 0.006, m['coat'], p
    )
    rail('Waist' + k, [lower(0.566, z) for z in steps(68, -0.934, 0.934)], 0.014, m['coat'], p)
    for i, z in enumerate((-0.788, 0.2, 1.114)):
      rail(
        'Door' + k + str(i),
        [lower(y, z) for y in steps(16, well(z, axles, 0.367, 0.228, 0.3057), belt(z)[0])],
        0.0036,
        m['seal'],
        p,
      )

  def top(v, z):
    h = roof(z)[0]
    return v * glass(h - 0.027, z), h - 0.027 * v * v, z

  for i, (a, b, t) in enumerate(
    [
      (-join, -0.877, 'coat'),
      (-0.877, -0.223, 'glass'),
      (-0.223, 0.895, 'coat'),
      (0.895, 1.507, 'glass'),
      (1.507, join, 'coat'),
    ]
  ):
    sheet(
      'Crown' + str(i), [[top(v, z) for v in steps(32, -1, 1)] for z in steps(62, a, b)], m[t], p, flip=True
    )
    if t == 'glass':
      for j, z in enumerate((a, b)):
        rail('Rubber' + str(i) + str(j), [top(v, z) for v in steps(44, -1, 1)], 0.012, m['seal'], p)
