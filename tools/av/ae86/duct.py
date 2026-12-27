"""Variable bonnet crown and a single tower of inset vents."""

from kit import rail, block, lathe
from surface import steps
from .press import shoulder as line, top
from . import dash

continuous = True


def crown(z):
  return 0.014 - 0.009 * max(0, 1 - ((z + 0.922) / 0.387) ** 2) ** 2


def finish(p, m, at, t, s):
  rail(
    'Bonnet' + t,
    [
      (s * (0.695 + 0.043 * v), top(z)[0] - 0.0115 + crown(z) * 0.12 + 0.014 - crown(z), z)
      for v, z in zip(steps(72), steps(72, -1.634, -0.724))
    ],
    0.003,
    m['seal'],
    p,
  )
  rail('ShadowEdge' + t, [at(0.812, z, 0.008) for z in steps(73, -0.673, 1.598)], 0.005, m['gasket'], p)
  for j in (-1, 1):
    rail(
      'DoorPost' + t + str(j),
      [at(0.809 + v * 0.477, 0.551 - v * 0.063 + j * 0.029, 0.005) for v in steps(48)],
      0.004,
      m['seal'],
      p,
    )


def side(p, m, x, s, t):
  pts = [
    (x - s * dx, y, z)
    for dx, y, z in [
      (0.151, 0.132, 0.161),
      (0.15, 0.128, -0.151),
      (0.145, 0.071, -0.29),
      (0.109, -0.042, -0.465),
      (0.03, -0.27, -0.814),
      (0.02, -0.329, -0.931),
    ]
  ]
  rail('Post' + t, pts, 0.032, m['cloth'], p, steps=8)
  rail('SashSeal' + t, [(u - 0.031 * s, y - 0.006, z) for u, y, z in pts], 0.009, m['seal'], p)
  rail('Liner' + t, [(u + 0.022 * s, y - 0.017, z + 0.012) for u, y, z in pts], 0.007, m['seat'], p)
  block('Bulk' + t, (x - 0.041 * s, -0.347, -0.862), (0.113, 0.159, 0.24), m['fabric'], p, 0.028)


def panel(spec, p, m, c, half):
  dash.panel(spec, p, m, c, half, True)
  block('Tower', (0.26, -0.3, -0.589), (0.118, 0.205, 0.087), m['trim'], p, 0.017, (-0.102, 0, 0))
  for n in range(2):
    y = -0.251 - n * 0.091
    z = -0.553 + n * 0.01
    lathe(
      'Socket' + str(n),
      [(-0.032, 0.001), (-0.028, 0.045), (0.02, 0.045), (0.022, 0.039), (0.01, 0.038), (0.009, 0.001)],
      m['seal'],
      p,
      center=(0.257, y, z),
      axis=2,
      steps=44,
    )
    for i in range(-3, 4):
      block(
        'VentFin' + str(n) + str(i),
        (0.257, y + 0.009 * i, z + 0.017),
        (0.072 - 0.003 * i * i, 0.002, 0.008),
        m['stitch'],
        p,
        0.00065,
        (0.23, 0, 0),
      )
    block('Slider' + str(n), (0.257, y, z + 0.022), (0.014, 0.009, 0.009), m['trim'], p, 0.002)
    block('Stripe' + str(n), (0.257, y, z + 0.027), (0.009, 0.002, 0.0015), m['detail'], p, 0.00045)
  block('Warning', (-0.235, -0.286, -0.582), (0.071, 0.053, 0.064), m['seal'], p, 0.006)
  block('Triangle', (-0.235, -0.283, -0.548), (0.028, 0.019, 0.012), m['lacquer'], p, 0.004)
  rail('Bead', [(x, -0.219, -0.535) for x in steps(39, -0.183, 0.183)], 0.0025, m['stitch'], p)


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous']
