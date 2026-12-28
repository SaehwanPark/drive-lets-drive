"""Tapering stems with drooping summer branch tips and shaded dead whorls."""

from math import cos, sin, tau
from random import Random

from branch import UP, Branches, vector


def conifer(index):
  rng = Random(484 + index * 871)
  wood = Branches("Wood" + str(index))
  leaves = Branches("Leaf" + str(index))
  first = 0.227 + 0.053 * (index % 4)
  bark = 0x745140 if index % 2 else 0x745D4E
  height = 18.5

  def stem(t):
    return vector((index + t) * 0.83, t * t * 0.48, height * t)

  ts = [-0.059, 0, 0.021] + [i * 0.05 for i in range(1, 21)]
  wood.limb(
    [stem(t) for t in ts],
    [0.27 * (1.48 if t <= 0 else 1.28 if t < 0.03 else 1) * (0.05 + (1 - t) ** 0.87) for t in ts],
    bark,
    11,
    1.07,
    True,
  )
  for j in range(6):
    axis = vector(tau * j / 6, 0.77)
    wood.limb([stem(0.041), axis * 0.54, axis - UP * 0.32], [0.14, 0.161, 0.037], bark, 5, 0.7)
  for j in range(16):
    h = rng.uniform(0.092, first)
    end = stem(h) + vector(j * 2.4, rng.uniform(0.24, 0.8), rng.uniform(-0.51, 0.26))
    wood.limb([stem(h), end], [0.036, 0.011], bark, 5, 0.56)
  for i in range(13):
    height_fraction = i / 13
    t = first + (1.015 - first) * height_fraction
    count = rng.randrange(5, 8)
    phase = rng.uniform(0, tau)
    for j in range(count):
      phi = phase + tau * j / count + rng.uniform(-0.28, 0.27)
      length = (1 - height_fraction) ** 0.68 * (3.02 + 0.32 * sin(0.76 * i))
      length *= rng.uniform(0.67, 1.09)
      slope = rng.uniform(-0.43, 0.19) + height_fraction**3 * 0.58
      pos = stem(t + rng.uniform(-0.014, 0.017))
      elbow = pos + vector(phi + 0.07, length * 0.49, slope * length * 0.55)
      outer = pos + vector(phi, length, (-0.021 + slope) * length)
      upturn = outer + vector(phi - 0.067, length * 0.25, (0.061 + slope * 0.14) * length)
      r = 0.061 * (1 - height_fraction * 0.71)
      wood.limb([pos, elbow, outer, upturn], [r, r * 0.67, 0.014, 0.005], bark, 5, 0.87)
      for k in range(5):
        direction = phi + [0.37, -0.41, 0, 0.72, -0.72][k] + rng.uniform(-0.15, 0.14)
        origin = elbow if k < 2 else outer if k == 2 else pos.lerp(elbow, 0.69)
        reach = length * rng.uniform(0.62, 0.96)
        size = (cos(t) * 0.16 + 0.75) * reach
        lift = reach * (slope * 0.68 + rng.uniform(-0.31, 0.37))
        tip = origin + vector(direction, reach, lift)
        tilt = rng.uniform(-0.84, 0.84)
        value = (0.71 + height_fraction * 0.63) * rng.uniform(0.62, 1.15)
        tint = rng.choice([0xE6F0DF, 0xE7E5BA, 0xE1E8E0, 0xF5FFD7])
        leaves.spray(
          origin,
          tip,
          size,
          tilt,
          8 + rng.randrange(4),
          tint,
          value,
          reach * 0.077,
          rng.uniform(-0.36, 0.36),
        )
  for j in range(6):
    tip = stem(1) + vector(j * tau / 6, 0.23, rng.uniform(0.12, 0.47))
    leaves.spray(stem(0.95), tip, 0.617, 0, 8 + j % 4, 0xF4FDCC, 1, 0.06, 0.016)
  return [wood, leaves]
