"""Plane-mounted inclined plate and folded triangular door trim."""

from kit import block, sheet, rail
from surface import steps
from .panels import deck

continuous = True


def valance(x, y, z):
  return z - 0.019 * max(0, 1 - (x / 0.349) ** 6) * max(0, 1 - ((y - 0.39) / 0.18) ** 6)


def plate(p, m):
  block('PlateGasket', (0, 0.381, 2.141), (0.474, 0.239, 0.035), m['dark'], p, 0.017, (-0.088, 0, 0))
  block('Registration', (0, 0.38, 2.16), (0.33, 0.165, 0.009), m['disc'], p, 0.004, (-0.088, 0, 0))


def opening(u, t):
  return u + max(0, min((u - 0.461) / 0.286, (1 - u) / 0.253)) * (0.081 - 0.112 * t)


def seams(p, m):
  for s in (-1, 1):
    rail('HoodJoint' + str(s), [deck(s * 0.818, z) for z in steps(38, -1.708, -0.862)], 0.004, m['dark'], p)
    rail('RearSeal' + str(s), [deck(s * 0.617, z) for z in steps(10, 1.564, 1.709)], 0.004, m['dark'], p)
    rail('EndPlate' + str(s), [(s * 0.678, 1.196, z) for z in steps(32, 1.917, 2.15)], 0.023, m['coat'], p)
    block('Undertray' + str(s), (0, 0.219, s * 1.834), (1.604, 0.085, 0.319), m['liner'], p, 0.034)
    block('Finisher' + str(s), (s * 0.61, 0.229, 2.064), (0.347, 0.117, 0.105), m['coat'], p, 0.033)
  block('Skid', (0, 0.175, -1.995), (1.325, 0.064, 0.139), m['dark'], p, 0.026)


def side(p, m, x, s, tag):
  pts = [
    (x - s * dx, y, z)
    for dx, y, z in [
      (0.019, -0.429, -1.139),
      (0.069, -0.209, -0.883),
      (0.178, 0.102, -0.362),
      (0.184, 0.122, -0.273),
      (0.166, 0.127, 0.047),
      (0.121, 0.119, 0.553),
    ]
  ]
  sheet(
    'TrimPlate' + tag,
    [
      [
        (a - s * d, y + v, z + h)
        for d, v, h in [
          (-0.032, -0.012, 0.045),
          (0.013, -0.038, 0.032),
          (0.052, -0.016, 0.015),
          (0.046, 0.014, -0.029),
          (0.011, 0.028, -0.053),
          (-0.033, 0.004, -0.061),
        ]
      ]
      for a, y, z in pts
    ],
    m['seat'],
    p,
    wrap=True,
    flip=s > 0,
  )
  rail('Lap' + tag, [(a - s * 0.046, y + 0.014, z - 0.027) for a, y, z in pts], 0.008, m['gasket'], p)
  block('Scuttle' + tag, (x - s * 0.056, -0.302, -0.969), (0.147, 0.08, 0.245), m['trim'], p, 0.034)
