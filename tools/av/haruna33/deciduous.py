"""Open forks, high forest crowns and multi-stemmed smaller trees."""

from math import sin, tau
from random import Random

from branch import UP, Branches, vector


def crown(index, kind):
  rng = Random(5001 + index * 851)
  wood = Branches("Wood" + str(index))
  leaves = Branches("Leaf" + str(index))
  young = kind == "sapling"
  bush = kind == "shrub"
  height = 1.63 if bush else 6.1 if young else 15
  radius = 1.17 if bush else 2.56 if young else 5.16
  bark = [0x867761, 0x5B4F40, 0x817D70, 0x786759, 0x928D7D, 0x665847][index % 6]
  n = 5 if bush else 2 if young else 1
  fine = index % 3 == 1
  shade = 0.83 if bush else 0.72 if young else 1.0
  crown_base = 0.11 if bush else 0.25 if young else 0.4 + 0.037 * (index % 3)
  for k in range(n):
    angle = rng.uniform(0, tau) + k * 2.4
    lean = vector(angle, radius * (0.69 if bush else 0.41 if young else 0.21))
    drift = vector(angle + 1.49, radius * 0.128)

    def stem(t, lean=lean, drift=drift, angle=angle):
      return (
        UP * (t * height)
        + lean * t
        + drift * (sin(t * 5) * 0.43)
        + vector(angle + t * 8, 0.019 * radius * t)
      )

    size = height * (0.012 if bush else 0.011 if young else 0.016)
    knots = [-0.072, 0, 0.022, 0.082, 0.189, crown_base * 0.7, crown_base, 0.61, 0.77, 0.91, 0.994]
    knots = sorted(set(knots))
    path = [stem(u) for u in knots]
    radii = [
      size * (0.081 + 0.92 * (1 - u) ** 0.74) * (1.52 if u <= 0 else 1.24 if u < 0.04 else 1)
      for u in knots
    ]
    wood.limb(path, radii, bark, 5 if bush else 7 if young else 12, value=1, bark=True)
    if not bush:
      for j in range(8):
        phi = tau * j / 8
        root = vector(phi, size * rng.uniform(2.9, 5.1))
        wood.limb(
          [stem(0.045), root * 0.41 + UP * size * 0.19, root - UP * size * 1.65],
          [size * 0.53, size * 0.57, size * 0.11],
          bark,
          5,
          0.68,
        )
    # Upward leaders interrupt radial symmetry and form distinct lobes.
    spread = rng.uniform(0, tau)
    count = 4 if bush else 8 if young else 16 + index % 4
    for j in range(count):
      t = (j + rng.random() * 0.79) / count
      u = crown_base + t * (0.951 - crown_base)
      phi = spread + j * 2.402 + rng.uniform(-0.44, 0.44)
      root = stem(u)
      f = 0.96 - t * 0.56 + sin(t * 4.87) * 0.24
      reach = radius * rng.uniform(0.57, 0.85) * f
      climb = height * min((1.01 - u) * 0.73, rng.uniform(0.069, 0.215))
      mid = root + vector(phi + 0.13, reach * 0.41, climb * 0.29)
      elbow = mid + vector(phi - 0.22, reach * 0.24, climb * 0.51)
      outer = root + vector(phi, reach, climb)
      r = size * rng.uniform(0.25, 0.52) * (1 - 0.54 * t)
      wood.limb(
        [root, mid, elbow, outer], [r, r * 0.78, r * 0.42, r * 0.158], bark, 4 if bush else 6
      )
      # Some inner forks are bare. They still support the mossy skirt.
      if not (young or bush) and j % 4 == 2:
        dead = mid + vector(phi + 1.1, 0.68, -0.26)
        wood.limb(
          [mid, dead, dead + vector(phi + 0.14, 0.37, 0.25)], [0.032, 0.019, 0.003], 0x5B4D3F, 4
        )
      hands = 2 if bush else 3 if young else 4
      for m in range(hands):
        start = [mid, elbow, outer, mid.lerp(elbow, 0.36)][m]
        yaw = phi + [-0.85, 0.72, 0, 1.27][m] + rng.uniform(-0.44, 0.46)
        w = radius * rng.uniform(0.149, 0.301)
        if bush:
          w *= 0.73
        if m == 3:
          w *= 1.21
        p = start + vector(yaw - 0.121, w * 0.55, w * rng.uniform(0.01, 0.52))
        q = p + vector(yaw + 0.214, w * 0.45, w * rng.uniform(0.04, 0.41))
        wood.limb([start, p, q], [r * 0.324, r * 0.18, r * 0.059], bark, 4, 0.95)
        # Fanned, rolled terminal branches, each with a different leaf bed.
        sprays = 2 if bush else 3 if young else 4
        for h in range(sprays):
          origin = p if h % 2 == 0 else q
          beta = yaw + [-1.09, 0.68, 0.321, -0.45][h] + rng.uniform(-0.42, 0.42)
          length = radius * rng.uniform(0.317, 0.54) * (1 - 0.19 * t)
          lift = length * rng.uniform(-0.34, 0.61)
          if h == 2:
            lift += length * 0.51
          end = origin + vector(beta, length, lift)
          tint = rng.choice([0xFFFFE9, 0xE3F1BD, 0xE2E5D4, 0xE2EFCA, 0xFFFFF6])
          value = shade * (0.63 + 0.54 * t) * rng.uniform(0.71, 1.28)
          tile = (4 if fine else 0) + rng.randrange(4)
          tilt = rng.uniform(-1.03, 1.11)
          leaves.spray(
            origin,
            end,
            length * rng.uniform(0.73, 1.08),
            tilt,
            tile,
            tint,
            value,
            length * rng.uniform(-0.13, 0.13),
            rng.uniform(-0.61, 0.58),
          )
  return [wood, leaves]
