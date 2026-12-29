"""Rear lower moulding, four short fences and twin rolled tips on each can."""

from kit import block, lathe, rail, sheet
from profiles import closed, mix, oval, samples, stations

from .notch import tail

edge = stations(
  [
    (0, 0.142),
    (0.072, 0.142),
    (0.117, 0.153),
    (0.226, 0.152),
    (0.415, 0.157),
    (0.461, 0.168),
    (0.491, 0.215),
    (0.52, 0.248),
    (0.572, 0.254),
    (0.655, 0.251),
    (0.696, 0.244),
    (0.718, 0.222),
    (0.746, 0.163),
    (0.774, 0.16),
    (0.809, 0.164),
  ]
)


def skirt(x, v):
  a = abs(x)
  h = mix(edge(a)[0], 0.321 - 0.03 * (a / 0.809) ** 7, v)
  # Roll around the same bumper datum at the sides.
  return x, h, tail(x / 0.851, 0.301)[2] + 0.0091 + 0.022 * (a / 0.809) ** 6 - 0.065 * (1 - v) ** 2


def valance(p, m):
  xs = samples(-0.809, 0.809, 138)
  sheet('LowerTail', [[skirt(x, v) for x in xs] for v in samples(0, 1, 14)], m['rubber'], p)
  rail('LowerRubber', [skirt(x, 0.98) for x in xs], 0.007, m['seal'], p)
  sheet(
    'Closeout',
    [
      [(x, y + 0.002 * d, z - d * 0.294) for x, y, z in [skirt(t, 0) for t in xs]]
      for d in (0, 0.13, 0.48, 1)
    ],
    m['seal'],
    p,
    flip=True,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    rail(
      'ArchTrim' + key,
      [skirt(s * x, 0.015) for x in samples(0.452, 0.765, 46)],
      0.009,
      m['gasket'],
      p,
    )
    for i, a in enumerate((0.205, 0.334)):
      closed(
        'Knife' + key + str(i),
        [
          [(s * (a + half * u), y + h * v, z) for u, v in oval(16, 0.49)]
          for z, y, half, h in [
            (1.799, 0.167, 0.006, 0.014),
            (1.964, 0.155, 0.009, 0.029),
            (2.117, 0.181, 0.012, 0.06),
            (2.148, 0.19, 0.01, 0.058),
            (2.156, 0.221, 0.007, 0.017),
          ]
        ],
        m['rubber'],
        p,
      )
    can(s, key, p, m)
  # US centre insert. Dark with a honeycomb, no extra red fog lamp.
  closed(
    'Blank',
    [
      [(u * a, 0.222 + v * b, z + 0.017 * v) for u, v in oval(20, 0.37)]
      for a, b, z in ((0.107, 0.074, 2.118), (0.094, 0.065, 2.171), (0.078, 0.055, 2.174))
    ],
    m['rubber'],
    p,
  )
  block('RearVent', (0, 0.222, 2.178), (0.128, 0.081, 0.009), m['liner'], p, 0.004, (-0.277, 0, 0))
  for j in range(-1, 2):
    for k in range(-2, 3):
      pts = [
        (
          k * 0.023 + 0.009 * (j % 2) + 0.011 * u,
          0.222 + j * 0.021 + 0.013 * v,
          2.185 + 0.006 * j + 0.004 * v,
        )
        for u, v in oval(6)
      ]
      rail('Honey' + str(j) + '_' + str(k), pts + [pts[0]], 0.0018, m['trim'], p, steps=5)


def can(s, key, p, m):
  x = s * 0.574

  def seam(z, w, h):
    return [(x + u * w, 0.238 + v * h, z) for u, v in oval(28, 0.713)]

  closed(
    'Muffler' + key,
    [
      seam(z, w, h)
      for z, w, h in [
        (1.693, 0.077, 0.044),
        (1.725, 0.13, 0.071),
        (1.759, 0.151, 0.079),
        (1.934, 0.151, 0.079),
        (1.972, 0.143, 0.076),
        (1.979, 0.133, 0.07),
      ]
    ],
    m['iron'],
    p,
  )
  for k, z in enumerate([1.746, 1.959]):
    pts = seam(z, 0.152, 0.079)
    rail('CanCrimp' + key + str(k), pts + [pts[0]], 0.0045, m['oxide'], p)
  for label, xc, z in (('Inner', 0.559, 2.152), ('Outer', 0.659, 2.118)):
    node = key + label
    # Brushed exterior, return into a darker interior with a narrow rolled edge.
    lathe(
      'Tip' + node,
      [
        (1.949, 0.034),
        (1.974, 0.038),
        (2.016, 0.042),
        (z - 0.004, 0.0448),
        (z - 0.002, 0.045),
        (z, 0.0439),
        (z, 0.0423),
        (z - 0.002, 0.041),
        (z - 0.008, 0.0406),
        (1.969, 0.031),
      ],
      m['patina'],
      p,
      axis=2,
      center=(s * xc, 0.182, 0),
      steps=48,
    )
    lathe(
      'DarkPipe' + node,
      [
        (1.961, 0.0004),
        (1.969, 0.029),
        (z - 0.006, 0.0412),
        (z - 0.003, 0.04),
        (z - 0.009, 0.036),
        (z - 0.04, 0.031),
        (1.985, 0.024),
        (1.984, 0.0004),
      ],
      m['liner'],
      p,
      axis=2,
      center=(s * xc, 0.182, 0),
      steps=40,
    )
