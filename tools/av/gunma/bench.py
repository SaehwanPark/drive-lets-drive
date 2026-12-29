"""Rear floor, 60/40 seam, black centre pull-down and two red outboard belts."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, stations

from .chairs import joint, rest


def bench(trim, m):
  p = mount('BackRow', parent=trim)
  shelf = mount('Shelf', parent=trim)
  closed(
    'RearParcel',
    [
      [(w * u, y + 0.019 * v, z) for u, v in oval(20, 0.344)]
      for w, y, z in [
        (0.714, 1.014, 1.267),
        (0.703, 1.019, 1.526),
        (0.565, 1.013, 1.621),
        (0.35, 1.011, 1.684),
      ]
    ],
    m['trim'],
    shelf,
  )
  block(
    'TrunkWall', (0, 0.727, 1.329), (1.308, 0.558, 0.104), m['liner'], shelf, 0.038, (0.042, 0, 0)
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    lathe(
      'RearSpeaker' + key,
      [(1.035, 0.001), (1.035, 0.079), (1.044, 0.073), (1.046, 0.001)],
      m['rubber'],
      shelf,
      1,
      (s * 0.487, 0, 1.449),
      steps=32,
    )
    for i, z in enumerate(samples(1.396, 1.499, 9)):
      block(
        'GrateRear' + key + str(i),
        (s * 0.488, 1.046, z),
        (0.094, 0.003, 0.007),
        m['gasket'],
        shelf,
        0.001,
      )
    rest(p, m, 'Rear' + key, s * 0.407, 1.15, 1.197, 0.127, 0.093, 0.072)
  rest(p, m, 'Middle', 0, 1.077, 1.172, 0.113, 0.051, 0.071)
  closed(
    'Bench',
    [
      [(w * u, y + h * v, z) for u, v in oval(30, 0.353)]
      for z, w, y, h in [
        (0.637, 0.614, 0.434, 0.034),
        (0.661, 0.665, 0.422, 0.071),
        (0.726, 0.693, 0.409, 0.092),
        (0.864, 0.694, 0.398, 0.073),
        (1.047, 0.672, 0.365, 0.077),
        (1.128, 0.632, 0.388, 0.073),
      ]
    ],
    m['grain'],
    p,
  )
  for i, (x, w) in enumerate([(-0.273, 0.419), (0.419, 0.269)]):
    closed(
      'BackHalf' + str(i),
      [
        [(x + w * u, y, z + d * v) for u, v in oval(26, 0.366)]
        for y, z, d in [
          (0.411, 1.059, 0.055),
          (0.494, 1.065, 0.076),
          (0.611, 1.08, 0.067),
          (0.949, 1.166, 0.058),
          (1.049, 1.197, 0.056),
          (1.068, 1.2, 0.031),
        ]
      ],
      m['grain'],
      p,
    )
  block('Fold', (0, 0.77, 1.049), (0.229, 0.47, 0.114), m['grain'], p, 0.038, (0.242, 0, 0))
  shoulder = stations(
    [
      (0.736, 1.071, 0.209, 0.071, 0.084),
      (0.912, 1.114, 0.211, 0.068, 0.065),
      (1.028, 1.154, 0.214, 0.064, 0.054),
      (1.062, 1.172, 0.21, 0.051, 0.041),
    ]
  )
  seat = stations([(0.637, 0.468), (0.661, 0.493), (0.726, 0.501), (0.864, 0.471), (1.047, 0.442)])
  for s, key in [(-1, 'L'), (1, 'R')]:

    def pad(t, v, s=s):
      return (
        s * (0.386 + t * 0.176),
        seat(0.649 + 0.347 * v)[0] + 0.0085 - 0.004 * (t**3),
        0.649 + 0.347 * v,
      )

    def insert(t, v, s=s):
      return s * (0.392 + t * 0.169), 0.478 + 0.575 * v, 0.952 + 0.176 * v - 0.016 * t * t

    for name, f in [('Cloth', pad), ('RearPad', insert)]:
      sheet(
        name + key,
        [[f(t, v) for t in samples(-1, 1, 18)] for v in samples(0, 1, 19)],
        m['inlay'],
        p,
        flip=s > 0,
      )
      for j in range(5):
        rail(
          'Pleat' + name + key + str(j),
          [f(t, 0.307 + 0.05 * j) for t in samples(-1, 1, 16)],
          0.0011,
          m['fabric'],
          p,
          steps=6,
        )
    for n in [-1, 1]:

      def patch(u, v, n=n, s=s):
        y = mix(0.854 + 0.083 * u, 1.044, v)
        z, o, w, d = shoulder(y)
        return (
          s * (0.391 + n * (o + w * u)),
          y,
          z - d * (1 - abs(u) ** (2 / 0.61)) ** (0.61 / 2) - 0.006,
        )

      tag = key + str(n)
      closed(
        'RearSide' + tag,
        [
          [(s * (0.391 + n * (offset + w * u)), y, z + d * v) for u, v in oval(20, 0.61)]
          for y, z, offset, w, d in [
            (0.43, 0.996, 0.207, 0.06, 0.05),
            (0.579, 1.035, 0.202, 0.066, 0.078),
            (0.736, 1.071, 0.209, 0.071, 0.084),
            (0.912, 1.114, 0.211, 0.068, 0.065),
            (1.028, 1.154, 0.214, 0.064, 0.054),
            (1.062, 1.172, 0.21, 0.051, 0.041),
          ]
        ],
        m['grain'],
        p,
      )
      sheet(
        'ShoulderRear' + tag,
        [[patch(u, v) for u in samples(-0.92, 0.87, 12)] for v in samples(0, 1, 14)],
        m['race'],
        p,
        flip=s == n,
      )
    joint(p, m, 'Rear' + key, -s, (s * 0.167, 0.495, 0.948))
    webbing = [
      (0.68, 1.035, 1.262),
      (0.676, 1.034, 1.094),
      (0.643, 0.846, 0.983),
      (0.604, 0.687, 0.926),
      (0.61, 0.531, 0.913),
      (0.659, 0.485, 0.951),
    ]
    sheet(
      'RearBelt' + key,
      [[(s * (x + 0.022 * v), y, z - 0.006 * v) for v in (-1, 0, 1)] for x, y, z in webbing],
      m['belt'],
      p,
      flip=s < 0,
    )
    block('RearAnchor' + key, (s * 0.62, 0.525, 0.913), (0.04, 0.038, 0.017), m['rim'], p, 0.006)
  sheet(
    'CentreStrap',
    [
      [(x + 0.021 * u, y, z) for u in (-1, 0, 1)]
      for x, y, z in [
        (0.126, 1.058, 1.152),
        (0.118, 1.018, 1.079),
        (0.114, 0.806, 0.956),
        (0.088, 0.564, 0.914),
      ]
    ],
    m['seal'],
    p,
  )
