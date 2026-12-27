"""Deep intake, swept projector ledges and four distinct rear pipes."""

from math import pi
from kit import block, rail
from arches import HANDS, inset
from street import Surround, column, mirrors, stitch, registration, bumper, barrel, lens, turnback
from interior import cabin, vent
from surface import steps
from fourdoor import doors, console, dial, bench
from .model import wing, duct
from .rampart import shape


def cockpit(spec, p, m, c, w, rise):
  console(p, m, c, w, True, m['foil'] if rise else m['lacquer'])
  block('Stack', (c, -0.48, -0.657), (0.273, 0.374, 0.154), m['seat'], p, 0.038)
  block('Screen', (c, -0.437, -0.574), (0.187, 0.107, 0.013), m['gloss'], p, 0.005)
  for i, h in enumerate((-1, 1)):
    vent('Fresh' + str(i), p, m, c + h * 0.069, -0.338, -0.592, 0.094, 0.057)
    rail(
      'Band' + str(i),
      [(c + h * 0.129, -0.316, -0.59), (c + h * 0.112, -0.459, -0.569), (c + h * 0.107, -0.564, -0.532)],
      0.005,
      m['rim'],
      p,
    )
  block('Hazard', (c, -0.338, -0.562), (0.027, 0.038, 0.015), m['lacquer'], p, 0.005)
  for n in range(3):
    dial(p, m, c + 0.073 * (n - 1), -0.54, -0.561, 0.026, n)
  y = -0.233 if rise else -0.264
  block('Pod', (c, y, -0.77), (0.247, 0.087, 0.234), m['seat'], p, 0.031)
  block('LCD', (c, y, -0.652), (0.178, 0.051, 0.011), m['gasket'], p, 0.005)
  for j in range(9):
    height = 0.011 + 0.0021 * j
    block(
      'Boost' + str(j),
      (c - 0.067 + 0.016 * j, y + height / 2 - 0.014, -0.645),
      (0.009, height, 0.003),
      m['detail' if j < 6 else 'needle'],
      p,
      0.001,
    )


def nose(p, m, f, b, rise):
  # Rounded six-sided outline swept along the nose.
  span = 0.332 if rise else 0.371
  if m.get('snug'):
    # Clear the swept upper bumper. The grille maintains its outline
    # across the joint where the beam stands proud of the body shell.
    base = f

    def f(direction, x, y, z):
      a = base(direction, x, y, z)
      if direction > 0 or abs(x) > 0.378 or y >= 0.55:
        return a
      return (x, y, min(a[-1], b(direction, x, y, z)[-1]))

    lens('Mesh', p, f, -1, 0, 0.602, span, 0.117, m['gasket'], exp=0.368, rim=(0.006, m['dark']))
  else:
    lens('Mesh', p, f, -1, 0, 0.598, span, 0.114, m['gasket'], exp=0.59, rim=(0.008, m['dark']))
  for n in range(5):
    w = span * (0.811 + 0.063 * (2 - abs(2 - n)))
    rail(
      'Lattice' + str(n), [f(-1, x, 0.51 + 0.044 * n, 0.023) for x in steps(28, -w, w)], 0.004, m['seal'], p
    )
  for h, k in HANDS:
    if m.get('rows'):
      for n in range(8):
        x = (n + 0.5) * 0.034 * h
        rail('Net' + k + str(n), [f(-1, x, y, 0.025) for y in steps(17, 0.51, 0.699)], 0.0028, m['dark'], p)
    rail(
      'Hex' + k,
      [
        f(-1, h * x, y, 0.024)
        for x, y in [
          (0, 0.717),
          (span - 0.044, 0.717),
          (span + 0.008, 0.627),
          (span - 0.033, 0.491),
          (0, 0.491),
        ]
      ],
      0.012,
      m['dark' if m.get('rows') else ('rim' if rise else 'seal')],
      p,
    )
    lens(
      'Nest' + k,
      p,
      f,
      -1,
      0.598 * h,
      0.638,
      0.224,
      0.079,
      m['seal'],
      skew=0.039 * h,
      slope=-0.014 * h,
      rim=(0.006, m['gasket']),
    )
    lens(
      'Head_' + k,
      p,
      f,
      -1,
      0.638 * h,
      0.635,
      0.064,
      0.055,
      m['head'],
      exp=0.96,
      lift=0.03,
      rim=(0.005, m['foil']),
    )
    lens(
      'Beam' + k,
      p,
      f,
      -1,
      0.489 * h,
      0.613,
      0.055,
      0.041,
      m['reflector'],
      lift=0.024,
      exp=0.84,
      skew=0.014 * h,
    )
    arc = (
      [(0.506, 0.672), (0.722, 0.719), (0.769, 0.707), (0.729, 0.619), (0.575, 0.58), (0.548, 0.587)]
      if rise
      else [(0.398, 0.587), (0.458, 0.558), (0.728, 0.61), (0.799, 0.696)]
    )
    rail('Hook' + k, [f(-1, h * x, y, 0.034) for x, y in arc], 0.009, m['head'], p)
    lens('Pocket' + k, p, b, -1, h * 0.659, 0.342, 0.134, 0.104, m['gasket'], slope=0.024 * h, exp=0.478)
    lens('Signal_F' + k, p, b, -1, h * 0.671, 0.407, 0.107, 0.021, m['signal'], lift=0.022, skew=0.005 * h)
    lens(
      'Fog' + k,
      p,
      b,
      -1,
      h * 0.667,
      0.302,
      0.051,
      0.049,
      m['reflector' if rise else 'dark'],
      exp=1,
      lift=0.027,
      rim=(0.006, m['rim']),
    )
  lens('Ram', p, b, -1, 0, 0.307, 0.47, 0.078, m['gasket'], exp=0.31, rim=(0.009, m['seal']))


def complete(spec, body, p, m, variant):
  rise = variant != 'blade'
  if variant in ('net', 'cross'):
    m.update(snug=True, rows=variant == 'net')
  m.update(round=True, stopAt='bias', lined=True)
  panel, deck, f = shape(spec, p, m)
  doors(p, m, panel, 0.286, 1.339, -0.86, 0.904, belt_end=0.948, finish=True)
  duct(p, m, deck, rise)
  wing(p, m, True)
  front = bumper(
    p,
    m,
    -1,
    2.2,
    0.88,
    0.156,
    [
      (0.132, 0.027, 'seal'),
      (0.185, 0.013, 'coat'),
      (0.246, 0.02, 'coat'),
      (0.421, 0, 'coat'),
      (0.536, 0.031, 'seal'),
      (0.55, 0.076, None),
    ],
  )
  rear = bumper(
    p,
    m,
    1,
    2.2,
    0.879,
    0.15,
    [
      (0.148, 0.039, 'seal'),
      (0.268, 0.025, 'seal'),
      (0.33, 0.017, 'coat'),
      (0.469, 0, 'coat'),
      (0.563, 0.048, None),
    ],
  )
  nose(p, m, f, front, rise)
  registration(p, m, 2.165, 0.733)
  block('Tray', (0, 0.189, 1.96), (1.47, 0.107, 0.394), m['gasket'], p, 0.032)
  for n in [-2, -1, 1, 2]:
    block(
      'Fence' + str(n), (0.153 * n, 0.211, 2.114), (0.022, 0.141, 0.196), m['seal'], p, 0.007, (-0.15, 0, 0)
    )
  for h, k in HANDS:
    mirrors(p, m, h, k, 0.958, 0.966, -0.596, 1)
    stitch('Sill' + k, panel, p, m, h, [(0.157, -0.935), (0.176, 0.852)], 0.024, 'coat', 0.012)
    stitch('SillEdge' + k, panel, p, m, h, [(0.137, -0.925), (0.153, 0.896)], 0.012, 'seal', 0.014)
    inset(
      'Fender' + k,
      p,
      m,
      lambda y, z: panel(h, y, z, 0.014),
      [(0.787, -1.11), (0.802, -0.916), (0.739, -0.89), (0.484, -0.892), (0.547, -0.946), (0.687, -1.022)],
      m['gasket'],
    )
    stitch('Badge' + k, panel, p, m, h, [(0.759, -1.097), (0.773, -0.908)], 0.012, 'rim', 0.026)
    rail(
      'Bonnet' + k,
      [deck(h, 0.495 + 0.205 * t, -2.155 + 1.186 * t, 0.003) for t in steps(42)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'Boot' + k,
      [deck(h, 0.704 - 0.183 * t, 1.544 + 0.603 * t, 0.003) for t in steps(34)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'PocketEdge' + k, [f(1, h * 0.446, y, 0.004) for y in steps(18, 0.573, 1.028)], 0.003, m['seal'], p
    )
    for j, x in enumerate([0.535, 0.642]):
      barrel('Mouth' + k + str(j), p, m, h * x, 0.213, 2.19, 0.043)
    lens('Reflect' + k, p, rear, 1, h * 0.68, 0.372, 0.097, 0.014, m['lacquer'])
    lens(
      'BackCase' + k,
      p,
      f,
      1,
      0.643 * h,
      0.839,
      0.201,
      0.112,
      m['lacquer'],
      skew=0.012 * h,
      exp=0.424,
      rim=(0.006, m['gasket']),
    )
    turnback(p, m, h, k, f, panel, 0.731, 1.826, 1.994, 0.748, 0.956, False)
    if rise:
      rail(
        'StopArc' + k,
        [
          f(1, h * x, y, 0.043)
          for x, y in [
            (0.49, 0.904),
            (0.562, 0.922),
            (0.746, 0.924),
            (0.786, 0.902),
            (0.779, 0.787),
            (0.746, 0.769),
            (0.509, 0.775),
          ]
        ],
        0.016,
        m['stop'],
        p,
      )
    lens(
      'Brake_' + k,
      p,
      f,
      1,
      0.689 * h,
      0.852,
      0.079 if rise else 0.127,
      0.054 if rise else 0.081,
      m['stop'],
      lift=0.029,
      exp=0.63,
    )
    lens('Signal_R' + k, p, f, 1, 0.65 * h, 0.835, 0.083, 0.022, m['signal'], lift=0.053)
    lens('White' + k, p, f, 1, 0.511 * h, 0.833, 0.055, 0.026, m['reverse'], lift=0.031)
  block('ThirdStop', (0, 1.108, 1.503), (0.321, 0.02, 0.041), m['stop'], p, 0.007)
  group = cabin(
    spec,
    body,
    m,
    lambda *a: cockpit(*a, rise),
    'reach',
    (-0.626, pi + 0.626, 1.5 * pi) if rise else (-0.402, pi + 0.402, pi * 1.414, pi * 1.586),
    Surround(1.04, 'fabric'),
  )
  column(group, 0.427, 0.343)
  bench(spec, body, m, variant == 'net')
  if variant == 'cross':
    cushion = next(q for q in body.children if q.name == 'Bench')
    # Blender maps body space (+Y up, +Z aft) to (+Z up, -Y aft).
    cushion.location.y += 0.186
    cushion.location.z -= 0.048
