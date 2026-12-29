"""A common shoulder datum for this shell's separate closures and wings."""

from math import sqrt

from profiles import clamp, smooth, stations

# Z, max half breadth, shoulder crown height and lower return.
line = stations(
  [
    (-2.044, 0.794, 0.529, 0.168),
    (-1.968, 0.828, 0.578, 0.168),
    (-1.822, 0.855, 0.639, 0.17),
    (-1.614, 0.875, 0.709, 0.173),
    (-1.315, 0.888, 0.766, 0.175),
    (-1.076, 0.886, 0.781, 0.176),
    (-0.92, 0.877, 0.775, 0.174),
    (-0.80, 0.871, 0.77, 0.176),
    (-0.57, 0.855, 0.768, 0.175),
    (-0.15, 0.851, 0.779, 0.177),
    (0.281, 0.863, 0.799, 0.178),
    (0.562, 0.886, 0.818, 0.18),
    (0.793, 0.895, 0.828, 0.182),
    (1.1, 0.903, 0.845, 0.183),
    (1.265, 0.9031, 0.852, 0.183),
    (1.519, 0.9, 0.856, 0.183),
    (1.711, 0.889, 0.872, 0.213),
    (1.88, 0.869, 0.888, 0.251),
    (2.042, 0.839, 0.892, 0.292),
  ]
)
FRONT = -2.044
BACK = 2.042


def edge(z):
  x, h, _ = line(z)
  return x - 0.085, h


def chute(z):
  u = clamp((z + 0.705) / 1.453)
  return 0.372 + 0.016 * u, 0.652 + 0.034 * u


def sink(y, z):
  lo, hi = chute(z)
  # A concave channel is formed in the door skin. It runs increasingly
  # deep toward the separate duct in the fixed quarter behind the hinge.
  u = clamp((z + 0.712) / 1.295)
  t = (y - lo) / (hi - lo)
  ramp = smooth(t / 0.149) * smooth((1 - t) / 0.094)
  return (0.027 * u + 0.086 * u * u) * ramp * (1 - 0.09 * smooth(t)) * smooth((0.782 - z) / 0.167)


def port(s, y, z, free=False):
  x, h, _ = line(z)
  t = clamp((y - (h - 0.137)) / 0.137)
  radius = 0.085 * (1 - sqrt(max(0, 1 - t * t)))
  base = 0.041 * smooth((0.59 - y) / 0.417)
  peak = 0.005 * smooth((0.306 - y) / 0.047)
  inward = 0 if free else sink(y, z)
  return (s * (x - radius - base + peak - inward), y, z)


def seam(y, front):
  if front:
    return -0.806 + 0.038 * smooth((0.76 - y) / 0.55)
  return (
    0.558 - 0.067 * smooth((0.79 - y) / 0.445) - 0.162 * (1 - clamp((y - 0.219) / 0.253)) ** 2.7
  )


def belt(s, z):
  x, h = edge(z)
  return s * x, h, z
