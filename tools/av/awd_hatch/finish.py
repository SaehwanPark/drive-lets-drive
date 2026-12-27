from math import pi
from kit import rail, block, material
from interior import cabin, vent
from arches import HANDS
from street import registration, mirrors, stitch, wiper, column, Surround
from fourdoor import doors, beams, console, bench, dial
from surface import steps
from .stump import shape


def dash(spec, p, m, c, w, gloss):
  strip = material('Ice', 0x315789, 0.29, 0.24, 0x072755)
  console(p, m, c, w, False, strip if gloss else m['rim'])
  block('Piano', (c, -0.468, -0.648), (0.301, 0.332, 0.158), m['gloss' if gloss else 'trim'], p, 0.021)
  for n, h in enumerate([-1, 1]):
    vent('VentC' + str(n), p, m, c + 0.076 * h, -0.342, -0.574, 0.114, 0.062)
    for i in range(4):
      block(
        'Key' + str(n) + str(i),
        (c + 0.115 * h, -0.409 - 0.021 * i, -0.56),
        (0.023, 0.014, 0.01),
        m['trim'],
        p,
        0.003,
      )
  block('Hazard', (c, -0.342, -0.556), (0.022, 0.055, 0.027), m['lacquer'], p, 0.007)
  block('Screen', (c, -0.447, -0.563), (0.18, 0.11, 0.018), m['gasket'], p, 0.008)
  for i in range(4):
    block(
      'Level' + str(i),
      (c - 0.073 + 0.014 * i, -0.461, -0.551),
      (0.008, 0.014 + 0.009 * i, 0.003),
      strip,
      p,
      0.001,
    )
  for j in [-1, 0, 1]:
    dial(p, m, c + 0.087 * j, -0.547, -0.541, 0.029, j)
  rail(
    'BlueBand',
    [(x, -0.368, -0.594 - 0.043 * (x - c) ** 2) for x in steps(24, c + 0.167, c + w - 0.194)],
    0.004,
    strip,
    p,
  )


def complete(spec, body, p, m, variant):
  u = variant != 'rail'
  if variant in ('curve', 'prism'):
    m.update(shelf=variant)
  if variant in ('braid', 'rays', 'curve', 'prism'):
    m.update(platePocket=True, pattern=variant)
  panel, deck, face = shape(spec, p, m)
  front, rear = beams(p, m, True)
  doors(p, m, panel, 0.306, 1.28, -0.841, 0.852, belt_end=0.892, finish=True)
  for h, k in HANDS:
    mirrors(p, m, h, k, 0.941, 0.933, -0.591, 0.98, 'foil')
    stitch(
      'Character' + k,
      panel,
      p,
      m,
      h,
      [(0.736, -1.54), (0.742, -1.019), (0.774, -0.483), (0.81, 0.403), (0.855, 1.138), (0.841, 1.783)],
      0.004,
      'dark',
      0.002,
    )
    stitch('Sill' + k, panel, p, m, h, [(0.137, -0.906), (0.137, 0.842)], 0.021, 'seal', 0.019)
    rail(
      'HoodGap' + k,
      [deck(h, 0.501 + 0.211 * t, -2.094 + t * 1.126, 0.003) for t in steps(49)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'Gap' + k,
      [face(1, x * h, 0.582 + 0.026 * (x / 0.591) ** 3, 0.005) for x in steps(27, 0, 0.607)]
      + [face(1, x * h, y, 0.005) for x, y in [(0.657, 0.647), (0.668, 0.77), (0.684, 0.955)]],
      0.004,
      m['seal'],
      p,
    )
  registration(p, m, 2.148 if m.get('platePocket') else 2.156, 0.441)
  block('Lip', (0, 1.427, 1.717), (1.255, 0.045, 0.194), m['coat'], p, 0.021, (-0.062, 0, 0))
  block('UpperBrake', (0, 1.421, 1.809), (0.432, 0.019, 0.027), m['stop'], p, 0.009)
  wiper(p, m, 'Rear', (-0.524, 1.047, 1.955), (-0.284, 1.068, 1.957), (0.018, 1.012, 1.973))
  from .prongs import forks
  from .rail import bars

  (forks if u else bars)(p, m, face, panel, front, rear)
  group = cabin(
    spec,
    body,
    m,
    lambda *a: dash(*a, u),
    'reach',
    (-0.586, pi + 0.586, 1.5 * pi) if u else (-0.446, pi + 0.446, 1.358 * pi, 1.642 * pi),
    Surround(1.04, 'liner'),
  )
  column(group, 0.429, 0.33)
  bench(spec, body, m, True)
