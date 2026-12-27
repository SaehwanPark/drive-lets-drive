"""Treat the rear light as a band of the continuous corner surface."""

from kit import block, mesh, rail, sheet
from surface import mix, steps


def rear(p, m):
  def end(x, y):
    k = abs(x) / 0.841
    return 2.126 - 0.02 * k**2 - 0.246 * k**16 + 0.049 * max(0, 1 - ((y - 0.393) / 0.157) ** 2)

  sheet(
    'SkinRear',
    [[(x, y, end(x, y)) for x in steps(132, -0.841, 0.841)] for y in steps(39, 0.182, 0.89)],
    m['coat'],
    p,
  )
  block('Registration', (0, 0.667, 2.134), (0.338, 0.165, 0.01), m['disc'], p, 0.004)
  block('Rebate', (0, 0.766, 2.135), (1.092, 0.033, 0.033), m['coat'], p, 0.009)
  rail('Lip', [(x, 0.534, end(x, 0.534) + 0.004) for x in steps(99, -0.816, 0.816)], 0.005, m['gasket'], p)
  for s, t in [(-1, 'L'), (1, 'R')]:

    def strip(i, bottom, top, mat):
      levels = steps(7, bottom, top)
      x0, y0, z0 = s * 0.647, (top + bottom) / 2, 2.084

      def pos(u, y):
        x = mix(0.535 - 0.466 * (y - 0.543), 0.848 - 0.116 * max(0, (y - 0.741) / 0.13) ** 1.5, u)
        return (s * x - x0, y - y0, max(end(x, y) + 0.016, 2.127 - 0.277 * u**7) - z0)

      rows = [[pos(u, y) for u in steps(53)] for y in levels]
      pts = [v for row in rows for v in row]
      faces = []
      for a in range(len(levels) - 1):
        for b in range(53):
          k = a * 54 + b
          f = (k, k + 1, k + 55, k + 54)
          faces.append(f if s > 0 else f[::-1])
      mesh(i + t, pts, faces, m[mat], p, center=(x0, y0, z0), smooth=True)

    strip('Brake_', 0.564, 0.706, 'stop')
    strip('White', 0.706, 0.75, 'reverse')
    strip('Signal_R', 0.75, 0.853, 'signal')
    block('Return' + t, (s * 0.804, 0.644, 1.986), (0.087, 0.162, 0.299), m['lacquer'], p, 0.042)
    block('Fog' + t, (s * 0.749, 0.352, -2.115), (0.148, 0.147, 0.069), m['lens'], p, 0.034)
    block(
      'Vent' + t, (s * 0.173, 0.787, -1.438), (0.247, 0.026, 0.289), m['gasket'], p, 0.007, (-0.079, 0, 0)
    )
  block('Inlet', (0.501, 0.331, -2.151), (0.194, 0.164, 0.02), m['gasket'], p, 0.009)
  block('LampPlate', (-0.526, 0.32, -2.148), (0.308, 0.153, 0.013), m['disc'], p, 0.006)
  block('Sill', (0, 0.169, -1.949), (1.685, 0.109, 0.447), m['coat'], p, 0.041)
