"""Tapered curved lens reflected into the quarter. Wraparound rear valance."""

from kit import rail, sheet, block
from surface import steps, mix
from .ends import nose
from .saloon import joints


def high(p, m):
  block('StopHousing', (0, 1.022, 1.985), (0.512, 0.089, 0.233), m['coat'], p, 0.041, (-0.052, 0, 0))
  block('StopBead', (0, 1.042, 2.096), (0.39, 0.041, 0.025), m['lacquer'], p, 0.011)
  block('CenterStop', (0, 1.042, 2.106), (0.362, 0.027, 0.014), m['stop'], p, 0.006)


def cluster(add):
  add('Gasket', 0.548, 0.669, 0.517, 0.208, 0.008, 'gasket', 0.035)
  add('BodyLens', 0.552, 0.669, 0.51, 0.194, 0.012, 'lacquer', 0.032)
  add('Marker', 0.551, 0.706, 0.491, 0.12, 0.016, 'run', 0.033)
  add('Brake_', 0.59, 0.705, 0.388, 0.105, 0.019, 'stop', 0.027)
  add('BaseGlass', 0.523, 0.608, 0.443, 0.069, 0.018, 'reflector')
  add('Signal_R', 0.63, 0.605, 0.191, 0.048, 0.022, 'signal')
  add('Reverse_', 0.413, 0.61, 0.202, 0.047, 0.022, 'reverse')
  for i in range(3):
    add('LowerEdge' + str(i), 0.52, 0.591 + i * 0.014, 0.401, 0.0021, 0.024, 'rim', 0.001)


def returns(p, m):
  joints(p, m)
  for s in (-1, 1):
    for i, (dy, dz, dx, mat) in enumerate(
      [(0.101, 0.018, 0.019, 'gasket'), (0.093, 0.031, 0.022, 'lacquer'), (0.075, 0.045, 0.026, 'run')]
    ):

      def bulge(t, v):
        x = 0.789 + (0.034 + dx) * (1 - (1 - t) ** 3)
        y = 0.665 + 0.024 * t + v * dy * (1 - 0.168 * t * t)
        z = mix(nose(1, 0.789, y, 0.018), 1.714 + dz + 0.078 * abs(v) ** 3, t)
        return (s * x, y, z)

      sheet(
        'Sweep' + str(i) + str(s),
        [[bulge(t, v) for v in steps(20, -1, 1)] for t in steps(30)],
        m[mat],
        p,
        flip=s > 0,
      )

    def foot(u, t):
      x = mix(0.519, 0.829 - 0.061 * u**4, t)
      y = 0.178 + 0.049 * u**2 + 0.051 * t**4
      z = 1.678 + 0.448 * u
      return (s * x, y, z)

    sheet('Apron' + str(s), [[foot(u, t) for t in steps(15)] for u in steps(16)], m['coat'], p, flip=s < 0)
    rail('Shoe' + str(s), [foot(u, 1) for u in steps(18)], 0.016, m['coat'], p)
