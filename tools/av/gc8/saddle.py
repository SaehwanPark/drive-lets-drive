"""Bolt-on box sections around an open boot with a raised lower stop pod."""

from kit import block, rail
from surface import steps


def opening(u, t):
  r = max(0, min((u - 0.461) / 0.286, (1 - u) / 0.253))
  v = max(0, min(u / 0.046, (0.408 - u) / 0.362))
  return u + r * (0.096 + 0.08 * t - 0.143 * t**7) - v * (0.026 * t + 0.012)


def wing(p, m):
  block('Spreader', (0, 0.98, 1.948), (1.303, 0.109, 0.246), m['coat'], p, 0.038, (0.071, 0, 0))
  block('CenterPod', (0, 1.029, 2.018), (0.54, 0.081, 0.166), m['coat'], p, 0.038)
  block('CenterTrim', (0, 1.033, 2.097), (0.378, 0.042, 0.019), m['gasket'], p, 0.009)
  block('CenterStop', (0, 1.033, 2.106), (0.354, 0.027, 0.011), m['stop'], p, 0.005)
  for s in (-1, 1):
    name = str(s)
    block('Sock' + name, (s * 0.596, 0.947, 1.899), (0.199, 0.088, 0.359), m['coat'], p, 0.039)
    block(
      'Support' + name,
      (s * 0.63, 1.092, 1.954),
      (0.104, 0.354, 0.269),
      m['coat'],
      p,
      0.048,
      (0.12, 0, -s * 0.245),
    )
    block('Cap' + name, (s * 0.657, 1.225, 2.016), (0.146, 0.091, 0.277), m['coat'], p, 0.044)
  block('Upper', (0, 1.226, 1.989), (1.31, 0.053, 0.211), m['coat'], p, 0.026, (-0.053, 0, 0))
  rail(
    'Lip',
    [(u * 0.67, 1.246 - 0.009 * u * u, 2.09 + 0.011 * u * u) for u in steps(50, -1, 1)],
    0.012,
    m['coat'],
    p,
  )
