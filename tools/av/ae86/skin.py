"""Carry all surface normals across the belt, stretch the cabin on top."""

from math import exp
from kit import rail, sheet
from surface import steps, curve, well, arc

height = curve(
  [
    (-2.005, 0.626),
    (-1.628, 0.686),
    (-1.34, 0.735),
    (-0.754, 0.799),
    (-0.566, 0.949),
    (-0.102, 1.269),
    (0.044, 1.315),
    (0.289, 1.335),
    (0.719, 1.332),
    (0.859, 1.302),
    (1.458, 1.047),
    (1.751, 0.914),
    (1.92, 0.867),
    (2.034, 0.818),
  ]
)
ax = (-1.2, 1.2)


def belt(z):
  return min(0.793 + 0.019 * z, height(z)[0] - 0.022)


def breadth(y, z):
  a = min(abs(z - t) for t in ax)
  shoulder = 0.785 + 0.0275 * exp(-((a / 0.478) ** 6)) - 0.041 * max(0, (abs(z) - 1.511) / 0.54) ** 1.66
  return (
    shoulder
    - 0.362 * max(0, y - belt(z))
    - 0.178 * max(0, 0.497 - y) ** 1.5
    - 0.005 * exp(-(((y - 0.587) / 0.043) ** 2))
  )


def build(p, m):
  for s, t in [(-1, 'L'), (1, 'R')]:

    def point(y, z, d=0):
      return s * (breadth(y, z) + d), y, z

    sheet(
      'Flank' + t,
      [
        [point(y, z) for y in steps(28, well(z, ax, 0.357, 0.183, 0.2946), belt(z))]
        for z in steps(425, -2.005, 2.034)
      ],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, a in enumerate(ax):
      arc(a, s, 0.357, 0.2946, breadth, m['liner'], p, t + str(i))
    for j, (lo, hi, c) in enumerate(
      [
        (-2.005, -0.66, 'coat'),
        (-0.66, 0.483, 'glass'),
        (0.483, 0.603, 'seal'),
        (0.603, 1.582, 'glass'),
        (1.582, 2.034, 'coat'),
      ]
    ):
      sheet(
        'Cab' + t + str(j),
        [[point(y, z) for y in steps(8, belt(z), height(z)[0] - 0.012)] for z in steps(57, lo, hi)],
        m[c],
        p,
        flip=s < 0,
      )
    rail(
      'Drip' + t, [point(height(z)[0] - 0.014, z) for z in steps(117, -0.751, 1.801)], 0.019, m['coat'], p
    )
    rail('Weatherstrip' + t, [point(belt(z), z) for z in steps(72, -0.656, 1.586)], 0.011, m['seal'], p)
    for n, z in enumerate([-0.676, 0.563]):
      rail('Gap' + t + str(n), [point(y, z) for y in steps(26, 0.191, belt(z))], 0.003, m['seal'], p)
    rail('Pull' + t, [point(0.712, z, 0.005) for z in steps(11, 0.299, 0.453)], 0.021, m['trim'], p)
    for j, (a, b) in enumerate([(-1.969, -1.494), (-0.906, 0.906), (1.495, 1.948)]):
      sheet(
        'Strip' + t + str(j),
        [[point(y, z, 0.004) for y in [0.529, 0.544, 0.562]] for z in steps(72, a, b)],
        m['seal'],
        p,
        flip=s < 0,
      )
  for i, (a, b, c) in enumerate(
    [
      (-1.628, -0.756, 'coat'),
      (-0.756, -0.083, 'glass'),
      (-0.083, 0.887, 'coat'),
      (0.887, 1.794, 'glass'),
      (1.794, 2.034, 'coat'),
    ]
  ):
    sheet(
      'Spine' + str(i),
      [
        [(u * breadth(height(z)[0] - 0.012, z), height(z)[0] - 0.012 * u * u, z) for u in steps(35, 1, -1)]
        for z in steps(53, a, b)
      ],
      m[c],
      p,
    )
