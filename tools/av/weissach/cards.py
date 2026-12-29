"""B166, B169: unpadded cards below the roll. One lock knob, glass crank and release tape."""

from math import cos, sin, tau

from kit import lathe, rail
from profiles import closed, mix, oval, samples

from .press import leading, trailing


def card(leaf, m, k, s):
  def ring(y, d, w):
    a = leading(y) + 0.012
    b = trailing(y) - 0.014
    return [(s * (d + w * u), y, (a + b) * 0.5 + (b - a) * 0.5 * v) for u, v in oval(56, 0.169)]

  closed(
    'DoorCard' + k,
    [
      ring(y, d, w)
      for y, d, w in [
        (0.293, 0.734, 0.014),
        (0.299, 0.729, 0.02),
        (0.307, 0.728, 0.024),
        (0.333, 0.727, 0.025),
        (0.48, 0.727, 0.025),
        (0.661, 0.727, 0.025),
        (0.75, 0.727, 0.025),
        (0.791, 0.726, 0.023),
        (0.812, 0.728, 0.019),
      ]
    ],
    m['skin'],
    leaf,
  )
  closed(
    'DoorTop' + k,
    [
      ring(y, d, w)
      for y, d, w in [
        (0.764, 0.717, 0.017),
        (0.769, 0.717, 0.025),
        (0.78, 0.717, 0.032),
        (0.805, 0.716, 0.034),
        (0.828, 0.718, 0.031),
        (0.839, 0.721, 0.024),
        (0.843, 0.726, 0.014),
      ]
    ],
    m['gasket'],
    leaf,
  )
  for j, y in enumerate([0.317, 0.779]):
    rail(
      'WeltLine' + k + str(j),
      [
        (s * (0.685 if j else 0.703), y, z)
        for z in samples(leading(y) + 0.038, trailing(y) - 0.036, 20)
      ],
      0.002,
      m['thread'],
      leaf,
    )

  def hub(name, cy, cz, profile, mat):
    lathe(
      name + k,
      [(s * (0.702 - h), r) for h, r in profile],
      m[mat],
      leaf,
      center=(0, cy, cz),
      steps=48,
    )

  hub(
    'LockRing',
    0.684,
    -0.053,
    [
      (-0.002, 0.053),
      (0.004, 0.058),
      (0.012, 0.057),
      (0.016, 0.052),
      (0.012, 0.048),
      (0.004, 0.045),
      (0.003, 0.001),
      (-0.002, 0.001),
    ],
    'gasket',
  )
  hub(
    'LockGrip',
    0.684,
    -0.053,
    [(0.002, 0.013), (0.018, 0.022), (0.029, 0.022), (0.033, 0.02), (0.035, 0.001), (0.001, 0.001)],
    'rubber',
  )
  # Finger grip cut into the ribbed circumference of the lock.
  closed(
    'LockKnurl' + k,
    [
      [
        (
          s * (0.702 - d),
          0.684 + r * (1 + 0.053 * cos(36 * t)) * cos(t),
          -0.053 + r * (1 + 0.053 * cos(36 * t)) * sin(t),
        )
        for t in samples(0, tau, 144)[:-1]
      ]
      for d, r in [(0.016, 0.021), (0.019, 0.0223), (0.029, 0.0223), (0.032, 0.020)]
    ],
    m['lug'],
    leaf,
  )
  hub(
    'CrankPivot',
    0.623,
    -0.356,
    [
      (-0.005, 0.018),
      (0.009, 0.031),
      (0.031, 0.028),
      (0.037, 0.024),
      (0.039, 0.003),
      (-0.005, 0.003),
    ],
    'gasket',
  )
  closed(
    'WindowCrank' + k,
    [
      [
        (s * (0.702 - d + r * 0.49 * u), 0.623 - 0.19 * t + r * v, -0.356 - t)
        for u, v in oval(24, 0.51)
      ]
      for t, r, d in [
        (-0.015, 0.015, 0.035),
        (-0.006, 0.029, 0.034),
        (0.014, 0.024, 0.036),
        (0.048, 0.014, 0.038),
        (0.109, 0.012, 0.053),
        (0.124, 0.016, 0.054),
        (0.136, 0.011, 0.054),
      ]
    ],
    m['skin'],
    leaf,
  )
  hub(
    'Knob',
    0.599,
    -0.48,
    [
      (0.048, 0.012),
      (0.061, 0.018),
      (0.082, 0.015),
      (0.094, 0.021),
      (0.099, 0.02),
      (0.102, 0.003),
      (0.05, 0.003),
    ],
    'rubber',
  )
  for i, (z, y) in enumerate([(-0.154, 0.569), (0.063, 0.569), (-0.154, 0.485)]):
    closed(
      'EndCap' + k + str(i),
      [
        [(s * (0.704 - d), y + 0.036 * v * r, z + 0.042 * u * r) for u, v in oval(20, 0.861)]
        for d, r in [(0, 0.943), (0.008, 1), (0.017, 0.91), (0.025, 0.589), (0.029, 0.201)]
      ],
      m['skin'],
      leaf,
    )
  closed(
    'DoorPull' + k,
    [
      [
        (
          s * (0.702 - d + 0.006 * u),
          0.568 + 0.016 * v - 0.005 * sin(t * tau * 0.5),
          mix(-0.154, 0.063, t),
        )
        for u, v in oval(16, 0.597)
      ]
      for t, d in [
        (0, 0.014),
        (0.012, 0.035),
        (0.049, 0.053),
        (0.133, 0.062),
        (0.275, 0.064),
        (0.5, 0.065),
        (0.725, 0.064),
        (0.866, 0.062),
        (0.95, 0.053),
        (0.988, 0.035),
        (1, 0.014),
      ]
    ],
    m['rubber'],
    leaf,
  )
  # Two separate sides of folded webbing, returned around the bottom.
  closed(
    'Release' + k,
    [
      [
        (s * (0.702 - d - 0.0012 * u), y + 0.0021 * v, -0.154 + v * 0.017)
        for u, v in oval(12, 0.39)
      ]
      for y, d in [
        (0.49, 0.012),
        (0.453, 0.015),
        (0.418, 0.023),
        (0.383, 0.048),
        (0.372, 0.059),
        (0.37, 0.066),
        (0.374, 0.07),
        (0.397, 0.061),
        (0.438, 0.036),
        (0.48, 0.019),
      ]
    ],
    m['web'],
    leaf,
  )
