"""Visible underside including the prop tunnel, transverse subframes and left silencer."""

from kit import block, lathe, mount, rail

from .section import SIDES, ring, section


def build(waist, m):
  root = mount('Floor', parent=waist)
  for key, s in SIDES:
    section(
      'Toe' + key,
      [
        [
          (s * x, h, z)
          for x, h in [
            (a, 0.238),
            (0.094, 0.215),
            (0.081, 0.193),
            (0.127, 0.178),
            (a - 0.02, 0.182),
          ]
        ]
        for z, a in [
          (-1.845, 0.471),
          (-0.89, 0.453),
          (-0.827, 0.689),
          (-0.789, 0.765),
          (0.837, 0.765),
          (0.92, 0.562),
          (1.544, 0.562),
          (1.63, 0.747),
          (2.014, 0.716),
        ]
      ],
      m['liner'],
      root,
    )
    block(
      'Reinforce' + key, (s * 0.518, 0.188, 0.014), (0.065, 0.059, 1.571), m['trim'], root, 0.014
    )
    for i, z in enumerate((-1.255, 1.255)):
      x = 0.441 if not i else 0.55
      tag = key + str(i)
      for j, f in enumerate((-1, 1)):
        rail(
          'Wishbone' + tag + str(j),
          [(s * 0.23, 0.201, z + f * 0.193), (s * 0.371, 0.206, z + f * 0.104), (s * x, 0.222, z)],
          0.021,
          m['trim'],
          root,
        )
      rail('HalfShaft' + tag, [(s * 0.128, 0.288, z), (s * x, 0.307, z)], 0.021, m['dark'], root)
  block('Panel', (0, 0.251, 0.012), (1.44, 0.053, 1.786), m['liner'], root, 0.017)
  block('Bellhousing', (0, 0.372, -1.272), (0.561, 0.367, 0.691), m['trim'], root, 0.046)
  block('RadiatorTunnel', (0, 0.483, -1.756), (1.025, 0.415, 0.225), m['liner'], root, 0.017)
  block(
    'ToeBoard', (0, 0.644, -0.881), (1.081, 0.438, 0.059), m['liner'], root, 0.025, (-0.32, 0, 0)
  )
  block('RearShelf', (0, 0.81, 1.618), (1.352, 0.31, 0.31), m['liner'], root, 0.05)
  block('Reservoir', (0.197, 0.253, 0.92), (0.548, 0.139, 0.471), m['trim'], root, 0.035)
  block('SpareWell', (0.131, 0.367, 1.786), (0.838, 0.24, 0.452), m['liner'], root, 0.077)
  block('AYC', (0, 0.298, 1.26), (0.444, 0.224, 0.292), m['trim'], root, 0.061)
  for i, z in enumerate((-1.255, 1.255)):
    block('Cradle' + str(i), (0, 0.181, z), (0.746, 0.058, 0.119), m['trim'], root, 0.017)
  rail(
    'Prop',
    [(0, 0.238, -1.163), (0, 0.229, -0.583), (0, 0.231, 0.422), (0, 0.256, 1.164)],
    0.029,
    m['dark'],
    root,
  )
  rail(
    'Tube',
    [
      (-0.227, 0.402, -1.38),
      (-0.22, 0.307, -0.941),
      (-0.153, 0.196, -0.681),
      (-0.154, 0.192, -0.327),
      (-0.153, 0.19, 0.682),
      (-0.223, 0.233, 1.011),
      (-0.311, 0.348, 1.231),
      (-0.365, 0.319, 1.465),
      (-0.421, 0.257, 1.669),
    ],
    0.031,
    m['trim'],
    root,
  )
  block('Cat', (-0.153, 0.213, -0.443), (0.139, 0.102, 0.298), m['rim'], root, 0.038)
  section(
    'Muffler',
    [
      [(x - 0.442, y + 0.265, z) for x, y in ring(0.143 * w, 0.082 * w, 0.064 * w, 8)]
      for z, w in ((1.638, 0.88), (1.65, 0.99), (1.67, 1), (1.964, 1), (1.975, 0.99), (1.983, 0.88))
    ],
    m['trim'],
    root,
    soft=True,
  )
  for j, z in enumerate((1.665, 1.966)):
    path = [(x - 0.442, y + 0.265, z) for x, y in ring(0.144, 0.083, 0.064, 9)]
    rail('Seam' + str(j), path + path[:1], 0.0035, m['rim'], root)
  p = (-0.508, 0.249, 1.954)
  lathe(
    'Finisher',
    [
      (0, 0.038),
      (0.053, 0.045),
      (0.121, 0.0455),
      (0.176, 0.0455),
      (0.186, 0.044),
      (0.186, 0.041),
      (0.179, 0.04),
      (0.144, 0.039),
      (0, 0.033),
    ],
    m['rim'],
    root,
    axis=2,
    center=p,
  )
  lathe(
    'Carbon',
    [(0.033, 0.041), (0.165, 0.040), (0.174, 0.039), (0.17, 0.038), (0.049, 0.001), (0.039, 0.001)],
    m['liner'],
    root,
    axis=2,
    center=p,
  )
