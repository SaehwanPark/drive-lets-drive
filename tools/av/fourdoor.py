"""Door pressings follow the quarter panel above each axle, independent of the glass."""

from arches import HANDS
from kit import block, rail, lathe, mount
from street import lens, stitch, bumper, barrel
from surface import steps
from interior import vent


def doors(p, m, panel, split, rear, front, belt, *, belt_end, finish=False, trim='coat'):
  for h, k in HANDS:
    stitch(
      'FrontSeam' + k,
      panel,
      p,
      m,
      h,
      [
        (belt, front + 0.048),
        (belt - 0.174, front),
        (0.242, front + 0.029),
        (0.198, front + 0.081),
        (0.192, split - 0.05),
        (0.216, split - 0.017),
        (0.545, split - 0.012),
        (belt_end, split),
      ],
      0.0035,
    )
    stitch(
      'RearSeam' + k,
      panel,
      p,
      m,
      h,
      [
        (0.192, split - 0.04),
        (0.192, rear - 0.495),
        (0.237, rear - 0.469),
        (0.456, rear - 0.452),
        (0.604, rear - 0.365),
        (0.759, rear - 0.136),
        (belt_end + 0.064, rear - 0.03),
      ],
      0.0036,
    )
    for n, z in enumerate([split - 0.177, rear - 0.26]):
      y = belt - 0.057 + n * 0.049
      if finish:
        block('Cove' + k + str(n), panel(h, y, z, 0.0007), (0.018, 0.054, 0.159), m['dark'], p, 0.008)
      block(
        'Grip' + k + str(n),
        panel(h, y + 0.005, z, 0.016),
        (0.025, 0.024, 0.163),
        m[trim],
        p,
        0.011,
        (0, 0, -0.026 * h),
      )


def preview(p, m, face, w, hatch):
  for h, k in HANDS:
    lens(
      'Head_' + k,
      p,
      face,
      -1,
      h * w * 0.65,
      0.653,
      0.201,
      0.068,
      m['head'],
      skew=h * (0.012 if hatch else 0.047),
      rim=(0.012, m['gloss']),
    )
    lens('Signal_F' + k, p, face, -1, h * w * 0.896, 0.699, 0.028, 0.045, m['signal'])
    lens(
      'Brake_' + k,
      p,
      face,
      1,
      h * w * 0.662,
      0.781 if hatch else 0.842,
      0.212,
      0.089,
      m['stop'],
      skew=h * 0.026,
      rim=(0.01, m['seal']),
    )
    lens(
      'Signal_R' + k,
      p,
      face,
      1,
      h * w * 0.74,
      0.752 if hatch else 0.814,
      0.069,
      0.019,
      m['signal'],
      lift=0.025,
    )
  lens('Channel', p, face, -1, 0, 0.611, 0.355, 0.068 if hatch else 0.119, m['gasket'], slope=0.009)
  lens('Lower', p, face, -1, 0, 0.321, 0.481, 0.097, m['gloss'])


def bench(spec, body, m, fold):
  # Coordinates here are road-relative. Include the outboard bolsters and
  # three distinct headrests in the cabin, leaving room for the rear well.
  frame = mount('Bench', (0, -spec['ride'], 0), body)
  z = 0.907 if fold else 1.028
  high = 0.87 if fold else 0.91
  block('Squab', (0, 0.544, z), (1.385, 0.125, 0.47), m['seat'], frame, 0.051)
  for i, h in enumerate([-1, 0, 1]):
    x = 0.446 * h
    part = str(i)
    block(
      'RestBack' + part,
      (x, high - 0.064, z + 0.24),
      (0.451, 0.603, 0.154),
      m['seat'],
      frame,
      0.059,
      (-0.214, 0, 0),
    )
    block(
      'FaceRear' + part,
      (x, high - 0.096, z + 0.177),
      (0.346, 0.479, 0.083),
      m['fabric'],
      frame,
      0.036,
      (-0.214, 0, 0),
    )
    y = high + 0.286 - (0.062 if not h else 0)
    block(
      'RearHead' + part, (x, y, z + 0.309), (0.225, 0.164, 0.127), m['seat'], frame, 0.038, (-0.12, 0, 0)
    )
  block('ShelfRear', (0, high + 0.038, z + 0.511), (1.338, 0.052, 0.396), m['liner'], frame, 0.022)


def beams(p, m, hatch):
  a, w = (2.18, 0.864) if hatch else (2.38, 0.875)
  bottom = 0.13 if hatch else 0.15
  front = bumper(
    p,
    m,
    -1,
    a,
    w,
    0.185,
    [
      (bottom, 0.032, 'seal'),
      (bottom + 0.025, 0.02, 'coat'),
      (0.216, 0.016, 'coat'),
      (0.288, 0.026, 'coat'),
      (0.393, 0.017, 'coat'),
      (0.462, 0, 'coat'),
      (0.529, 0.022, 'coat'),
      (0.549, 0.055, 'seal'),
      (0.56, 0.08, None),
    ],
  )
  back = bumper(
    p,
    m,
    1,
    a,
    w,
    0.196,
    [
      (0.181, 0.083, 'gasket'),
      (0.225, 0.064, 'trim' if hatch else 'coat'),
      (0.289, 0.025, 'coat'),
      (0.367, 0, 'coat'),
      (0.448, 0.009, 'coat'),
      (0.563, 0.035, 'coat'),
      (0.588, 0.05, 'seal'),
      (0.599, 0.085, None),
    ],
  )
  block('Tray', (0, 0.202, a - 0.301), (1.491, 0.11, 0.445), m['gasket'], p, 0.039)
  for h, k in HANDS:
    block('Muffler' + k, (0.572 * h, 0.212, a - 0.204), (0.237, 0.128, 0.202), m['dark'], p, 0.054)
    for i, x in enumerate([0.543, 0.646] if hatch else [0.613]):
      barrel('Tip' + k + str(i), p, m, h * x, 0.198 if hatch else 0.22, a - 0.04, 0.041 if hatch else 0.049)
  return front, back


def console(p, m, c, w, bright, silver):
  shell = 'dark' if bright else 'seat'
  block('CrashRail', (c, -0.397, -0.826), (2 * w, 0.216, 0.418), m['seat'], p, 0.064)
  block('Locker', (c + 0.413, -0.524, -0.709), (0.519, 0.224, 0.256), m['trim'], p, 0.051)
  block('DoorPull', (c + 0.399, -0.469, -0.578), (0.096, 0.018, 0.014), m['gasket'], p, 0.006)
  rail(
    'Fascia',
    [
      (x, -0.398 - 0.025 * ((x - c) / w) ** 2, -0.598 - 0.058 * ((x - c) / w) ** 2)
      for x in steps(45, c - w, c + w)
    ],
    0.011,
    silver,
    p,
  )
  block('Cover', (0, -0.289, -0.682), (0.406, 0.179, 0.182), m[shell], p, 0.05, (-0.11, 0, 0))
  block('Cluster', (0, -0.287, -0.587), (0.361, 0.153, 0.022), m['gasket'], p, 0.009, (-0.121, 0, 0))
  arc = [
    (x, -0.191 - 0.094 * (x / 0.211) ** 4, -0.57 - 0.052 * (x / 0.211) ** 2)
    for x in steps(36, -0.208, 0.208)
  ]
  rail('Brow', arc, 0.017, m['seat'], p, steps=19)
  rail('Piping', [(x, y - 0.013, z + 0.006) for x, y, z in arc], 0.0027, silver, p)
  for i, s in enumerate([-1, 1]):
    vent('Side' + str(i), p, m, c + s * (w - 0.111), -0.345, -0.622, 0.116, 0.074)


def dial(p, m, x, y, z, r, n):
  lathe(
    'Button' + str(n),
    [(-0.008, 0.001), (-0.007, r), (0.003, r), (0.011, r * 0.83), (0.011, 0.001)],
    m['rim'],
    p,
    axis=2,
    center=(x, y, z),
  )
  lathe(
    'Face' + str(n),
    [(0.012, 0.001), (0.012, r * 0.75), (0.014, r * 0.74), (0.014, 0.001)],
    m['seal'],
    p,
    axis=2,
    center=(x, y, z),
  )
  block('Tick' + str(n), (x, y + r * 0.59, z + 0.015), (0.002, 0.005, 0.003), m['pin'], p, 0.0006)
