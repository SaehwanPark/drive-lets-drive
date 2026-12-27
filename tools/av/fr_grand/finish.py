from math import pi
from arches import HANDS, inset
from interior import cabin, vent
from kit import rail, block
from surface import steps
from street import Surround, column, stitch
from fourdoor import console, dial
from twodoor import chassis, jet, lower
from .model import span
from .bridge import shape


def cockpit(spec, p, m, c, w, wrap):
  console(p, m, c, w, True, m['trim'] if wrap else m['rim'])
  if wrap:
    # Continue the instrument hood around to the centre console.
    rail(
      'Cowl',
      [
        (x, -0.193 - 0.106 * (x / 0.44) ** 3, -0.576 - 0.033 * (x / 0.44) ** 2)
        for x in steps(35, 0.02, 0.45)
      ],
      0.029,
      m['seat'],
      p,
    )
    block('Cap', (c, -0.406, -0.65), (0.298, 0.379, 0.184), m['seal'], p, 0.058, (-0.069, -0.191, 0))
    jet('Ring', p, m, c + 0.073, -0.321, -0.531, 0.041)
    vent('LeftCentre', p, m, c - 0.049, -0.322, -0.565, 0.105, 0.068)
    block('Trip', (c - 0.059, -0.399, -0.544), (0.087, 0.019, 0.03), m['display'], p, 0.004)
    for i in range(4):
      dial(p, m, c + 0.084, -0.39 - i * 0.053, -0.537, 0.021, i)
    block('Radio', (c - 0.041, -0.475, -0.568), (0.175, 0.095, 0.033), m['dark'], p, 0.013)
    rail(
      'StackReturn',
      [
        (c + 0.157, -0.283, -0.583),
        (c + 0.167, -0.375, -0.555),
        (c + 0.171, -0.528, -0.544),
        (c + 0.132, -0.685, -0.441),
      ],
      0.013,
      m['trim'],
      p,
    )
  else:
    block('Stereo', (c, -0.446, -0.664), (0.26, 0.298, 0.173), m['dark'], p, 0.033)
    for i, h in enumerate([-1, 1]):
      vent('Stack' + str(i), p, m, c + 0.058 * h, -0.337, -0.576, 0.1, 0.062)
    for i in range(3):
      dial(p, m, c + 0.065 * (i - 1), -0.422, -0.571, 0.026, i)
    block('HeadUnit', (c, -0.522, -0.578), (0.22, 0.065, 0.018), m['gasket'], p, 0.005)
    rail('Strip', [(x, -0.366, -0.585) for x in steps(24, c + 0.133, c + 0.647)], 0.008, m['rim'], p)


def complete(spec, body, p, m, variant):
  wrap = variant != 'tray'
  if variant in ('oval', 'flute'):
    m.update(trimLens=variant)
  skin = shape(spec, p, m)
  panel, deck, f = skin
  front, rear = chassis(p, m, skin, True)
  lower(p, m, front, True)
  span(p, m, True)
  block('High', (0, 0.984, 1.868), (0.31, 0.029, 0.046), m['stop'], p, 0.009)
  for h, k in HANDS:
    if variant == 'oval':
      scoop = [
        (0.274, 0.442),
        (0.389, 0.535),
        (0.446, 0.734),
        (0.454, 0.86),
        (0.419, 0.905),
        (0.307, 0.872),
        (0.251, 0.632),
      ]
    elif variant == 'flute':
      scoop = [
        (0.267, 0.479),
        (0.371, 0.584),
        (0.452, 0.784),
        (0.445, 0.909),
        (0.388, 0.902),
        (0.294, 0.756),
      ]
    else:
      scoop = [(0.217, 0.347), (0.426, 0.544), (0.484, 0.834), (0.432, 0.921), (0.258, 0.877)]
    inset('Duct' + k, p, m, lambda y, z: panel(h, y, z, 0.011), scoop, m['gasket'], 0.007, 'trim')
    if m.get('trimLens'):
      stitch(
        'Bend' + k,
        panel,
        p,
        m,
        h,
        [(0.24, 0.317), (0.388, 0.526), (0.476, 0.717), (0.49, 0.877), (0.471, 0.928)],
        0.009,
        'coat',
        0.012,
      )
      stitch(
        'Divider' + k, panel, p, m, h, [(0.344, 0.616), (0.366, 0.679), (0.392, 0.849)], 0.01, 'dark', 0.022
      )
    else:
      stitch(
        'Bend' + k,
        panel,
        p,
        m,
        h,
        [(0.24, 0.303), (0.433, 0.537), (0.493, 0.709), (0.515, 0.896), (0.492, 0.955)],
        0.012,
        'coat',
        0.016,
      )
    stitch(
      'Sill' + k,
      panel,
      p,
      m,
      h,
      [(0.194, -0.98), (0.188, -0.504), (0.179, 0.282), (0.204, 0.801)],
      0.017,
      'coat',
      0.009,
    )
  from .islands import cells
  from .tray import sunken

  (cells if wrap else sunken)(p, m, f, front, rear, panel)
  spokes = (-0.533, pi + 0.533, 1.375 * pi, 1.625 * pi) if wrap else (-0.674, pi + 0.674, 1.5 * pi)
  group = cabin(spec, body, m, lambda *a: cockpit(*a, wrap), 'reach', spokes, Surround(0.966, 'liner'))
  column(group, 0.436, 0.327)
