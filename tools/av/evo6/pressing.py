"""Separate fenders, door skins and a canopy bounded by two curved screen seals."""

from math import exp, pi, sin, cos
from kit import block, sheet, rail
from surface import curve, mix, steps, blend, well, arc
from .face import join

axles = (-1.255, 1.255)
frame = curve(
  [
    (-join, 0.71, 0.849),
    (-1.235, 0.782, 0.845),
    (-0.932, 0.821, 0.833),
    (-0.772, 0.828, 0.828),
    (-0.34, 0.839, 0.828),
    (0.38, 0.864, 0.831),
    (0.834, 0.878, 0.835),
    (1.286, 0.886, 0.846),
    (1.54, 0.891, 0.833),
    (join, 0.891, 0.849),
  ]
)


def width(y, z):
  b, w = frame(z)
  r = (min(abs(z - a) for a in axles) ** 2 + max(0, y - 0.31715) ** 2) ** 0.5
  flange = max(0, min(1, (0.5 - r) / 0.081))
  flare = flange * flange * (3 - 2 * flange)
  ridge = 0.017 * exp(-(((y - 0.476 - 0.021 * z) / 0.014) ** 2))
  bow = 0.009 * sin(pi * (y - 0.24) / 0.613) - 0.014 * exp(-(((y - 0.223) / 0.074) ** 2))
  return mix(w + bow + ridge, 0.885 - 0.027 * abs(r - 0.418), flare) * min(
    1, (join - abs(z)) / 0.068
  ) + 0.849 * max(0, 1 - (join - abs(z)) / 0.068)


def deck(x, z):
  b, w = frame(z)
  rise = 0.023 + 0.027 * max(0, 1 - (abs(z) - 0.913) / 0.777)
  return x * w, b + rise * (1 - x * x), z


def roof(x, z):
  crown = 1.415 - 0.119 * (z - 0.337) ** 2
  return x * (0.612 + 0.093 * (z - 0.337) ** 2), crown - 0.018 * x * x - 0.026 * x**6, z


def cowl(sign, x):
  return deck(x, -0.93 + 0.103 * x * x if sign < 0 else 1.557 - 0.08 * x * x)


def header(sign, x):
  return roof(x, -0.244 + 0.053 * x * x if sign < 0 else 0.869 - 0.038 * x * x)


def screen(sign, x, t):
  a, b = cowl(sign, x), header(sign, x)
  u, y, z = blend(a, b, t)
  return u + 0.009 * x * sin(pi * t), y + 0.027 * sin(pi * t), z + 0.017 * sign * sin(pi * t)


def side(sign, u, v):
  def edge(s):
    return screen(s, sign, v)

  a, b = edge(-1), edge(1)
  z = mix(a[2], b[2], u)
  x, y, _ = blend(a, b, u)
  end = roof(sign, z)
  home = frame(z)
  y += mix(
    home[0] - mix(frame(a[2])[0], frame(b[2])[0], u),
    end[1] - mix(roof(sign, a[2])[1], roof(sign, b[2])[1], u),
    v,
  )
  x += mix(
    sign * (home[1] - mix(frame(a[2])[1], frame(b[2])[1], u)),
    end[0] - mix(roof(sign, a[2])[0], roof(sign, b[2])[0], u),
    v,
  )
  return x, y, z


def build(p, m, revised=False):
  for s, t in [(-1, 'L'), (1, 'R')]:

    def skin(z, y, d=0):
      return s * (width(y, z) + d), y, z

    edges = [
      (-join, -join),
      (-0.779, -0.818),
      (0.22 if revised else 0.181, 0.225),
      (1.042 if revised else 0.793, 1.074),
      (join, join),
    ]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
      # Use the actual arc as the lower course of a stamping. Each
      # longitudinal line runs all the way up to the shoulder.
      def column(z, v):
        return skin(z, mix(well(z, axles, 0.379, 0.147 + 0.021 * z / join, 0.31715), frame(z)[0], v))

      def panel(u, v):
        z = mix(mix(a[0], a[1], v), mix(b[0], b[1], v), u)
        return column(z, v)

      sheet(
        'Press' + t + str(k),
        [[panel(u, v) for v in steps(27)] for u in steps(113)],
        m['coat'],
        p,
        flip=s < 0,
      )
      if k:
        rail('Shut' + t + str(k), [panel(0, v) for v in steps(42)], 0.0032, m['seal'], p)
    for k, z in enumerate(axles):
      arc(z, s, 0.379, 0.31715, width, m['liner'], p, t + str(k), 0.246)
      rail(
        'Flare' + t + str(k),
        [skin(0.421 * cos(a) + z, 0.31715 + 0.421 * sin(a), 0.001) for a in steps(75, 0, pi)],
        0.004,
        m['coat'],
        p,
      )
    for k, z in enumerate([0.073, 0.937]):
      y = frame(z)[0] - 0.075
      block('Cup' + t + str(k), skin(z, y), (0.018, 0.054, 0.159), m['seal'], p, 0.006, (-0.031, 0, 0))
      block(
        'Lever' + t + str(k),
        skin(z, y + 0.007, 0.013),
        (0.025, 0.033, 0.151),
        m['coat'],
        p,
        0.011,
        (-0.031, 0, 0),
      )
    for k, (a, b, mat) in enumerate(
      [
        (0, 0.042, 'coat'),
        (0.042, 0.462, 'glass'),
        (0.462, 0.507, 'gloss'),
        (0.507, 0.793, 'glass'),
        (0.793, 0.806, 'gloss'),
        (0.806, 0.872, 'glass'),
        (0.872, 1, 'coat'),
      ]
    ):
      sheet(
        'Sash' + t + str(k),
        [[side(s, u, v) for v in steps(29)] for u in steps(17, a, b)],
        m[mat],
        p,
        flip=s < 0,
      )
    for j, v in enumerate([0.008, 0.953, 1]):
      rail(
        'Frame' + t + str(j),
        [side(s, u, v) for u in steps(52, 0.015, 0.939)],
        0.017 if j == 2 else 0.012,
        m['coat' if j == 2 else 'gasket'],
        p,
      )
    for j, u in enumerate([0.047, 0.461, 0.512, 0.869]):
      rail('Gasket' + t + str(j), [side(s, u, v) for v in steps(21, 0.01, 0.987)], 0.011, m['seal'], p)
    sheet(
      'Lid' + t,
      [[deck(x, mix(cowl(s, x)[2], s * join, z)) for x in steps(36, -1, 1)] for z in steps(39)],
      m['coat'],
      p,
      flip=s > 0,
    )
    sheet(
      'Windscreen' + t,
      [[screen(s, x, v) for x in steps(36, -1, 1)] for v in steps(29)],
      m['glass'],
      p,
      flip=s < 0,
    )
    for j, v in enumerate([0, 1]):
      rail('BlackBand' + t + str(j), [screen(s, x, v) for x in steps(62, -1, 1)], 0.014, m['gasket'], p)
    for n in [-1, 1]:
      rail('Post' + t + str(n), [screen(s, n, v) for v in steps(38)], 0.022, m['coat'], p)
  sheet(
    'Roof',
    [[roof(x, mix(header(-1, x)[2], header(1, x)[2], u)) for x in steps(36, -1, 1)] for u in steps(43)],
    m['coat'],
    p,
    flip=True,
  )
  return deck
