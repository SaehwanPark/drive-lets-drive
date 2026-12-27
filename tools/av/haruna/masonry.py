"""Blocks and stepped stone, flush drains, a forked deciduous crown."""

from math import cos, sin, tau
from random import Random
from forms import Part


def stonework(phase):
  rng = Random(774 + phase)
  wall = Part('Cut' + str(phase))

  def p(u, v, r=0):
    return (1.32 + 0.215 * v + r, v, u)

  wall.plate(p(0, -0.46, 0.155), p(3, -0.46, 0.155), p(3, 5.85, 0.155), p(0, 5.85, 0.155), 0x2D3029)
  for j in range(11):
    y = -0.34 + 0.554 * j
    n = 3 + (j + phase) % 2
    join = [0] + [(k + rng.uniform(-0.31, 0.31)) * 3 / n for k in range(1, n)] + [3]
    for z, end in zip(join, join[1:]):
      shade = rng.uniform(0.75, 1.16) * (0.52 if j < 2 else 1)
      col = rng.choice([0x928F81, 0x96958C, 0x888A80, 0xA19888, 0x7D8079, 0x838779])
      r = rng.uniform(-0.046, 0.042)
      size = end - z
      shape = [
        (0.014, 0.108),
        (0.13, 0.027),
        (size - 0.068, 0.03),
        (size - 0.015, 0.09),
        (size - 0.015, 0.4),
        (size - 0.073, 0.54),
        (0.064, 0.531),
        (0.017, 0.464),
      ]
      pts = [p(z + u, y + v, r + rng.uniform(-0.024, 0.026)) for u, v in shape]
      ridge = [p(z + u, y + v, 0.178) for u, v in shape]
      center = p(z + size * rng.uniform(0.28, 0.72), y + 0.3, r - 0.032)
      for k in range(8):
        wall.face([pts[k - 1], pts[k], center], col, shade=[shade * 0.91, shade * 0.98, shade])
        wall.plate(pts[k - 1], ridge[k - 1], ridge[k], pts[k], col, shade * 0.58)
      if j % 4 == 1 and size > 0.9:
        u = z + 0.31 * size
        wall.rod(p(u, y + 0.28, 0.05), p(u, y + 0.28, -0.134), 0.083, 0.074, 0x444539, 10)
        wall.rod(p(u, y + 0.28, -0.134), p(u, y + 0.28, -0.136), 0.058, 0.062, 0x171D19, 12, caps=True)
      if rng.random() < 0.45:
        for k in range(5):
          u = z + rng.uniform(0.06, size - 0.13)
          wall.rod(
            p(u, y + 0.55, 0.03),
            p(u + 0.04, y + 0.5, r - 0.117),
            0.061,
            0.036,
            rng.choice([0x495633, 0x5A6935, 0x637432]),
            5,
          )
  wall.cuboid((2.69, 5.805, 1.5), (0.69, 0.29, 3), 0x838176)
  for j in range(5):
    a = 5.95 + 0.27 * j
    wall.plate(
      p(0, a, -0.09), p(3, a, -0.09), p(3, a + 0.31, -0.09), p(0, a + 0.31, -0.09), 0x717339, 1 - j * 0.085
    )
  return wall


def maple(seed):
  rng = Random(2097 + seed)
  bark = Part('Trunk' + str(seed))
  leaf = Part('Crown' + str(seed))
  tint = 0x685345
  lean = rng.uniform(-0.4, 0.2)

  def trunk(y):
    return (lean * y * 0.28 + 0.12 * sin(1.3 * y), y, 0.078 * y)

  for j in range(13):
    a = tau * j / 13

    def base(r, h):
      return (cos(a) * r, h, sin(a) * r)

    bark.rod(base(0.12, 0.8), base(0.68, 0.11), 0.144, 0.121, tint, 6)
    bark.rod(base(0.68, 0.11), base(rng.uniform(0.86, 1.25), -0.35), 0.121, 0.044, 0x524438, 6)
  for j in range(9):
    bark.rod(trunk(j - 1), trunk(j), 0.357 - j * 0.029, 0.337 - j * 0.029, tint, 10)
  for i in range(18):
    slope = i / 18
    a = i * 2.4 + rng.uniform(-0.31, 0.31)
    y = 3.75 + 4.0 * slope
    x, _, z = trunk(y)

    def reach(t, angle=a):
      r = t * (4.15 - slope * 1.6)
      return (x + r * cos(angle), y + 2.35 * t + 0.45 * sin(t * 3.9), z + r * sin(angle))

    foot = reach(0.36)
    bark.rod(trunk(y), foot, 0.126 - 0.083 * slope, 0.065 - 0.045 * slope, tint)
    for j in range(-1, 2):
      angle = a + j * 0.4
      end = reach(rng.uniform(0.71, 1.01), angle)
      bark.rod(foot, end, 0.061 - 0.031 * slope, 0.018, tint, 5)
      for k in range(8):
        q = angle + k * 2.391
        stretch = 1.08 + 0.92 * rng.random()

        def shoot(t):
          return (
            end[0] + t * stretch * cos(q),
            end[1] + t * rng.uniform(-0.34, 1.66),
            end[2] + t * stretch * sin(q),
          )

        b = shoot(0.95)
        for tilt in [-0.61, 0.81]:
          leaf.spray(
            shoot(-0.48),
            b,
            rng.uniform(1.85, 2.92),
            0xFFF1CF if k % 3 else 0xFFE7A7,
            tilt + rng.uniform(-0.35, 0.35),
            rng.uniform(0.8, 1.21) * (0.61 + 0.7 * slope),
          )
  return bark, leaf


def build():
  return [stonework(0), stonework(1), *maple(0), *maple(1)]
