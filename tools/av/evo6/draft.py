"""Swept shell. The roof, rain rails and belt share a common set of station planes."""

from kit import rail, sheet, block
from surface import steps, curve, arc, well, mix
from .face import join
from math import exp

station = curve(
  [
    (-join, 0.733, 0.849, 0.710, 0.849),
    (-1.39, 0.796, 0.876, 0.758, 0.783),
    (-1.021, 0.854, 0.844, 0.793, 0.774),
    (-0.895, 0.872, 0.838, 0.815, 0.749),
    (-0.564, 1.151, 0.829, 0.826, 0.695),
    (-0.295, 1.344, 0.828, 0.836, 0.636),
    (-0.148, 1.39, 0.829, 0.84, 0.612),
    (0.323, 1.415, 0.833, 0.847, 0.604),
    (0.735, 1.389, 0.839, 0.862, 0.614),
    (0.917, 1.342, 0.845, 0.869, 0.639),
    (1.231, 1.128, 0.865, 0.88, 0.707),
    (1.486, 0.953, 0.863, 0.893, 0.758),
    (join, 0.914, 0.849, 0.891, 0.849),
  ]
)
axles = (-1.255, 1.255)


def width(y, z):
  h, w, b, c = station(z)
  if y > b:
    return mix(w, c, (y - b) / max(h - b - 0.023, 0.001))
  r = (min(abs(z - k) for k in axles) ** 2 + max(0, y - 0.31715) ** 2) ** 0.5
  t = max(0, min(1, min(join - abs(z), b - y) * 20))
  return min(
    0.885,
    w
    + t
    * (
      0.024 * exp(-(((r - 0.401) / 0.056) ** 2))
      + 0.009 * exp(-(((y - 0.498 - 0.026 * z) / 0.011) ** 2))
      - 0.062 * (y - 0.589) ** 2
    ),
  )


def top(u, z):
  h, w, b, c = station(z)
  return u * c, h - 0.023 * u * u, z


def build(p, m, revised=False):
  for t, s in [('L', -1), ('R', 1)]:

    def wall(z, u):
      h, w, b, c = station(z)
      y = mix(well(z, axles, 0.38, 0.146 + 0.021 * z / join, 0.31715), b, u)
      return s * width(y, z), y, z

    sheet(
      'Thigh' + t,
      [[wall(z, u) for u in steps(15)] for z in steps(324, -join, join)],
      m['coat'],
      p,
      flip=s < 0,
    )
    for j, a in enumerate(axles):
      arc(a, s, 0.38, 0.31715, width, m['liner'], p, t + str(j), 0.234)

    def point(y, z):
      return (s * width(y, z), y, z)

    def x(side, u):
      z = side
      h, w, b, c = station(z)
      return s * mix(w, c, u), mix(b, h - 0.023, u), z

    for j, (a, b, mat) in enumerate(
      [
        (-join, -0.749, 'coat'),
        (-0.749, 0.207, 'glass'),
        (0.207, 0.277, 'gloss'),
        (0.277, 1.283, 'glass'),
        (1.283, join, 'coat'),
      ]
    ):
      # The end sections shrink into the deck at the bumper, so keep
      # a full edge outside the zero-rise station.
      sheet(
        'SideWindow' + t + str(j),
        [[x(z, u) for u in steps(5)] for z in steps(72, max(-1.678, a), min(1.678, b))],
        m[mat],
        p,
        flip=s < 0,
      )
    for label, u, r, key in [
      ('Gutter', 1, 0.019 if revised else 0.026, 'coat'),
      ('Upper', 0.935, 0.014, 'seal'),
      ('Trim', 0, 0.012, 'seal'),
    ]:
      rail(label + t, [x(z, u) for z in steps(110, -0.775, 1.324)], r, m[key], p)
    for j, (a, b, thick) in enumerate(
      [
        (-0.749, -0.775, 0.021 if revised else 0.036),
        (0.196, 0.20, 0.011),
        (0.291, 0.284, 0.012),
        (0.972, 1.019, 0.009),
        (1.277, 1.281, 0.033),
      ]
    ):
      rail(
        'Frame' + str(j) + t,
        [x(mix(a, b, u), u) for u in steps(12)],
        thick,
        m['coat'] if j in (0, 4) else m['gloss'],
        p,
      )
    for j, z in enumerate([-0.772, 0.224, 1.13]):
      rail('Cut' + t + str(j), [wall(z - 0.034 * (1 - u), u) for u in steps(68)], 0.003, m['gasket'], p)
    for j, z in enumerate([0.089, 0.991]):
      y = station(z)[2] - 0.062
      block('Grip' + t + str(j), point(y, z), (0.026, 0.036, 0.153), m['coat'], p, 0.009, (-0.03, 0, 0))
      block(
        'Recess' + t + str(j), point(y - 0.015, z), (0.019, 0.04, 0.143), m['dark'], p, 0.007, (-0.03, 0, 0)
      )
  for j, (a, b, mat) in enumerate(
    [
      (-join, -0.904, 'coat'),
      (-0.904, -0.25, 'glass'),
      (-0.25, 0.858, 'coat'),
      (0.858, 1.47, 'glass'),
      (1.47, join, 'coat'),
    ]
  ):
    sheet(
      'Loft' + str(j),
      [[top(x, z) for x in steps(26, -1, 1)] for z in steps(58, a, b)],
      m[mat],
      p,
      flip=True,
    )
    if mat == 'glass':
      for k, z in enumerate([a, b]):
        rail('Seal' + str(j) + str(k), [top(x, z) for x in steps(51, -1, 1)], 0.017, m['seal'], p)
  return top
