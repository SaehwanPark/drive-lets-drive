"""Close paired stainless pipes, ribbed heat shield and undertray around them."""

from math import cos, sin, tau

from kit import block, lathe, material, mount
from meuspath.form import boxpath, molded, run, seam, skin, xyz

from .surface import bevel_rect, sides


def tailpipe(s, j, p, m):
  x = 65 * s

  def draw(name, profile, key, count=52):
    return lathe(
      name + j,
      [(z / 1000, r / 1000) for z, r in profile],
      m[key],
      p,
      axis=2,
      center=xyz((x, 178, 0)),
      steps=count,
    )

  draw(
    'Outlet',
    [
      (1964, 42),
      (2039, 49),
      (2183, 52),
      (2213, 53),
      (2218, 52.2),
      (2220, 51),
      (2220, 49.2),
      (2214, 49),
      (2183, 49),
      (2037, 46),
    ],
    'steel',
  )
  draw(
    'InnerPipe',
    [(2021, 35), (2169, 43.7), (2207, 48.95), (2207, 47.5), (2167, 42.5), (2042, 35.6)],
    'gun',
  )
  draw(
    'Soot',
    [(1995, 0.5), (2035, 43), (2111, 43), (2186, 46.85), (2186, 45.7), (2056, 32), (2053, 0.5)],
    'lining',
  )
  draw('Weld', [(2002, 44), (2004, 48), (2008, 49), (2012, 46), (2012, 44)], 'bronze')
  for i in range(3):
    start = (i / 3) * tau - 1.571
    seam(
      'Crimp' + j + str(i),
      [
        (x + (50 + t * 2.8) * cos(start), 178 + (50 + t * 2.8) * sin(start), 2063 + t * 63)
        for t in run(0, 1, 7)
      ],
      2.7,
      m['inox'],
      p,
    )
  for i in range(3):
    z = 1367 + i * 84
    seam(
      'HotBranch' + j + str(i),
      [
        (s * 228, 293, z),
        (s * (327 + 43 * i), 240, z + 16),
        (s * (363 + 27 * i), 204, z + 116),
        (s * (314 + 9 * i), 193, 1650 + i * 14),
        (s * 147, 192, 1810),
      ],
      21.8,
      m['bronze'],
      p,
      18,
    )
  seam(
    'ExhaustShell' + j,
    [(s * 281, 191, 1693), (s * 213, 190, 1733), (s * 109, 189, 1794), (s * 104, 186, 1846)],
    42,
    m['inox'],
    p,
    20,
  )


def outlets(parent, m):
  m.update(
    steel=material('PolishedRim', 0xC1C2BD, 0.213, 0.837),
    bronze=material('HeatStain', 0x996D4F, 0.439, 0.668),
  )
  p = mount('TwinPipes', parent=parent)
  block('DamperCan', (0, 0.195, 1.884), (0.31, 0.151, 0.219), m['bronze'], p, 0.034)
  block('HotFoil', (0, 0.122, 1.87), (0.287, 0.027, 0.19), m['inox'], p, 0.012)
  for i in range(-5, 6):
    if i:
      block(
        'HeatRib' + str(i), (0.022 * i, 0.106, 1.87), (0.01, 0.017, 0.143), m['steel'], p, 0.004
      )
  for s, j in sides():
    tailpipe(s, j, p, m)
    outer, rolled, inner, seat = [], [], [], []
    for a, b, u, v in bevel_rect(1, 1, 9):
      outer.append((s * (82 + 82 * a), 178 + 76 * b, 2086))
      rolled.append((s * (65 + 62 * u), 178 + 62 * v, 2126))
      inner.append((s * (65 + 55 * u), 178 + 55 * v, 2129))
      seat.append((s * (65 + 50 * u), 178 + 50 * v, 2094))
    skin('Boot' + j, [outer, rolled, inner, seat], m['floor'], p, wrap=True, flip=s < 0)
    molding = []
    for z in run(2080, 2210, 14):
      molding.append(
        [
          (s * x, y, z)
          for x, y in (
            (0, 239),
            (107, 239),
            (121, 236),
            (134, 216),
            (141, 202),
            (144, 137),
            (151, 128),
            (157, 137),
            (159, 253),
            (0, 262),
          )
        ]
      )
    molded('PipeSurround' + j, molding, m['lip'], p)

    lip = [
      [(s * (146 + f), y, z) for f, y in boxpath(0, 188, 3.1, 63, 2.1, 8)]
      for z in run(1774, 2173, 9)
    ]
    molded('Guard' + j, lip, m['gun'], p)
