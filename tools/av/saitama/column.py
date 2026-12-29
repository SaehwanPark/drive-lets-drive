"""Raked column, lever ends, recessed audio switches and four-spoke wheel."""

from math import cos, sin, tau

from kit import block, lathe, material, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink

REACH = 0.516
PITCH = -0.159
RADIUS = 0.169
SIDES = (('L', -1), ('R', 1))


def build(cabin, spec, m):
  column = mount('Column', (0, -spec['drop'], -REACH), cabin)
  column.rotation_euler.x = PITCH
  hide = material('Nappa', 0x17171C, 0.39)
  mould = material('Pebble', 0x242327, 0.538)
  legend = material('Etch', 0xB4B9BB, 0.643)
  closed(
    'ColumnHousing',
    [
      [(u * w, y + v * h, z) for u, v in oval(32, 0.65)]
      for z, y, w, h in [
        (-0.219, -0.082, 0.09, 0.052),
        (-0.156, -0.055, 0.082, 0.043),
        (-0.09, -0.034, 0.074, 0.048),
        (-0.074, -0.029, 0.062, 0.048),
        (-0.068, -0.023, 0.049, 0.045),
      ]
    ],
    m['grain'],
    column,
  )
  lathe(
    'Barrel',
    [
      (-0.083, 0.022),
      (-0.065, 0.026),
      (-0.064, 0.024),
      (-0.06, 0.024),
      (-0.054, 0.029),
      (-0.029, 0.031),
      (-0.022, 0.004),
      (-0.086, 0.004),
    ],
    hide,
    column,
    axis=2,
  )
  wheel = mount('Handwheel', parent=column)
  for idx, s in SIDES:
    stalk = mount('Stalk' + idx, (s * 0.068, -0.011, -0.107), column)
    stalk.rotation_euler.y = -s * 0.286
    lathe(
      'Switch' + idx,
      [
        (s * x, r)
        for x, r in [
          (-0.024, 0.0003),
          (-0.024, 0.009),
          (0.027, 0.009),
          (0.034, 0.0125),
          (0.063, 0.0125),
          (0.064, 0.011),
          (0.066, 0.011),
          (0.067, 0.0133),
          (0.086, 0.0133),
          (0.089, 0.009),
          (0.089, 0.0003),
        ]
      ],
      m['black'],
      stalk,
      steps=32,
    )
    ink = Ink(0.0128)
    ink.text('OFF' if s < 0 else 'INT', s * 0.049, 0, 0.0059)
    ink.apply('Detent' + idx, legend, stalk)

  # The upper rim flattens beyond the two thumb rests.
  def hoop(a, c=0, d=0):
    x, y = cos(a), sin(a)
    swell = max(0, 1 - abs(y - 0.31) * 4)
    r = RADIUS + 0.01695 * c - 0.004 * (1 - c) * swell
    return (r * x, r * y, 0.018 * d + 0.0021 * swell)

  stripe = oval(20, 0.885)[::-1]
  ring = [[hoop(a, c, d) for c, d in stripe] for a in samples(0, tau, 128)]
  sheet('FineHide', ring, hide, wheel, wrap=True)
  for k, a in enumerate((0.84, 2.301, 3.93, 5.495)):
    rail(
      'Wrap' + str(k),
      [hoop(a, c, d) for c, d in oval(20, 0.885) + [(1, 0)]],
      0.00106,
      m['gasket'],
      wheel,
      steps=6,
    )
  for s in (-1, 1):
    rail(
      'InnerStitch' + str(s),
      [hoop(a, -0.966, s * 0.317) for a in samples(0, tau, 128)],
      0.00073,
      m['trim'],
      wheel,
      steps=6,
    )
  for idx, s in SIDES:
    closed(
      'Spoke' + idx,
      [
        [(s * x, y + u * h, z + v * r) for u, v in oval(28, 0.678)]
        for x, y, z, h, r in [
          (0.059, 0.005, -0.014, 0.049, 0.024),
          (0.102, 0.012, -0.014, 0.039, 0.022),
          (0.132, 0.006, -0.014, 0.031, 0.018),
          (0.155, 0.005, -0.008, 0.033, 0.017),
          (0.17, 0.005, -0.003, 0.037, 0.016),
        ]
      ],
      hide,
      wheel,
    )
    closed(
      'LowerYoke' + idx,
      [
        [(s * x + u * w, y, z + v * r) for u, v in oval(24, 0.76)]
        for x, y, z, w, r in [
          (0.039, -0.07, -0.024, 0.031, 0.016),
          (0.059, -0.091, -0.02, 0.023, 0.014),
          (0.075, -0.129, -0.012, 0.019, 0.015),
          (0.082, -0.147, -0.004, 0.026, 0.015),
        ]
      ],
      hide,
      wheel,
    )
    bank = mount('Remote' + idx, (s * 0.109, 0.006, 0.0056), wheel)
    bank.rotation_euler.y = -s * 0.315
    block('Frame' + idx, (0, 0, 0), (0.041, 0.065, 0.01), m['gasket'], bank, 0.0046)
    key = Ink(0.00868)
    for i, labels in enumerate(
      (('+', '-'), ('FM', 'CD')) if s < 0 else (('ON', 'OFF'), ('+', '-'))
    ):
      for j, label in enumerate(labels):
        x = s * (i - 0.5) * 0.0188
        y = (0.5 - j) * 0.029
        block(
          'Rocker' + idx + str(i * 2 + j),
          (x, y, 0.004),
          (0.0178, 0.028, 0.0089),
          m['trim'],
          bank,
          0.003,
        )
        key.text(label, x, y, 0.006 if len(label) == 1 else 0.0039)
    key.apply('ControlText' + idx, legend, bank)
  closed(
    'Boss',
    [
      [(u * w * (1 + 0.204 * v), y + v * h, z + 0.002 * (1 - abs(u))) for u, v in oval(56, 0.534)]
      for z, y, w, h in [
        (-0.057, -0.031, 0.062, 0.059),
        (-0.031, -0.03, 0.086, 0.072),
        (-0.009, -0.027, 0.089, 0.076),
        (0.002, -0.027, 0.084, 0.073),
        (0.008, -0.023, 0.077, 0.067),
        (0.012, -0.018, 0.059, 0.059),
        (0.013, -0.017, 0.03, 0.049),
      ]
    ],
    mould,
    wheel,
  )
  block('EmblemWell', (0, 0.006, 0.0149), (0.058, 0.045, 0.0068), m['gloss'], wheel, 0.0033)
  rail(
    'EmblemRim',
    [(u * 0.029, 0.006 + v * 0.022, 0.0175) for u, v in oval(36, 0.486) + [(1, 0)]],
    0.0017,
    m['lip'],
    wheel,
  )
  emblem = Ink(0.0186)
  emblem.text('C', 0, 0.006, 0.029, aspect=1.058, weight=0.155, slope=0.123)
  emblem.apply('Crossbar', m['lip'], wheel)
  stamp = Ink(0.0155)
  stamp.text('SRS', 0, -0.039, 0.006)
  stamp.text('AIRBAG', 0, -0.049, 0.004)
  stamp.apply('Pad', m['black'], wheel)
  return column, wheel
