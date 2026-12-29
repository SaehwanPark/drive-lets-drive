"""Driver sits against the front lumbar pad. Three-point belt and restrained head."""

from math import cos, pi, sin

from kit import block, material, mount, rail, sheet
from profiles import closed, mix, oval, samples, stations

from .column import SIDES


def head(hip, ref, m):
  h = mount('Helmet', (ref[0], 1.282, 0.265), hip)
  contour = stations(
    [
      (-0.131, 0.063, 0.084, -0.041),
      (-0.122, 0.089, 0.116, -0.03),
      (-0.072, 0.108, 0.139, -0.012),
      (-0.027, 0.114, 0.142, 0),
      (0.026, 0.119, 0.14, 0.007),
      (0.075, 0.103, 0.117, 0.013),
      (0.111, 0.066, 0.072, 0.015),
      (0.13, 0.019, 0.027, 0.017),
      (0.131, 0.006, 0.007, 0.018),
    ]
  )

  def surface(a, y, d=0.0):
    w, r, z = contour(y)
    return (w + d) * sin(a), y, z - (r + d) * cos(a)

  path = samples(-pi, pi, 56)
  closed(
    'GraniteShell',
    [[surface(a, y) for a in path[:-1]] for y in samples(-0.13, 0.131, 33)],
    m['dusk'],
    h,
  )
  for j, y in enumerate([-0.117, -0.108, 0.076, 0.081]):
    rail(
      'Flash' + str(j),
      [surface(a, y, 0.0003) for a in path],
      0.0028 if j % 2 == 0 else 0.0016,
      m['strap'] if j < 2 else m['ice'],
      h,
      steps=7,
    )
  band = []
  for u in samples(0, 1, 10):
    band.append(
      [
        surface(a, mix(-0.019 + 0.017 * sin(a) ** 2, 0.066 - 0.014 * sin(a) ** 2, u), 0.0075)
        for a in samples(-1.492, 1.492, 40)
      ]
    )
  sheet('SmokedShield', band, m['polar'], h, flip=True)
  for j in [-1, 0]:
    rail('ShieldBead' + str(j), band[j], 0.0033, m['gasket'], h)
  for k, s in SIDES:
    block('Cam' + k, (s * 0.121, 0.021, -0.017), (0.014, 0.031, 0.033), m['dark'], h, 0.0066)
    rail(
      'Chin' + k,
      [surface(s * a, -0.056 + 0.012 * sin(a), 0.001) for a in samples(0.07, 0.62, 18)],
      0.004,
      m['strap'],
      h,
    )
  closed(
    'Collar',
    [[(-0.385 + 0.066 * u, y, 0.258 + 0.064 * v) for u, v in oval(24)] for y in [1.074, 1.204]],
    m['suit'],
    hip,
  )


def posture(hip, m):
  jacket = []
  for y, w, z, d in [
    (0.512, 0.141, 0.136, 0.091),
    (0.577, 0.171, 0.105, 0.132),
    (0.651, 0.149, 0.105, 0.107),
    (0.711, 0.153, 0.101, 0.111),
    (0.771, 0.155, 0.13, 0.115),
    (0.909, 0.158, 0.174, 0.108),
    (1.019, 0.183, 0.229, 0.112),
    (1.072, 0.198, 0.259, 0.096),
    (1.101, 0.18, 0.261, 0.082),
    (1.129, 0.124, 0.252, 0.068),
    (1.141, 0.077, 0.257, 0.065),
  ]:
    jacket.append([(-0.391 + w * u, y, z + d * v) for u, v in oval(36, 0.709)])
  closed('Overcoat', jacket, m['suit'], hip)
  rail('Fastener', [p[27] for p in jacket[2:]], 0.0035, m['ice'], hip)
  closed(
    'CollarStand',
    [
      [(-0.384 + w * u, y, 0.25 + w * 0.843 * v) for u, v in oval(32, 0.862)]
      for w, y in [(0.109, 1.098), (0.081, 1.158), (0.074, 1.155), (0.086, 1.098)]
    ],
    m['strap'],
    hip,
  )
  for k, s in SIDES:
    knee = 0.176 if s < 0 else 0.109
    # Taper the trouser legs at the knees and fold them onto the sloping footwell.
    pants = []
    for x, y, z, w, r, a in [
      (0.096, 0.588, 0.193, 0.099, 0.102, 0),
      (0.099, 0.596, 0.067, 0.092, 0.092, -0.1),
      (0.124, 0.634, -0.121, 0.087, 0.083, -0.15),
      (knee, 0.673, -0.241, 0.08, 0.079, -0.1),
      (knee, 0.673, -0.309, 0.074, 0.076, 0.518),
      (knee, 0.647, -0.378, 0.068, 0.063, 0.735),
      (knee + 0.012, 0.556, -0.473, 0.066, 0.058, 0.928),
      (knee + 0.022, 0.446, -0.536, 0.041, 0.046, 1.041),
      (knee + 0.024, 0.394, -0.577, 0.042, 0.041, 1.023),
    ]:
      pants.append(
        [
          (-0.386 + s * (x + w * u), y + r * v * cos(a), z - r * v * sin(a))
          for u, v in oval(24, 0.88)
        ]
      )
    closed('Leg' + k, pants, m['suit'], hip)
    x = -0.386 + s * (knee + 0.024)
    dz = -0.025 if s < 0 else 0.007
    closed(
      'Oxford' + k,
      [
        [(x + u * w, y + 0.032 * v, z + dz + 0.034 * v) for u, v in oval(24, 0.694)]
        for y, z, w in [
          (0.354, -0.539, 0.034),
          (0.375, -0.576, 0.045),
          (0.405, -0.615, 0.049),
          (0.471, -0.691, 0.051),
          (0.492, -0.716, 0.042),
          (0.505, -0.73, 0.025),
        ]
      ],
      m['nappa'],
      hip,
    )
  # Anchor the shoulder run in the existing left adjustable guide and descend to the inboard buckle.
  belt = [
    (-0.717, 1.213, 0.277),
    (-0.592, 1.156, 0.209),
    (-0.518, 1.118, 0.176),
    (-0.476, 1.063, 0.138),
    (-0.395, 0.963, 0.076),
    (-0.342, 0.905, 0.056),
    (-0.266, 0.774, 0.032),
    (-0.218, 0.666, 0.023),
    (-0.143, 0.524, 0.191),
    (-0.244, 0.643, 0.016),
    (-0.398, 0.667, -0.001),
    (-0.547, 0.664, 0.032),
    (-0.622, 0.561, 0.129),
    (-0.664, 0.42, 0.248),
  ]
  closed(
    'SeatBelt',
    [
      [(x + u * 0.019 * (1 - t), y + u * 0.022 * t, z + v * 0.002) for u, v in oval(12, 0.306)]
      for j, (x, y, z) in enumerate(belt)
      for t in [0.38 if j < 8 else 0.919]
    ],
    m['strap'],
    hip,
  )
  rail('Binding', belt, 0.002, m['cord'], hip, steps=6)


def build(cabin, ref, m):
  m.update(
    suit=material('Wool', 0x253344, 0.742),
    dusk=material('Anodic', 0x878E91, 0.26, 0.412),
    ice=material('BluePiping', 0x83B2C1, 0.368, 0.15),
    strap=material('PolyesterBelt', 0x171921, 0.626),
    nappa=material('ChestnutHide', 0x5D483C, 0.472, 0.014, 0x150F0B),
    polar=material('Polarised', 0x1B2531, 0.168, 0.617),
  )
  root = mount('Pilot', tuple(-a for a in ref), cabin)
  hip = mount('Hip', parent=root)
  head(hip, ref, m)
  posture(hip, m)
  return root
