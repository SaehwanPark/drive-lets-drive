"""Fractured rock under raking struts, straight trees with radial boughs."""

from math import sin, cos, tau
from random import Random
from forms import Part


def escarpment(index):
  cliff = Part('Cut' + str(index))
  rng = Random(87 + index)

  def at(z, y, lift):
    return (1.39 + y * 0.37 + lift, y, z)

  n = 15
  rows = []
  for j in range(31):
    row = []
    for i in range(n + 1):
      z = i * 3 / n
      y = -0.75 + 0.265 * j
      if i not in [0, n]:
        z += rng.uniform(-0.07, 0.07)
        y += rng.uniform(-0.10, 0.10)
      u = z + 3 * index + 0.28 * y
      h = (
        (0.14 * sin(u * 4.2 + y * 1.7) + 0.085 * cos(u * 7.8 - y * 0.4) + rng.uniform(-0.087, 0.087))
        if i not in [0, n]
        else 0
      )
      row.append(at(z, y, h))
    rows.append(row)
  for j in range(len(rows) - 1):
    for i in range(n):
      a, b = rows[j][i : i + 2]
      d, c = rows[j + 1][i : i + 2]
      moss = sin(i * 0.44 + j * 0.27) + sin(i * 0.96 - j * 0.38)
      color = (
        (0x4F5936 if j < 8 else 0x778341)
        if moss > 0.96 or j > 26
        else (0x766D61 if (i + j) % 7 else 0x68665F)
      )
      weight = rng.uniform(0.8, 1.08) * (0.66 if j < 6 else 1)
      cliff.face([a, b, d], color, shade=weight)
      cliff.face([d, b, c], color, shade=weight * 0.955)

  # Cast bands follow the batter. Flush cross-ties throw a narrow contact shadow.
  def rib(a, b, s, t):
    def pad(x, w, r):
      z, y = x
      return at(z + s * w, y + t * w, r)

    for i, (w, r, w2, r2, col) in enumerate(
      [
        (-0.16, 0.16, -0.144, -0.277, 0x494F45),
        (-0.144, -0.277, -0.1, -0.316, 0x878174),
        (-0.1, -0.316, 0.1, -0.316, 0xABABA2),
        (0.1, -0.316, 0.136, -0.28, 0xBCB7A4),
        (0.136, -0.28, 0.16, 0.16, 0x616362),
      ]
    ):
      cliff.plate(pad(a, w, r), pad(a, w2, r2), pad(b, w2, r2), pad(b, w, r), col, 0.97 + 0.035 * i)

  for n in range(3):
    lo = 2.32 * n - 0.08
    rib((0, lo), (3, lo), 0, 1)
    for face in [-1, 1]:
      a = 1.5 + face * 1.29
      rib((a, lo), (1.5, lo + 2.32), 0.75, face * 0.51)
    center = at(1.5, lo + 1.99, -0.375)
    x, y, z = center
    cliff.cuboid(center, (0.12, 0.47, 0.48), 0x5E6159)
    cliff.rod(center, (x - 0.146, y, z), 0.13, 0.102, 0x81867B, 8, caps=True)
    for v in [-1, 1]:
      for h in [-1, 1]:
        cliff.rod(
          (x, y + 0.17 * v, z + 0.17 * h),
          (x - 0.11, y + 0.17 * v, z + 0.17 * h),
          0.032,
          0.032,
          0x484B4A,
          6,
          caps=True,
        )
  for i in range(2):
    z = 0.97 + 1.4 * i
    y = 1.51 if i == index else 3.81
    cliff.rod(at(z, y, 0.2), at(z, y, -0.36), 0.11, 0.12, 0x858C8C, 10)
    cliff.rod(at(z, y, -0.356), at(z, y, -0.359), 0.091, 0.094, 0x181F1B, 10, caps=True)
  return cliff


def cedar(index):
  rng = Random(71 + index)
  bole = Part('Trunk' + str(index))
  leaves = Part('Crown' + str(index))

  def p(h):
    return (0.06 * sin(0.59 * h), h, 0.052 * sin(h * 0.74) - 0.012 * h * h / 3)

  for i in range(15):
    lo = i - 1
    a = 0.34 - 0.021 * i
    bole.rod(p(lo), p(lo + 1), a, a - 0.021, 0x764C32, 13, shade=0.75 + 0.23 * i / 15)
  for j in range(16):
    a = 0.13 + tau * j / 16
    b = (0.57 * cos(a), 0.26, 0.57 * sin(a))
    bole.rod(p(1.0 + rng.random()), b, 0.163, 0.104, 0x5B3E31, 7)
    c = (1.18 * cos(a + 0.25), -0.43, 1.13 * sin(a + 0.25))
    bole.rod(b, c, 0.116, 0.044, 0x57422E, 6)
  for k in range(82):
    a = k * 2.398 + index * 1.4
    y = 3.6 + 0.118 * k
    u = k / 82
    w = (1.28 + 3.06 * (1 - u * u)) * rng.uniform(0.8, 1.12)

    def arm(r, j=0):
      q = a + 0.42 * j
      return (cos(q) * r * w, y + r * (1.91 * u - 1.09) + r * r * 0.69 + 0.042 * j, sin(q) * r * w)

    bole.rod(p(y), arm(0.46), 0.071 * (1 - u * 0.74), 0.034, 0x543E2C, 5)
    for j in range(-1, 2):
      end = arm(0.99 - rng.random() * 0.08, j)
      bole.rod(arm(0.46), end, 0.033, 0.007, 0x54422C, 5)
      for t in [0.3, 0.58]:
        for tilt in [-0.49, 0.69]:
          leaves.spray(
            arm(t),
            arm(1.14, j),
            w * (0.48 + 0.27 * rng.random()),
            0xF1FAE9 if j else 0xE2FFD2,
            tilt + rng.uniform(-0.41, 0.41),
            rng.uniform(0.68, 1.32) * (0.56 + 0.65 * u),
          )
  return bole, leaves


def build():
  return [escarpment(0), escarpment(1), *cedar(0), *cedar(1)]
