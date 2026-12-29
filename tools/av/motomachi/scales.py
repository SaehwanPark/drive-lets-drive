"""Three staggered bowls and separate inset readouts at the driver's eye."""

from math import cos, radians, sin

from kit import block, lathe, mount, sheet
from profiles import closed, oval
from stencil import Ink

Y = 0.801
Z = -0.455


def cup(name, card, m, r):
  lathe(
    name + 'Return',
    [
      (-0.034, r + 0.002),
      (-0.016, r + 0.003),
      (-0.005, r + 0.002),
      (-0.003, r + 0.0001),
      (-0.004, r - 0.0012),
      (-0.019, r - 0.0014),
      (-0.032, r - 0.002),
    ],
    m['satin'],
    card,
    axis=2,
    steps=88,
  )
  lathe(
    name + 'Ring',
    [(-0.013, r - 0.0015), (-0.009, r - 0.0014), (-0.0085, r - 0.0021), (-0.012, r - 0.0022)],
    m['dark'],
    card,
    axis=2,
    steps=82,
  )
  closed(
    name + 'Paper',
    [[(u * r, v * r, z) for u, v in oval(76)] for z in [-0.025, -0.021]],
    m['ash'],
    card,
  )
  sheet(
    name + 'Lens',
    [
      [(u * r * q, v * r * q, -0.006 - 0.002 * q * q) for u, v in oval(72)]
      for q in [0.991, 0.86, 0.651, 0.268, 0.007]
    ],
    m['watch'],
    card,
    wrap=True,
  )


def point(hand, r, m):
  closed(
    hand.name + 'Tip',
    [
      [(x, w * u, -0.014 + 0.0013 * v) for u, v in oval(10, 0.52)]
      for x, w in [(-0.011, 0.00163), (0.005, 0.00178), (r * 0.831, 0.0012), (r, 0.00029)]
    ],
    m['sweep'],
    hand,
  )
  lathe(
    hand.name + 'Pin',
    [(-0.019, 0.00028), (-0.019, 0.0053), (-0.01, 0.0051), (-0.009, 0.0033), (-0.009, 0.00031)],
    m['temper'],
    hand,
    axis=2,
    steps=24,
  )


def sweep(panel, m, name, x, y, r, rpm):
  card = mount(name + 'Well', (x, y, 0), panel)
  cup(name, card, m, r)
  begin = radians(202 if rpm else 198)
  arc = radians(235 if rpm else 224)
  count = 40 if rpm else 45
  ink = Ink(-0.0201)
  hot = Ink(-0.02006)
  for k in range(count + 1):
    a = begin - arc * k / count
    major = k % 5 == 0
    tint = hot if rpm and k >= 36 else ink

    def at(l, angle=a):
      return l * cos(angle), l * sin(angle)

    tint.line(at(r - (0.011 if major else 0.0075)), at(r - 0.005), 0.00157 if major else 0.00082)
    if major:
      tint.text(
        str(k // 5 if rpm else 4 * k),
        *at(r - (0.0184 if rpm else 0.0176)),
        0.0091 if rpm else 0.0061,
        aspect=0.559,
        weight=0.132,
        tracking=0.306,
      )
  ink.text('X1000' if rpm else 'KM/H', 0, -0.012, 0.0042, weight=0.122)
  ink.apply(name + 'Scale', m['legend'], card)
  if rpm:
    for k in range(36):
      a = begin - arc * (0.8875 + 0.1125 * k / 36)
      b = begin - arc * (0.8875 + 0.1125 * (k + 1) / 36)
      hot.line(
        ((r - 0.004) * cos(a), (r - 0.004) * sin(a)),
        ((r - 0.004) * cos(b), (r - 0.004) * sin(b)),
        0.0025,
      )
    hot.apply('RedSector', m['run'], card)
  pin = mount(name, parent=card)
  pin['start'] = begin
  pin['sweep'] = arc if rpm else arc * 320 / 180
  pin['limitFraction'] = 1.0 if rpm else 180 / 320
  pin['windowX'] = 79 if rpm else -79
  pin['windowY'] = -23
  pin.rotation_euler.y = -(begin - arc * (0.1025 if rpm else 0))
  point(pin, r - 0.006, m)


def pair(panel, m):
  card = mount('TemperatureFuel', (0.108, 0.006, 0), panel)
  cup('Auxiliary', card, m, 0.049)
  # Indications are illustrative. No fictional coolant or consumption
  # simulation is attached to the two secondary pointers.
  ink = Ink(-0.0199)
  for k, (name, x, y, a, b, first, last, target) in enumerate(
    [
      ('Tank', -0.005, 0.006, 173, 97, 'E', 'F', 0.61),
      ('Water', 0.026, -0.014, 77, 177, 'H', 'C', 0.52),
    ]
  ):
    for i in range(17):
      f = radians(a + (b - a) * i / 16)
      d = 0.023 if k else 0.036
      u, v = cos(f), sin(f)
      n = d - (0.004 if i % 4 == 0 else 0.0026)
      ink.line((x + d * u, y + d * v), (x + n * u, y + n * v), 0.00114)
      if i == 0 or i == 16:
        ink.text(last if i else first, x + (d - 0.009) * u, y + (d - 0.009) * v, 0.0058)
    pin = mount(name + 'Gauge', (x, y, 0), card)
    pin.rotation_euler.y = -radians(a + (b - a) * target)
    point(pin, 0.02 if k else 0.032, m)
  ink.apply('ReservoirMarks', m['legend'], card)


def build(cabin, eye, m):
  # The live 3+1+5 digit planes inherit the authored eye position and
  # use the cockpit's fixed inward 0.19 radian instrument inclination.
  panel = mount('DialMount', (0, Y - eye[1], Z - eye[2]), cabin)
  panel.rotation_euler.x = -0.19
  block('BinnacleBack', (0, 0.014, -0.048), (0.394, 0.179, 0.037), m['dash'], panel, 0.016)
  for i, (x, y, w, h) in enumerate(
    [(-0.079, -0.023, 0.043, 0.019), (0, -0.001, 0.017, 0.027), (0.079, -0.023, 0.046, 0.019)]
  ):
    block(
      'NumberBezel' + str(i),
      (x, y, -0.0047),
      (w + 0.005, h + 0.004, 0.007),
      m['temper'],
      panel,
      0.0023,
    )
    block('NumberSlot' + str(i), (x, y, -0.0021), (w, h, 0.0035), m['gasket'], panel, 0.0015)
  sweep(panel, m, 'RoadSpeed', -0.108, 0.006, 0.05, False)
  sweep(panel, m, 'EngineSpeed', 0, 0.031, 0.056, True)
  pair(panel, m)
