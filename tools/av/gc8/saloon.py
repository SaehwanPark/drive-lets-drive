"""Four-door tail returns, rear wiper and the horizontal dashboard cubby."""

from kit import block, rail, sheet
from surface import steps, mix
from .ends import nose


def cluster(add):
  add('Socket', 0.546, 0.69, 0.522, 0.209, 0.01, 'gasket', 0.037)
  add('Lens', 0.549, 0.693, 0.513, 0.198, 0.013, 'lacquer', 0.028)
  add('Tail', 0.55, 0.73, 0.497, 0.113, 0.016, 'run', 0.031)
  add('Brake_', 0.567, 0.731, 0.415, 0.094, 0.02, 'stop', 0.027)
  add('GlassLower', 0.523, 0.632, 0.447, 0.066, 0.018, 'reflector')
  add('Signal_R', 0.626, 0.631, 0.203, 0.054, 0.02, 'signal')
  add('Reverse_', 0.407, 0.636, 0.191, 0.057, 0.022, 'reverse')
  for n in range(4):
    add('PrismRear' + str(n), 0.517, 0.616 + 0.011 * n, 0.411, 0.002, 0.025, 'rim', 0.0007)
  add('Moulding', 0.536, 0.58, 0.487, 0.004, 0.009, 'dark')


def returns(p, m):
  for s in (-1, 1):
    for j, (mat, dy, dx) in enumerate(
      (('gasket', 0.094, 0.008), ('lacquer', 0.086, 0.011), ('run', 0.072, 0.015))
    ):

      def patch(t, v):
        y = 0.694 + v * dy * (1 - 0.61 * t**4) + 0.007 * t
        x = 0.796 + (0.031 + dx) * t**0.68
        z = mix(nose(1, 0.796, y, 0.015), 1.797 + 0.073 * v * v, t)
        return x * s, y, z

      sheet(
        'TailCap' + str(s) + str(j),
        [[patch(t, v) for v in steps(17, -1, 1)] for t in steps(25)],
        m[mat],
        p,
        flip=s > 0,
      )
    # A painted return at the exhaust cut-out.
    block(
      'ApronEdge' + str(s),
      (s * 0.696, 0.206, 1.919),
      (0.252, 0.074, 0.377),
      m['coat'],
      p,
      0.034,
      (0.018, s * 0.252, 0),
    )
    rail(
      'BootSeam' + str(s),
      [
        (s * x, y, nose(1, x, y, 0.004))
        for x, y in [(0.285, 0.585), (0.29, 0.759), (0.32, 0.808), (0.372, 0.888), (0.397, 0.903)]
      ],
      0.003,
      m['gasket'],
      p,
    )
  rail(
    'RearArm', [(0, 1.001, 1.495), (-0.021, 1.063, 1.425), (-0.213, 1.071, 1.402)], 0.009, m['gasket'], p
  )
  rail(
    'RearWiper', [(-0.497, 1.079, 1.381), (-0.22, 1.071, 1.419), (0.087, 1.064, 1.448)], 0.008, m['seal'], p
  )


def instrument(spec, p, m, c, half):
  from .complete import dash

  dash(spec, p, m, c, half)
  block('Shelf', (c, -0.278, -0.595), (0.218, 0.048, 0.041), m['seal'], p, 0.018)
  block('Cubby', (c, -0.278, -0.573), (0.199, 0.041, 0.017), m['gasket'], p, 0.008)
  block('TrayLip', (c, -0.298, -0.567), (0.186, 0.005, 0.014), m['trim'], p, 0.002)
  block('Airbag', (c - 0.33, -0.424, -0.562), (0.372, 0.164, 0.082), m['seat'], p, 0.033)
  block('DashLatch', (c - 0.335, -0.538, -0.541), (0.085, 0.029, 0.042), m['trim'], p, 0.012)


def joints(p, m):
  for s in (-1, 1):
    path = [
      (0.281, 0.583),
      (0.286, 0.733),
      (0.294, 0.759),
      (0.312, 0.784),
      (0.348, 0.809),
      (0.408, 0.867),
      (0.449, 0.905),
    ]
    rail(
      'BootSeam' + str(s),
      [
        (s * x, y, nose(1, x, y, 0.007))
        for (a, b), (c, d) in zip(path, path[1:])
        for t in steps(6)[:-1]
        for x, y in [(mix(a, c, t), mix(b, d, t))]
      ],
      0.0033,
      m['gasket'],
      p,
    )
  rail(
    'BootTop',
    [(x, 0.907, nose(1, x, 0.905, 0.006)) for x in steps(44, -0.447, 0.447)],
    0.0032,
    m['seal'],
    p,
  )
  rail('RearArm', [(0, 1.022, 1.522), (-0.012, 1.063, 1.46), (-0.224, 1.09, 1.435)], 0.011, m['seal'], p)
  rail(
    'RearWiper',
    [(-0.514, 1.088, 1.433), (-0.219, 1.086, 1.449), (0.071, 1.083, 1.441)],
    0.008,
    m['gasket'],
    p,
  )
