"""Floor pressing, transverse sump, aft split and short rolled tail ends."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples

from .deck import point
from .flanks import BACK, FRONT, guide, mid
from .prow import face


def build(waist, m):
  floor = mount('Platform', parent=waist)
  line = mount('Exhaust', parent=waist)
  block('StiffeningTunnel', (0, 0.222, 0.012), (0.957, 0.104, 3.99), m['well'], floor, 0.037)
  block('Bulkhead', (0, 0.531, -0.959), (1.542, 0.667, 0.118), m['mat'], floor, 0.05)
  block('FrontTray', (0, 0.373, -1.519), (0.877, 0.453, 0.819), m['well'], floor, 0.04)
  block('SpareWell', (0, 0.342, 1.72), (0.874, 0.27, 0.61), m['well'], floor, 0.104)
  block('LoadFloor', (0, 0.513, 1.922), (1.633, 0.464, 0.283), m['liner'], floor, 0.073)
  for idx, s in [('L', -1), ('R', 1)]:
    for i, (lo, hi) in enumerate([(FRONT, -1.835), (-1.045, 0.985), (1.775, BACK)]):
      rows = []
      for z in samples(lo, hi, 31):
        y = guide(z)[3]
        x = mid(z, y)
        rows.append(
          [
            (s * u, h, z)
            for u, h in [
              (x, y),
              (x - 0.024, y - 0.008),
              (0.708, y - (0.018 if z < 1.77 else -0.091)),
              (0.44, 0.196 if z < 1.77 else 0.34),
            ]
          ]
        )
      sheet('ApronPlate' + idx + str(i), rows, m['well'], floor, flip=s > 0)
    block(
      'BoxSill' + idx, (s * 0.809, 0.231, -0.031), (0.115, 0.09, 1.941), m['grain'], floor, 0.025
    )
    block(
      'CabinFloor' + idx, (s * 0.433, 0.238, 0.012), (0.77, 0.079, 1.989), m['mat'], floor, 0.024
    )
    block('Heel' + idx, (s * 0.412, 0.274, 0.543), (0.772, 0.067, 0.728), m['seat'], floor, 0.03)
    rail(
      'Beam' + idx,
      [(s * 0.647, 0.183, z) for z in (-0.94, -0.88, 0.81, 0.939)],
      0.02,
      m['rotor'],
      floor,
      steps=8,
    )
    # Converge against the leading silencers, above the lowest point of the floor.
    rail(
      'Branch' + idx,
      [
        (0, 0.205, 1.037),
        (s * 0.139, 0.248, 1.222),
        (s * 0.305, 0.28, 1.448),
        (s * 0.452, 0.292, 1.644),
        (s * 0.552, 0.31, 1.762),
        (s * 0.58, 0.305, 1.817),
      ],
      0.026,
      m['graphite'],
      line,
      steps=18,
    )
    closed(
      'Box' + idx,
      [
        [(s * 0.58 + 0.173 * r * u, 0.301 + 0.074 * r * v, z) for u, v in oval(36, 0.671)]
        for z, r in [
          (1.804, 0.787),
          (1.821, 0.97),
          (1.842, 1),
          (2.079, 1),
          (2.096, 0.964),
          (2.11, 0.812),
        ]
      ],
      m['rotor'],
      line,
    )
    for j, z in enumerate([1.847, 2.071]):
      rail(
        f'Fold{idx}{j}',
        [(s * 0.58 + 0.1735 * u, 0.301 + 0.074 * v, z) for u, v in oval(36, 0.671) + [(1, 0)]],
        0.003,
        m['graphite'],
        line,
      )

    def tube(name, section, mat, *, idx=idx, s=s):
      lathe(name + idx, section, m[mat], line, axis=2, center=(s * 0.59, 0.224, 0), steps=60)

    tube(
      'Swage',
      [(2.051, 0.014), (2.055, 0.034), (2.148, 0.037), (2.174, 0.04), (2.17, 0.025)],
      'rotor',
    )
    tube(
      'Chimney',
      [
        (2.139, 0.033),
        (2.141, 0.043),
        (2.15, 0.043),
        (2.228, 0.043),
        (2.255, 0.0455),
        (2.259, 0.0454),
        (2.261, 0.044),
        (2.262, 0.042),
        (2.26, 0.04),
        (2.253, 0.039),
        (2.244, 0.039),
        (2.176, 0.035),
      ],
      'graphite',
    )
    tube(
      'TipRoll',
      [
        (2.253, 0.0453),
        (2.254, 0.046),
        (2.26, 0.046),
        (2.263, 0.043),
        (2.262, 0.04),
        (2.259, 0.039),
        (2.257, 0.043),
      ],
      'lip',
    )
    tube(
      'Carbon',
      [
        (2.113, 0.0004),
        (2.118, 0.031),
        (2.248, 0.04),
        (2.25, 0.038),
        (2.155, 0.029),
        (2.146, 0.0004),
      ],
      'soot',
    )
  rail(
    'Downpipe',
    [
      (0.181, 0.547, -1.3),
      (0.121, 0.193, -1.189),
      (0.066, 0.166, -1.005),
      (0.042, 0.164, -0.424),
      (0.018, 0.166, 0.14),
      (0, 0.169, 0.723),
      (0, 0.185, 0.967),
      (0, 0.205, 1.071),
    ],
    0.028,
    m['graphite'],
    line,
  )
  for j, z in enumerate([-0.637, 0.155]):
    lathe(
      'Resonator' + str(j),
      [
        (z + u, r)
        for u, r in [
          (-0.218, 0.026),
          (-0.144, 0.062),
          (-0.108, 0.065),
          (0.111, 0.065),
          (0.144, 0.062),
          (0.22, 0.025),
        ]
      ],
      m['rotor'],
      line,
      axis=2,
      center=(0.048 if j == 0 else 0.016, 0.197, 0),
    )
  for lab, s, fn, y, z in [('Nose', 1, face, 0.219, FRONT), ('Tail', -1, point, 0.288, BACK)]:
    rows = []
    for t in samples(0, 1, 8):
      curve = []
      for u in samples(-1, 1, 88):
        x, h, k = fn(u, y)
        arch = 0.087 * t if s < 0 and 0.387 < abs(x) < 0.783 else -0.021 * t
        curve.append((x, h + arch, k + (z - k + 0.018 * s) * t))
      rows.append(curve)
    sheet(lab + 'Return', rows, m['well'], floor, flip=s < 0)
