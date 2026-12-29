"""Door mirrors pivot with the two door frames. Keep the centre glass flat."""

from kit import block, rail, sheet
from profiles import closed, oval, samples

from .glass import screen
from .side import HINGE


def door_mirror(frame, m, s, key):
  def shape(u, v, d=0):
    x = 0.987 + 0.097 * u - 0.004 * v
    y = 1.039 + v * (0.061 - 0.004 * u) - 0.003 * u
    # Left hand driver. The far-side glass needs more toe-in.
    z = (
      -0.537 + (0.297 if s < 0 else 0.546) * (x - 0.987) - (0.117 if s < 0 else 0.054) * (y - 1.039)
    )
    z -= ((x - 0.987) ** 2 + (y - 1.039) ** 2) / (2 * 1.235)
    return s * x, y, z - d

  def pane(a, b):
    x, y, z = shape(a * (1 - 0.161 * b**8), b * (1 - 0.199 * a**8))
    return x - s * 0.867, y - 0.628, z - HINGE

  sheet(
    'Mirror' + key,
    [[pane(a, b) for a in samples(-1, 1, 25)] for b in samples(-1, 1, 14)],
    m['silver'],
    frame.parent,
    flip=s < 0,
  )
  closed(
    'ArmDoor' + key,
    [
      [(s * (x + w * a), y, z + d * b) for a, b in oval(18, 0.665)]
      for x, y, z, w, d in [
        (0.849, 0.833, -0.571, 0.031, 0.036),
        (0.867, 0.857, -0.569, 0.032, 0.069),
        (0.884, 0.893, -0.576, 0.028, 0.071),
        (0.92, 0.959, -0.589, 0.041, 0.051),
        (0.951, 0.98, -0.593, 0.055, 0.05),
      ]
    ],
    m['rubber'],
    frame,
  )
  outline = oval(34, 0.501)

  def ring(r, d):
    return [shape(u * r, v * r, d) for u, v in outline]

  closed(
    'MirrorBacking' + key,
    [
      ring(r, d)
      for r, d in [
        (1.088, 0.003),
        (1.182, 0.012),
        (1.2, 0.037),
        (1.088, 0.072),
        (0.82, 0.098),
        (0.4, 0.118),
      ]
    ],
    m['seal'],
    frame,
  )
  rr = ring(1.054, -0.001)
  rail('MirrorSeal' + key, rr + [rr[0]], 0.005, m['gasket'], frame)
  cover = [
    (1.125, 0.007),
    (1.213, 0.017),
    (1.239, 0.037),
    (1.218, 0.066),
    (1.138, 0.088),
    (0.969, 0.116),
    (0.768, 0.134),
    (0.519, 0.141),
    (0.202, 0.147),
  ]
  half = oval(44, 0.625)[:23]
  closed(
    'MirrorCap' + key,
    [
      [shape(r * u, r * (1.055 * v - 0.129 * u), d) for u, v in half]
      + [
        shape(r * u, r * v, d)
        for u, v in [
          (-0.987, -0.226),
          (-0.916, -0.286),
          (0.848, -0.284),
          (0.956, -0.264),
          (0.997, -0.212),
        ]
      ]
      for r, d in cover
    ],
    m['coat'],
    frame,
  )
  for i, v in enumerate((-0.221, -0.153, -0.083)):
    rail(
      'MirrorRepeater' + key + str(i),
      [shape(r * 0.994, v * r, d + 0.002) for r, d in cover[1:-1]],
      0.0039,
      m['signal' if i == 1 else 'foil'],
      frame,
      steps=8,
    )


def centre(cabin, trim, m, origin):
  def shape(u, v, d=0):
    return -0.021 + 0.119 * u - 0.008 * v, 1.347 + 0.032 * v, -0.174 + 0.045 * u - 0.0014 * v - d

  def surface(t, u):
    x, y, z = shape(t * (1 - 0.06 * u**10), u * (1 - 0.172 * t**12))
    return x - origin[0], y - origin[1], z - origin[2]

  sheet(
    'MirrorCentre',
    [[surface(a, b) for a in samples(-1, 1, 28)] for b in samples(-1, 1, 12)],
    m['silver'],
    cabin,
  )
  closed(
    'MirrorCase',
    [
      [shape(u * r, v * r, d) for u, v in oval(24, 0.326)]
      for r, d in [(1.059, 0.002), (1.105, 0.006), (1.097, 0.019), (0.99, 0.031), (0.375, 0.034)]
    ],
    m['seal'],
    trim,
  )
  x, y, z = screen(True, 0, 0.903)
  at = (x, y - 0.014, z + 0.007)
  rail('MirrorJoint', [at, (0, 1.38, -0.176), (-0.02, 1.362, -0.199)], 0.011, m['seal'], trim)
  block('MirrorFoot', at, (0.046, 0.039, 0.015), m['gloss'], trim, 0.007, (0.83, 0, 0))
  block('MirrorTab', (-0.017, 1.318, -0.171), (0.042, 0.016, 0.02), m['seal'], trim, 0.005)
  # Roof light console and visors beside the brow, forward of the driver's eye.
  block(
    'CeilingPod', (0, 1.454, -0.016), (0.164, 0.035, 0.14), m['trim'], trim, 0.013, (-0.129, 0, 0)
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    block(
      'Dome' + key,
      (0.041 * s, 1.437, -0.018),
      (0.055, 0.011, 0.076),
      m['reflector'],
      trim,
      0.004,
      (-0.124, 0, 0),
    )
    block(
      'Visor' + key,
      (0.371 * s, 1.451, -0.05),
      (0.382, 0.015, 0.089),
      m['seal'],
      trim,
      0.006,
      (-0.301, 0, -0.041 * s),
    )
