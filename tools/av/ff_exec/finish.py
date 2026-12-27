from math import pi
from kit import block, rail
from arches import HANDS
from interior import cabin, vent
from street import Surround, column, mirrors, stitch, registration
from fourdoor import beams, doors, bench, console, dial
from surface import steps
from .salon import shape


def cockpit(spec, p, m, c, w, arch):
  console(p, m, c, w, arch, m['foil'] if arch else m['trim'])
  # V-shaped aluminium radio stack with the vents and hazard switch on top.
  block(
    'Console',
    (c, -0.486, -0.661),
    (0.282 if arch else 0.243, 0.361, 0.154),
    m['rim' if arch else 'seat'],
    p,
    0.045,
  )
  for i, h in enumerate([-1, 1]):
    vent('Centre' + str(i), p, m, c + 0.073 * h, -0.336, -0.592, 0.098, 0.065)
  block('Hazard', (c, -0.337, -0.566), (0.034, 0.066, 0.037), m['lacquer'], p, 0.007)
  block('Climate', (c, -0.406, -0.581), (0.174, 0.039, 0.014), m['seal'], p, 0.006)
  for i in range(6):
    block(
      'Preset' + str(i), (c + (i - 2.5) * 0.03, -0.456, -0.574), (0.026, 0.013, 0.013), m['dark'], p, 0.003
    )
  block('DiscSlot', (c, -0.478, -0.579), (0.145, 0.008, 0.009), m['gasket'], p, 0.002)
  for i in [-1, 0, 1]:
    dial(p, m, c + 0.079 * i, -0.533, -0.565, 0.024 if i else 0.031, i)
  if arch:
    for h in [-1, 1]:
      rail(
        'ConsoleEdge' + str(h),
        [
          (c + 0.137 * h, -0.346, -0.612),
          (c + 0.129 * h, -0.407, -0.591),
          (c + 0.114 * h, -0.571, -0.548),
          (c + 0.096 * h, -0.676, -0.384),
        ],
        0.008,
        m['disc'],
        p,
      )


def complete(spec, body, p, m, variant):
  cut = variant in ('sweep', 'cells')
  arc = variant != 'facet'
  panel, deck, face = shape(spec, p, m)
  doors(p, m, panel, 0.334, 1.38, -0.894, 0.896, belt_end=0.924, finish=True, trim='foil')
  for h, k in HANDS:
    mirrors(p, m, h, k, 0.952, 0.962, -0.598, 0.994)
    stitch('Threshold' + k, panel, p, m, h, [(0.164, -0.971), (0.166, 0.936)], 0.023, 'coat', 0.008)
    stitch(
      'Chrome' + k,
      panel,
      p,
      m,
      h,
      [(0.831, -0.928), (0.883, -0.218), (0.923, 0.623), (0.971, 1.401)],
      0.0058,
      'foil',
    )
    rail(
      'WingSeam' + k,
      [deck(h, 0.505 + 0.204 * t, -2.314 + 1.281 * t, 0.0015) for t in steps(48)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'TrunkSeam' + k,
      [deck(h, 0.799 - 0.18 * t, 1.667 + 0.645 * t, 0.0015) for t in steps(40)],
      0.0038,
      m['seal'],
      p,
    )
    rail(
      'TrunkCut' + k, [face(1, 0.529 * h, y, 0.004) for y in steps(14, 0.639, 0.995)], 0.003, m['seal'], p
    )
  registration(p, m, 2.337, 0.753)
  front, rear = beams(p, m, False)
  from .insignia import bright
  from .facet import smoke

  (bright if arc else smoke)(p, m, face, panel, front, rear)
  spokes = (-0.49, pi + 0.49, 1.5 * pi) if arc else (-0.32, pi + 0.32, 1.393 * pi, 1.607 * pi)
  if cut:
    from .last import roll

    roll(p, m, face, panel, deck, variant == 'sweep')
    spokes = (
      (-0.68, pi + 0.68, 1.5 * pi) if variant == 'sweep' else (-0.635, pi + 0.635, 1.408 * pi, 1.592 * pi)
    )
  group = cabin(spec, body, m, lambda *a: cockpit(*a, arc), 'reach', spokes, Surround(1.075, 'fabric'))
  column(group, 0.427 if cut else 0.435, 0.343 if cut else 0.336)
  bench(spec, body, m, False)
