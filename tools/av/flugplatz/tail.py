"""Rear clamshell and return, open cooling exits and the stepped diffuser."""

from math import cos, pi

from kit import lathe, material
from meuspath.form import centre, ease, molded, run, seam, skin, xyz

from .form import billet, pair, print_on
from .stations import outline, steps, trace, world_z


def cheek(s, z, t):
  _, _, top, w, _, _ = outline(z)
  low = 91 + 145 * ease(1778, 2222, z)
  return (
    s * (w - 8 * t - 11 * t**4),
    top + (low - top) * t,
    world_z(w, z) - 23 * t * ease(1972, 1853, z),
  )


def skin_end(s, k, root, m):
  zs = [z for z in steps() if z >= 1853]
  skin(
    'Haunch' + k,
    [[cheek(s, z, t) for t in run(0, 1, 20)] for z in zs],
    m['graphite'],
    root,
    both=True,
  )
  seam('CoverSplit' + k, [cheek(s, z, 0) for z in zs], 2.6, m['gloss'], root)
  skin(
    'TailUnder' + k,
    [
      [
        cheek(s, z, 1),
        (s * 869, cheek(s, z, 1)[1] - 4, z - 32),
        (s * 743, 144, z - 24),
        (s * 619, 128, z - 22),
      ]
      for z in zs
    ],
    m['floor'],
    root,
    both=True,
  )
  # Inner vertical return to the edge of the free central throat.
  side = []
  for t in run(0, 1, 15):
    x, y, z = cheek(s, 2160, t)
    side.append(
      [
        (x, y, z),
        (x - 7 * s, y, z + 6),
        (x - 21 * s, y, z + 10),
        (s * 841, y + 5, 2106),
        (s * 807, y + 4, 2101),
        (s * 796, y, 2088),
        (s * 773, y, 2016),
        (s * 762, y, 1875),
      ]
    )
  skin('Ear' + k, side, m['carbon'], root, both=True)
  # The corner folds up and forwards from the keel to the wheel side.
  cuff = []
  for q in run(0, 1, 18):
    y = side[-1][0][1] + 4 * q
    x = side[-1][0][0] * (1 - q) + s * 807 * q
    z = side[-1][0][2] * (1 - q) + 2101 * q
    cuff.append(
      [(x, y, z), (x, y - 6, z - 10), (x, y - 8, z - 63), (x, 170, z - 157), (x, 127, z - 249)]
    )
  skin('TurnUnder' + k, cuff, m['floor'], root, both=True)
  bank = []
  for x in run(0, 992, 80):
    u, h, z = trace(s, x, 2160)
    bottom = 414 - 156 * ease(220, 94, x) - 13 * ease(554, 710, x) + 27 * ease(724, 896, x)
    bank.append(
      [
        (u, h, z),
        (u, h - 6, z + 5),
        (u, h - 12, z + 7),
        (u, bottom + 3, z + 3),
        (u, bottom, z - 11),
        (u, bottom, z - 61),
        (u, bottom + 3, z - 156),
        (u, bottom - 32, z - 270 + 68 * ease(622, 758, x)),
      ]
    )
  skin('Roll' + k, bank, m['carbon'], root, both=True)
  seam('Rollover' + k, [row[4] for row in bank], 3, m['hub'], root)
  seam('Underseal' + k, [row[3] for row in bank], 3.7, m['floor'], root)
  # Outboard marker at the split and a narrow rear-facing bar. The white
  # and amber inners are the ID-X road-light contract.
  p = []
  for j in run(0, 1, 33):
    x = 533 + j * 408
    z = world_z(x, 2160) + 9
    p.append((s * x, 431 + 3 * cos(j * pi), z))
  seam('Smoked' + k, p, 17, m['lacquer'], root)
  centre(seam('Brake_' + k, [(x, y, z + 11) for x, y, z in p], 10, m['stop'], root))
  seam('Guide' + k, [(x, y + 10, z + 8) for x, y, z in p], 5, m['run'], root)
  lamp = []
  for i in run(0, 1, 22):
    x, y, z = cheek(s, 2160 - 214 * i, 0.097)
    lamp.append([(x + 4 * s, y + d * (1 - i**2.76 * 0.94), z) for d in [-13, 1, 12]])
  skin('TailRibbon' + k, lamp, m['run'], root, both=True)
  for i, (x1, x2, mat, n) in enumerate(
    [(854, 959, 'signal', 'Signal_R'), (818, 878, 'reverse', 'Reverse_')]
  ):
    y = 378 - i * 34
    strip = [(s * x, y, 2112 - 12 * ease(867, 973, x)) for x in run(x1, x2, 11)]
    seam('Socket' + k + str(i), strip, 12, m['gloss'], root)
    centre(seam(n + k, [(x, y, z + 7) for x, y, z in strip], 7, m[mat], root))

  def end_script(a, b):
    x, y, z = cheek(s, 2040 - s * a, 0.323 - 0.004 * b)
    return x + s * 3, y, z

  print_on('Flag' + k, 'EV', end_script, 54, m['stripe'], root, 0.19, 0.21)


def diffuser(root, m):
  for s, k in pair():
    # A recessed cooling matrix stands behind the shadow line. The
    # external vanes keep the passage below open on either side.
    billet('Fins' + k, (s * 432, 274, 1886), (786, 311, 27), m['void'], root, 9)
    for j in range(26):
      x = s * (36 + 29 * j)
      seam('Rib' + k + str(j), [(x, 171, 1905), (x, 375, 1906)], 2.7, m['hub'], root, 5)
    for j in range(8):
      seam(
        'Row' + k + str(j),
        [(s * 21, 175 + j * 28, 1909), (s * 766, 175 + j * 28, 1909)],
        1.6,
        m['graphite'],
        root,
        5,
      )
    floor = []
    for x in run(0, 788, 22):
      lift = 53 * ease(611, 768, x)
      z = 2142 - 28 * ease(680, 792, x)
      floor.append(
        [
          (s * x, y + lift, t)
          for y, t in [
            (167, 1859),
            (168, 1918),
            (172, 2068),
            (173, z - 8),
            (170, z),
            (151, z - 3),
            (147, 2027),
            (128, 1866),
          ]
        ]
      )
    molded('Ramp' + k, floor, m['floor'], root)
    seam('Kick' + k, [row[4] for row in floor], 3, m['mg'], root)
    skin(
      'InnerCuff' + k,
      [
        [(s * 762, 412, 1875), (s * 771, 278, 1888), (s * 772, 186, 1886)],
        [(s * 773, 411, 2016), (s * 782, 258, 2021), (s * 782, 207, 2026)],
        [(s * 796, 405, 2088), (s * 802, 252, 2102), (s * 780, 211, 2114)],
      ],
      m['floor'],
      root,
      both=True,
    )
    for j, x in enumerate([253, 481, 699]):
      dy = 49 * ease(609, 762, x)
      rings = []
      for z, h in [(1901, 363), (1923, 343), (2086, 214), (2134 - 29 * ease(680, 788, x), 180)]:
        r = x + (z - 1901) * 0.045
        rings.append(
          [
            (s * u, y, z)
            for u, y in [(r - 4.1, 160 + dy), (r + 4.1, 160 + dy), (r + 3, h + dy), (r - 3, h + dy)]
          ]
        )
      molded('Strake' + k + str(j), rings, m['carbon'], root, 1)
    for j, x in enumerate([359, 626]):
      lathe(
        'Latch' + k + str(j),
        [(1.913, 0.008), (2.002, 0.012), (2.012, 0.007), (2.017, 0.003), (1.916, 0.003)],
        m['mg'],
        root,
        2,
        xyz((s * x, 284, 0)),
        steps=12,
      )
      seam(
        'PinEye' + k + str(j),
        [(s * x, 284, 2016), (s * x, 268, 2029), (s * x, 245, 2015)],
        3,
        m['rimedge'],
        root,
      )


def rear(root, m):
  for s, k in pair():
    skin_end(s, k, root, m)
  diffuser(root, m)
  billet('CentreTray', (0, 201, 2113), (323, 142, 60), m['floor'], root, 10)
  billet('Registration', (0, 203, 2144), (288, 111, 6), m['disc'], root, 2)
  billet('TellTale', (0, 320, 2167), (41, 52, 17), m['seal'], root, 6)
  glow = material('SafeLamp', 0x63DEAA, 0.264, 0.202, 0x33EF78)
  for i in range(3):
    for j in range(3):
      lathe(
        'Ready' + str(i) + str(j),
        [(2.174, 0.0035), (2.18, 0.0035), (2.182, 0.002), (2.173, 0.0006)],
        glow,
        root,
        2,
        xyz((9 * i - 9, 313 + 9 * j, 0)),
        steps=9,
      )
