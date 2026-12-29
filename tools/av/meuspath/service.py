"""Rocker and wheel-house returns, service covers and fasteners. B227–235."""

from math import cos, pi, sin

from kit import block, lathe, mount

from .form import boxpath, molded, run, seam, xyz
from .quarters import shape


def fastener(p, m, key, x, y, z):
  lathe(
    'Mylar' + key,
    [xyz((u, v)) for u, v in ((-2, 6), (-2, 19), (0, 21), (4, 19), (4, 4))],
    m['dry'],
    p,
    1,
    xyz((x, y, z)),
    steps=18,
  )
  lathe(
    'HeadBolt' + key,
    [xyz((u, v)) for u, v in ((-6, 0.7), (-6, 7), (-5, 10), (1, 10), (3, 1))],
    m['forged'],
    p,
    1,
    xyz((x, y, z)),
    steps=6,
  )


def panels(parent, m):
  p = mount('ServiceCovers', parent=parent)
  for s, k in ((-1, 'L'), (1, 'R')):
    rows = []
    for z in run(-803, 845, 29):
      x = shape(z)[0] - 49
      rows.append([(s * a, b, z) for a, b in boxpath((x + 686) * 0.5, 135, (x - 686) * 0.5, 22, 7)])
    molded('JackRail' + k, rows, m['dry'], p)
    for j, (x, a, b) in enumerate(((478, -1618, -802), (584, 847, 1639))):
      # Bridge the 35 mm vertical gap to the bottom edge of each liner.
      molded(
        'LowerTub' + k + str(j),
        [
          [(s * u, v, z) for u, v in boxpath((x + 346) / 2, 144, (x - 346) / 2, 29, 7)]
          for z in (a - 12, b + 12)
        ],
        m['blanket'],
        p,
      )
      for i, z in enumerate((a - 9, b + 9)):
        w = shape(z)[0] - 28
        molded(
          'WheelSeal' + k + str(j) + str(i),
          [
            [(s * u, h, t) for u, h in boxpath((w + 355) / 2, 143, (w - 355) / 2, 29, 8)]
            for t in (z - 10, z + 10)
          ],
          m['blanket'],
          p,
        )
    # Return the outboard ends of the splitter to the arch and the back
    # panel to the diffuser squeeze. No moving suspension links here.
    for j, (a, b, x, z, y) in enumerate(
      (
        (-2011, -1618, 407, 786, 137),
        (1640, 1934, 487, 810, 159),
      )
    ):
      molded(
        'LowerCover' + k + str(j),
        [[(s * u, h, t) for u, h in boxpath((x + z) / 2, y, (z - x) / 2, 22, 11)] for t in (a, b)],
        m['dry'],
        p,
      )
    # A pair of folded heat shields and the central service seam.
    rows = []
    for t in run(-1, 1, 18):
      outside = 518 - 47 * t**6
      inside = 99 + 17 * t**6
      rows.append(
        [
          (s * u, h, 168 + t * 252)
          for u, h in boxpath((inside + outside) / 2, 103, (outside - inside) / 2, 5.6, 19, 4)
        ]
      )
    molded('HeatReturn' + k, rows, m['forged'], p)
    for i in range(9):
      x = 133 + i * 42
      seam('Emboss' + k + str(i), [(s * x, 98, 16 + 58 * j) for j in range(6)], 3.3, m['paper'], p)
    seam(
      'FloorJoint' + k,
      [
        (s * a, 105, z)
        for a, z in ((0, 458), (135, 458), (163, 437), (421, 437), (559, 344), (751, 344))
      ],
      3,
      m['channel'],
      p,
    )
    for i, x in enumerate((245, 281)):
      seam(
        'RailEdge' + k + str(i),
        [(s * x, 104, -771), (s * x, 104, -712), (s * x, 104, -349)],
        3.6,
        m['dry'],
        p,
      )
    # The trailing support is isolated from the cooler and the front
    # has the white return panel seen on the lift.
    for i, (x, z, y) in enumerate(
      (
        (262, -1926, 102),
        (193, -1464, 104),
        (318, -844, 105),
        (164, -716, 104),
        (446, -527, 104),
        (627, -244, 104),
        (603, 253, 104),
        (203, 424, 104),
        (518, 681, 104),
        (332, 987, 103),
        (321, 1134, 103),
        (251, 1573, 112),
      )
    ):
      fastener(p, m, k + str(i), s * x, y, z)
    # Tapered brake duct vanes sweep under the leading tray.
    for j in range(2):
      rows = []
      for a in run(0.135, pi * 0.479, 26):
        d = 162 + 35 * j
        rows.append(
          [
            (s * (498 - d * cos(a) + v), h, -718 + d * 1.51 * sin(a))
            for v, h in boxpath(0, 97, 6, 14, 3)
          ]
        )
      molded('BrakeChannel' + k + str(j), rows, m['dry'], p)
  block('ServiceFlap', (0, 0.103, -1.817), (0.827, 0.012, 0.356), m['paper'], p, 0.005)
  for j, x in enumerate((-279, 0, 279)):
    lathe(
      'IntakeBezel' + str(j),
      [xyz((u, v)) for u, v in ((-5, 37), (-6, 46), (0, 49), (10, 28))],
      m['dry'],
      p,
      1,
      xyz((x, 103, -2082)),
      steps=36,
    )
    lathe(
      'IntakeShadow' + str(j),
      [xyz((u, v)) for u, v in ((0, 1), (0, 42), (8, 42), (8, 1))],
      m['throat'],
      p,
      1,
      xyz((x, 101, -2082)),
      steps=36,
    )
