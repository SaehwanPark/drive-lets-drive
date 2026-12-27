"""Split pad with the instrument pack inside a moulded open pocket."""

from kit import block, rail, sheet
from surface import steps, mix
from math import sin, cos, pi

continuous = True


def side(p, m, x, s, t):
  path = [
    (x - s * a, b, z)
    for a, b, z in [
      (0.091, 0.056, 0.908),
      (0.148, 0.15, 0.418),
      (0.201, 0.136, -0.21),
      (0.187, 0.101, -0.321),
      (0.127, -0.074, -0.59),
      (0.079, -0.226, -0.821),
      (0.042, -0.305, -0.927),
      (0.03, -0.398, -0.99),
    ]
  ]
  rail('Arc' + t, path, 0.039, m['fabric'], p, steps=22)
  rail(
    'Bond' + t, [(x - s * 0.024, y - 0.025, z - 0.004) for x, y, z in path], 0.012, m['gasket'], p, steps=14
  )
  rail('Return' + t, [(x - s * 0.009, y - 0.015, z + 0.034) for x, y, z in path], 0.006, m['seat'], p)
  block('CornerPod' + t, (x - s * 0.101, -0.308, -0.875), (0.198, 0.123, 0.384), m['seat'], p, 0.051)


def instrument(spec, p, m, c, half):
  block('Deck', (c, -0.437, -0.765), (half * 2, 0.259, 0.312), m['seat'], p, 0.033)
  for k, (a, b) in enumerate([(c - half, -0.202), (0.202, c + half)]):
    block('CrashPad' + str(k), ((a + b) / 2, -0.393, -0.659), (b - a, 0.195, 0.292), m['seat'], p, 0.051)
    rail('Emboss' + str(k), [(x, -0.32, -0.546) for x in steps(15, a, b)], 0.006, m['dark'], p)
  block('Pack', (0, -0.318, -0.597), (0.357, 0.174, 0.059), m['seat'], p, 0.017, (-0.19, 0, 0))
  block('Inset', (0, -0.313, -0.574), (0.315, 0.123, 0.015), m['gasket'], p, 0.005, (-0.19, 0, 0))

  def surround(t, k):
    a = pi * (1 - t)
    return (0.2 * cos(a), -0.345 + 0.12 * sin(a), mix(-0.52, -0.762, k) - 0.011 * sin(a))

  sheet('Hood', [[surround(t, v) for v in steps(14)] for t in steps(67)], m['seat'], p, flip=True)
  rail('Bezel', [surround(t, 0) for t in steps(63)], 0.012, m['seat'], p)
  rail('Piping', [surround(t, 0.097) for t in steps(63)], 0.002, m['stitch'], p)
  block('Below', (0, -0.435, -0.598), (0.481, 0.122, 0.164), m['seat'], p, 0.023)
  block('Lip', (0, -0.382, -0.524), (0.338, 0.025, 0.106), m['trim'], p, 0.011)
  for s in [-1, 1]:
    block('Clamp' + str(s), (0.189 * s, -0.314, -0.556), (0.062, 0.126, 0.081), m['trim'], p, 0.024)
