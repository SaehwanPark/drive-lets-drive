"""Formed recess in the rear stamping. The A-trim follows one continuous run."""

from kit import rail, block
from surface import steps, curve
from .panels import deck

continuous = True


def valance(x, y, z):
  a = max(0, min(1, (0.289 - abs(x)) / 0.044))
  b = max(0, min(1, (0.148 - abs(y - 0.375)) / 0.032))
  return z - 0.053 * a * b


def plate(p, m):
  block('Recess', (0, 0.375, 2.115), (0.484, 0.219, 0.021), m['gasket'], p, 0.01)
  block('Registration', (0, 0.375, 2.13), (0.33, 0.165, 0.006), m['disc'], p, 0.002)
  for s in [-1, 1]:
    block('TagLamp' + str(s), (s * 0.102, 0.478, 2.132), (0.083, 0.019, 0.036), m['reverse'], p, 0.008)


def opening(u, t):
  # Rake the rear edge and ease the bottom corner into the C post.
  q = max(0, 1 - abs(u - 0.747) / 0.253)
  return u + q * (0.112 - 0.131 * t**5 - 0.032 * max(0, 1 - t * 7) ** 2)


def seams(p, m, stay=True):
  for s in (-1, 1):
    for i, (a, b) in enumerate([(-1.706, -0.866), (1.576, 1.706)]):
      rail(
        'CapJoint' + str(s) + str(i),
        [deck(s * (0.804 + 0.043 * (z - a)), z) for z in steps(32, a, b)],
        0.0032,
        m['seal'],
        p,
      )
    if stay:
      block('EndStay' + str(s), (s * 0.679, 1.188, 2.02), (0.031, 0.073, 0.276), m['coat'], p, 0.014)
    block('SillReturn' + str(s), (s * 0.79, 0.185, 1.729), (0.089, 0.047, 0.105), m['coat'], p, 0.019)
  block('Luggage', (0, 0.503, 1.831), (1.519, 0.547, 0.378), m['liner'], p, 0.049)
  block('FrontCradle', (0, 0.428, -1.837), (1.529, 0.523, 0.31), m['liner'], p, 0.044)


def side(p, m, x, s, tag):
  path = curve(
    [
      (-1.14, 0.03, -0.397),
      (-0.791, 0.068, -0.172),
      (-0.378, 0.162, 0.074),
      (-0.188, 0.204, 0.12),
      (0.271, 0.157, 0.127),
      (0.671, 0.13, 0.091),
    ]
  )
  points = [(x - s * dx, y, z) for z in steps(64, -1.14, 0.671) for dx, y in [path(z)]]
  rail('Pillar' + tag, points, 0.044, m['seat'], p, steps=24)
  rail('Piping' + tag, [(a - s * 0.042, y, z + 0.013) for a, y, z in points], 0.007, m['seal'], p)
  rail(
    'TopStitch' + tag, [(a - s * 0.036, y - 0.013, z + 0.023) for a, y, z in points], 0.0014, m['stitch'], p
  )
  block('CornerVent' + tag, (x - s * 0.077, -0.309, -0.834), (0.118, 0.022, 0.132), m['dark'], p, 0.01)
