"""Five waisted spokes under a broad, nearly flush centre disc."""

from math import cos, pi, sin, tau

from kit import block, lathe, mesh, mount, rail
from profiles import closed, oval, samples, stations


def radial(a, r, x, w=0):
  return (x, r * cos(a) - w * sin(a), r * sin(a) + w * cos(a))


def tyre(spin, key, s, m):
  shoulder = [
    (0.101, 0.217),
    (0.1045, 0.235),
    (0.105, 0.249),
    (0.104, 0.268),
    (0.102, 0.293),
    (0.099, 0.312),
    (0.095, 0.324),
    (0.089, 0.332),
    (0.079, 0.338),
    (0.073, 0.3392),
  ]
  ring = [(-x, r) for x, r in shoulder]
  for x in (-0.06, -0.019, 0.019, 0.06):
    ring.extend(
      [
        (x - 0.0062, 0.34),
        (x - 0.0046, 0.3394),
        (x - 0.003, 0.3333),
        (x + 0.003, 0.3333),
        (x + 0.0046, 0.3394),
        (x + 0.0062, 0.34),
      ]
    )
  lathe('Tyre_' + key, ring + shoulder[::-1], m['tread'], spin, steps=104)
  for j, (h, r) in enumerate([(0.104, 0.238), (0.105, 0.246), (0.099, 0.3115)]):
    lathe(
      f'ShoulderRing{j}_{key}',
      [
        (s * (h + u), r + dr)
        for u, dr in [(-0.001, -0.0017), (0.0007, -0.0008), (0.001, 0.0004), (-0.0007, 0.0018)]
      ],
      m['rubber'],
      spin,
      steps=100,
    )
  # The lateral cuts die away before reaching the sidewall.
  cuts = []
  faces = []
  for n in (-1, 1):
    for i in range(48):
      base = tau * (i + 0.22 * n) / 48
      u = len(cuts)
      for x, r, da in [
        (0.066, 0.3402, 0),
        (0.076, 0.3391, 0.006),
        (0.082, 0.3369, 0.016),
        (0.089, 0.3322, 0.027),
        (0.094, 0.3254, 0.05),
      ]:
        cuts.extend(radial(base + da + k, r, n * x) for k in (-0.005, 0.005))
      for j in range(u, u + 8, 2):
        indices = (j, j + 1, j + 3, j + 2)
        faces.append(indices if n > 0 else indices[::-1])
  mesh('ShoulderCuts_' + key, cuts, faces, m['rubber'], spin, smooth=True)


def casting(spin, s, m):
  suffix = spin.name[-2:]

  def turn(label, points, key, steps=80):
    lathe(label + suffix, [(s * x, r) for x, r in points], m[key], spin, steps=steps)

  turn(
    'Well',
    [
      (-0.092, 0.221),
      (-0.088, 0.228),
      (-0.082, 0.227),
      (-0.078, 0.219),
      (-0.033, 0.218),
      (-0.027, 0.203),
      (0.026, 0.203),
      (0.031, 0.217),
      (0.088, 0.219),
      (0.088, 0.208),
      (0.039, 0.197),
      (0.028, 0.193),
      (-0.031, 0.193),
      (-0.038, 0.204),
      (-0.091, 0.209),
    ],
    'titanium',
  )
  turn(
    'BeadSeat',
    [
      (0.066, 0.216),
      (0.084, 0.222),
      (0.093, 0.2275),
      (0.099, 0.227),
      (0.102, 0.222),
      (0.098, 0.217),
      (0.094, 0.208),
      (0.086, 0.204),
      (0.057, 0.202),
      (0.058, 0.209),
    ],
    'pearl',
  )
  turn(
    'MachinedLip',
    [(0.1, 0.224), (0.1015, 0.225), (0.1026, 0.224), (0.1028, 0.221), (0.101, 0.2195)],
    'lip',
  )
  turn(
    'DiscMount',
    [
      (0.028, 0.003),
      (0.028, 0.067),
      (0.044, 0.079),
      (0.058, 0.098),
      (0.081, 0.098),
      (0.087, 0.087),
      (0.076, 0.076),
      (0.061, 0.054),
      (0.06, 0.003),
    ],
    'pearl',
  )
  turn('CapSeam', [(0.076, 0.073), (0.086, 0.086), (0.0913, 0.085), (0.092, 0.076)], 'seal')
  turn(
    'HubCover',
    [
      (0.08, 0.001),
      (0.08, 0.081),
      (0.09, 0.082),
      (0.094, 0.079),
      (0.096, 0.061),
      (0.0978, 0.032),
      (0.098, 0.001),
    ],
    'pearl',
  )
  turn(
    'Boss',
    [(0.097, 0.019), (0.0982, 0.02), (0.099, 0.019), (0.099, 0.017), (0.097, 0.017)],
    'titanium',
    32,
  )
  edge = stations(
    [
      (0.086, 0.053, 0.071, 0.016),
      (0.097, 0.044, 0.076, 0.017),
      (0.134, 0.026, 0.074, 0.016),
      (0.159, 0.024, 0.073, 0.016),
      (0.18, 0.031, 0.072, 0.017),
      (0.196, 0.048, 0.071, 0.019),
      (0.208, 0.072, 0.069, 0.018),
    ]
  )
  for j in range(5):
    a = j * tau / 5
    rings = []
    for r in samples(0.086, 0.207, 22):
      w, x, d = edge(r)
      rings.append(
        [radial(a, r, s * (x + u * d - 0.0037 * v * v), w * v) for u, v in oval(28, 0.699)]
      )
    closed(f'Spoke{j}{suffix}', rings, m['pearl'], spin)

  p = radial(0.58, 0.193, s * 0.073)
  rail('PressureStem' + suffix, [radial(0.58, 0.208, s * 0.053), p], 0.0043, m['seal'], spin)
  rail('ValveCap' + suffix, [p, radial(0.58, 0.188, s * 0.081)], 0.0054, m['temper'], spin)
  block(
    'RimWeight' + suffix, (s * 0.048, -0.192, 0.003), (0.018, 0.005, 0.033), m['steel'], spin, 0.001
  )


def brake(pivot, spin, s, front, m):
  # Both factory ends use internal air channels. Keep the fixed
  # caliper on the carrier while the rotor and its vanes rotate.
  suffix = spin.name[-2:]
  r = 0.151 if front else 0.149
  gap = 0.012 if front else 0.008
  for w in (-1, 1):
    f = 0.007 + w * gap / 2
    lathe(
      f'VentedDisc{w}{suffix}',
      [(s * (f + w * z), rr) for z, rr in [(0, 0.069), (0, r), (0.007, r), (0.007, 0.068)]],
      m['disc'],
      spin,
    )
  for j in range(36):
    a = j * tau / 36
    closed(
      f'Vent{j}{suffix}',
      [
        [radial(a + t, rr, s * (0.007 + u * 0.009), 0.0023 * v) for u, v in oval(8, 0.3)]
        for rr, t in [(0.079, 0), (0.114, 0.086), (0.148, 0.129)]
      ],
      m['titanium'],
      spin,
    )
  lathe(
    'Hat' + suffix,
    [
      (s * x, r)
      for x, r in [
        (-0.035, 0.001),
        (-0.035, 0.063),
        (0.004, 0.076),
        (0.029, 0.075),
        (0.04, 0.064),
        (0.04, 0.001),
      ]
    ],
    m['titanium'],
    spin,
  )
  for d in (0.093, 0.132, 0.147):
    lathe(
      f'Score{int(1000 * d)}{suffix}',
      [
        (s * (0.014 + gap / 2 + x), d + w)
        for x, w in [(-0.0007, -0.001), (0.00028, -0.00055), (0.00028, 0.00055), (-0.0007, 0.001)]
      ],
      m['steel'],
      spin,
      steps=64,
    )
  a = pi * 0.47 if front else -pi * 0.54
  k = 0.55 if front else 0.407
  closed(
    'Calliper' + suffix,
    [
      [
        radial(a + t, 0.139 + 0.031 * u * scale, s * (0.001 + 0.041 * v * scale))
        for u, v in oval(20, 0.505)
      ]
      for t, scale in [
        (-k, 0.52),
        (-k * 0.85, 0.84),
        (-k * 0.42, 1),
        (k * 0.42, 1),
        (k * 0.85, 0.84),
        (k, 0.52),
      ]
    ],
    m['titanium'],
    pivot,
  )
  rail(
    'SpringClip' + suffix,
    [radial(a + t, 0.151, s * 0.0427) for t in samples(-0.22, 0.22, 9)],
    0.002,
    m['lip'],
    pivot,
  )


def build(spec, root, m):
  for part in spec['wheels']:
    key = part['label']
    s = 1 if key.endswith('R') else -1
    hub = mount('Steer_' + key, part['center'], root)
    spin = mount('Spin_' + key, parent=hub)
    tyre(spin, key, s, m)
    casting(spin, s, m)
    brake(hub, spin, s, key.startswith('F'), m)
