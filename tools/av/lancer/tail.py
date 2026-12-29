"""Rear bumper stations, exhaust relief and the quarter panel under the lights."""

from math import sqrt

from kit import mount, rail, sheet

from .rear_lamps import corner
from .section import SIDES, at, mix, smooth, steps

REAR = [
  (0, 0, 2.175, 0, 1),
  (0.38, 0.38, 2.172, 0.035, 1),
  (0.671, 0.671, 2.143, 0.197, 0.979),
  (0.767, 0.767, 2.106, 0.467, 0.867),
  (0.844, 0.842, 2.027, 0.916, 0.38),
  (0.9, 0.856, 1.962, 0.996, 0.124),
  (1.057, 0.867, 1.804, 1, 0.028),
  (1.176, 0.871, 1.67, 1, 0),
]


def rear(s, k, y, d):
  x, z, nx, nz = at(k, REAR)
  d *= 1 - 0.56 * smooth((k - 0.614) / 0.353)
  y += 0.032 * smooth((k - 0.64) / 0.5) * (1 - smooth((y - 0.316) / 0.203))
  return (s * (x - d * nx), y, z - d * nz)


def cap(s, k):
  t = smooth((k - 0.488) / 0.231)
  shape = [
    (0.322, 0.103),
    (0.32, 0.042),
    (0.325, 0.027),
    (0.342, 0.017),
    (0.411, 0.003),
    (0.47, 0),
    (0.551, 0.002),
    (0.595, 0.006),
    (0.62, 0.013),
    (0.636, 0.025),
    (0.642, 0.048),
    (0.645, 0.096),
    (0.648, 0.142),
  ]
  return [rear(s, k, y + t * 0.016 * smooth((y - 0.543) / 0.1), d) for y, d in shape]


def apron(s, k):
  # A real scallop around the tailpipe. Keep the pipe and the lining
  # clear of one another even through the curved corner of the apron.
  q = abs(k - 0.508)
  scallop = 0.11 * sqrt(max(0, 1 - (q / 0.080) ** 2)) if s < 0 else 0
  fade = smooth((k - 0.63) / 0.374)
  bottom = 0.205 + 0.022 * fade + scallop
  return [
    rear(s, k, mix(bottom, 0.326, t), d)
    for t, d in [
      (0, 0.107),
      (0.014, 0.044),
      (0.068, 0.026),
      (0.139, 0.02),
      (0.31, 0.022),
      (0.53, 0.032),
      (0.699, 0.049),
      (0.83, 0.064),
      (0.952, 0.065),
      (1, 0.064),
    ]
  ]


def build(waist, m):
  root = mount('Tail', parent=waist)
  for name, s in SIDES:
    ts = steps(0, 1.176, 80)
    narrow = sorted(set(ts + steps(0.428, 0.588, 38)))
    sheet('Wrap' + name, [cap(s, k) for k in ts], m['coat'], root, flip=s > 0)
    sheet('Valance' + name, [apron(s, k) for k in narrow], m['coat'], root, flip=s > 0)
    # The slot sits between the return on the bumper and the lower tray.
    sheet(
      'Slot' + name,
      [
        [
          rear(s, k, y, d)
          for y, d in [(0.278, 0.071), (0.292, 0.053), (0.323, 0.042), (0.338, 0.053)]
        ]
        for k in steps(0, 0.462, 26)
      ],
      m['liner'],
      root,
      flip=s > 0,
    )
    sheet(
      'JoinApron' + name,
      [
        [
          rear(s, k, y, d)
          for y, d in [(0.295, 0.056), (0.302, 0.043), (0.322, 0.036), (0.328, 0.035)]
        ]
        for k in steps(0.461, 1.176, 34)
      ],
      m['coat'],
      root,
      flip=s > 0,
    )
    rail(
      'CutBumper' + name,
      [rear(s, k, 0.644 + 0.016 * smooth((k - 0.49) / 0.23), 0.047) for k in steps(0, 0.862, 41)],
      0.0025,
      m['gasket'],
      root,
    )
    # Panel between the outboard upper corner of the boot and bumper.
    rows = []
    for u in steps(0, 1, 36):
      x, top, z = corner(s, u, 0.709)
      rows.append(
        [
          (x - s * (1 - t) * 0.014, mix(0.636 + 0.007 * u, top, t), z - 0.01 * (1 - t))
          for t in [0, 0.35, 0.79, 1]
        ]
      )
    sheet('LowerQuarter' + name, rows, m['coat'], root, flip=s > 0)
    shell = []
    for v in steps(0.709, 1.013, 31):
      x, y, z = corner(s, 1, v)
      shell.append([(x, y, z), (x - s * 0.027, y, z - 0.002), (x - s * 0.071, y, z - 0.029)])
    sheet('OuterRebate' + name, shell, m['liner'], root, flip=s > 0)
