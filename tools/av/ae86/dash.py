from kit import block, rail, material, lathe
from interior import vent

continuous = True


def side(p, m, x, s, t):
  path = [
    (x - s * dx, y, z)
    for dx, y, z in [
      (0.155, 0.127, 0.174),
      (0.161, 0.117, -0.133),
      (0.142, 0.059, -0.302),
      (0.106, -0.066, -0.479),
      (0.041, -0.276, -0.766),
      (0.018, -0.382, -0.922),
    ]
  ]
  rail('WindFrame' + t, path, 0.038, m['fabric'], p, steps=19)
  rail('PillarSeal' + t, [(u - 0.03 * s, y - 0.014, z) for u, y, z in path], 0.0085, m['gasket'], p)
  rail('Piping' + t, [(u - 0.009 * s, y - 0.021, z + 0.023) for u, y, z in path], 0.006, m['seat'], p)
  block('Toe' + t, (x - 0.072 * s, -0.335, -0.801), (0.132, 0.174, 0.252), m['seat'], p, 0.026)


def panel(spec, p, m, c, half, custom=False):
  brick = material('Oxblood', 0x642824, 0.616)
  block('Tray', (c, -0.425, -0.777), (2 * half, 0.244, 0.29), m['seat'], p, 0.018)
  block('DashApron', (c, -0.518, -0.669), (2 * half, 0.202, 0.232), brick, p, 0.022)
  block('PadEdge', (c, -0.41, -0.6), (2 * half, 0.022, 0.056), m['dark'], p, 0.007)
  block('Glove', (c - 0.351, -0.518, -0.548), (0.521, 0.16, 0.018), brick, p, 0.006)
  block('GloveKey', (c - 0.346, -0.463, -0.531), (0.073, 0.023, 0.019), m['dark'], p, 0.005)
  block('Radio', (c, -0.555, -0.561), (0.252, 0.219, 0.081), m['seal'], p, 0.021)
  block('Cassette', (c, -0.487, -0.516), (0.15, 0.019, 0.017), m['gasket'], p, 0.003)
  for i in range(5):
    block(
      'Preset' + str(i), (c - 0.066 + i * 0.033, -0.512, -0.511), (0.025, 0.012, 0.01), m['trim'], p, 0.003
    )
  vent('Passenger', p, m, c - 0.59, -0.348, -0.627, 0.119, 0.063)
  vent('Centre', p, m, c, -0.35, -0.613, 0.188, 0.08)
  block('Cluster', (0, -0.309, -0.634), (0.402, 0.201, 0.137), m['trim'], p, 0.022, (-0.174, 0, 0))
  block('DialGlass', (0, -0.309, -0.567), (0.348, 0.145, 0.016), m['gasket'], p, 0.006, (-0.174, 0, 0))
  block('Visor', (0, -0.218, -0.655), (0.407, 0.027, 0.236), m['seat'], p, 0.013, (0.06, 0, 0))
  for s in (-1, 1):
    block(
      'Ear' + str(s),
      (s * 0.196, -0.315, -0.604),
      (0.026, 0.162, 0.093),
      m['seat'],
      p,
      0.009,
      (-0.209, 0, 0),
    )
    rail('Pull' + str(s), [(s * 0.046, -0.293, -0.437), (s * 0.211, -0.29, -0.461)], 0.009, m['dark'], p)
    block('StalkEnd' + str(s), (s * 0.194, -0.291, -0.46), (0.071, 0.026, 0.026), m['trim'], p, 0.009)
  if custom:
    return
  for i in range(2):
    y = -0.294 - 0.092 * i
    lathe(
      'SideAir' + str(i),
      [(-0.033, 0.001), (-0.033, 0.046), (0.014, 0.044), (0.016, 0.036), (0.01, 0.002)],
      m['black'],
      p,
      center=(0.291, y, -0.597),
      axis=2,
      steps=40,
    )
    for j in [-1, 0, 1]:
      block(
        'Slat' + str(i) + str(j),
        (0.291, y + j * 0.015, -0.579),
        (0.065 - 0.007 * abs(j), 0.003, 0.011),
        m['trim'],
        p,
        0.001,
      )
