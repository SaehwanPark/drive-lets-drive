"""Swept lens set into an elliptical well, clear cap above separate reflectors."""

from math import cos, sin, tau

from kit import material, mount

from .form import boxpath, centre, molded, run, seam, skin, tint
from .quarters import crown, shape


def lens(body, m, s, k):
  holder = mount('OpticalWell' + k, parent=body)

  def point(u, v, h):
    z = -1747 + 179 * v
    x = 686 + 136 * u + 0.06 * (z + 1747)
    p = crown(1, z, 0)[0]
    y = crown(1, z, (p - x) / (p - shape(z)[2]))[1]
    return s * x, y + h, z

  def turning(name, profile, mat, u=0, v=0, w=1, l=1):
    return skin(
      name + k,
      [
        [point(u + r * cos(t) * w, v + r * sin(t) * l, h) for t in run(0, tau, 72)[:-1]]
        for r, h in profile
      ],
      m[mat],
      holder,
      (s < 0) == (profile[0][0] < profile[-1][0]),
      True,
    )

  turning(
    'Socket',
    [
      (0.005, -84),
      (0.48, -81),
      (0.81, -52),
      (0.893, -28),
      (0.878, 3),
      (0.904, 9),
      (0.97, 9),
      (0.994, 6),
      (1.01, -5),
    ],
    'gasket',
  )
  turning(
    'BrightRing',
    [(0.744, -29), (0.819, -6), (0.86, 8), (0.88, 12), (0.909, 11), (0.928, 9)],
    'reflector',
  )
  turning('SilverLip', [(0.936, 9.5), (0.946, 10), (0.958, 10), (0.973, 8)], 'foil')
  turning(
    'Xenon',
    [(0.006, -42), (0.4, -39), (0.57, -23), (0.8, -12), (0.994, -42)],
    'ti',
    0.015,
    0.26,
    0.608,
    0.487,
  )
  turning(
    'Baffle',
    [(0.30, -29), (0.75, -12), (0.862, -7), (0.93, -8), (0.976, -16), (1, -31)],
    'fast',
    0.015,
    0.253,
    0.401,
    0.338,
  )
  turning(
    'Flute',
    [(0.96, -19), (0.978, -13), (1.05, -12), (1.07, -16)],
    'foil',
    0.015,
    0.253,
    0.399,
    0.337,
  )
  centre(
    turning(
      'Head_',
      [(0.016, 1), (0.44, 0), (0.81, -4), (0.94, -7), (0.99, -11)],
      'head',
      0.015,
      0.253,
      0.295,
      0.233,
    )
  )
  turning(
    'Cutoff', [(0.01, 5), (0.4, 4), (0.8, 0.7), (0.996, -3)], 'blue', 0.015, 0.253, 0.269, 0.228
  )
  for i in range(4):
    u = (-1 if i % 2 == 0 else 1) * 0.416
    v = -0.026 if i < 2 else 0.526

    def tile(name, w, h, d, mat, u=u, v=v, i=i):
      molded(
        name + k + str(i),
        [
          [point(u + x, v + y, d + a) for x, y in boxpath(0, 0, w, h, 0.018, 0.012)]
          for a in (-7, 0)
        ],
        m[mat],
        holder,
        0,
        False,
      )

    tile('DRLCradle', 0.085, 0.056, -10, 'gloss')
    tile('DRL', 0.069, 0.034, -7, 'head')
  # Lower reflector in a horizontal bridge, with a separate fluted return.
  for i, (w, h, d, mat) in enumerate(
    ((0.559, 0.234, -16, 'reflector'), (0.493, 0.182, -11, 'fast'), (0.447, 0.119, -8, 'foil'))
  ):
    molded(
      'BasePrism' + k + str(i),
      [
        [point(x, y, d + t) for x, y in boxpath(-0.014, -0.414, w, h, 0.106, 0.089, 6)]
        for t in (-7, 0)
      ],
      m[mat],
      holder,
      0,
      False,
    )
  for j in range(16):
    u = (j - 7.5) * 0.05
    seam(
      'MicroBar' + k + str(j),
      [point(u, t, -6) for t in (-0.51, -0.43, -0.33)],
      1.9,
      m['lens'],
      holder,
      5,
    )
  turning(
    'Meniscus',
    [
      (0.008, 31),
      (0.14, 31),
      (0.26, 30),
      (0.39, 29),
      (0.51, 27),
      (0.68, 22),
      (0.81, 17),
      (0.917, 11),
      (0.955, 8),
    ],
    'shield',
  )
  turning(
    'Jet', [(0.05, 8), (0.7, 7), (0.918, 5), (0.98, -4)], 'gloss', -0.264, -1.031, 0.069, 0.049
  )
  seam(
    'ShutLine' + k,
    [point(-1.01 - 0.36 * t, -0.422 - 0.048 * t, 1.35) for t in run(0, 1, 13)],
    1,
    m['gasket'],
    holder,
    6,
  )


def optics(waist, m):
  m['shield'] = tint(material('ClearPC', 0x5C7891, 0.084, 0.39), 0.235)
  m['blue'] = tint(material('FocalGlass', 0x284569, 0.083, 0.594), 0.68)
  for s, k in ((-1, 'L'), (1, 'R')):
    lens(waist, m, s, k)
