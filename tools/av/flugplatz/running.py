"""Axle bays within the closed floor. Hard points and castings are estimates."""

from kit import lathe, mount
from meuspath.form import molded, seam, xyz

from .form import billet, pair


def link(label, root, p, q, h, m):
  a, b = 1 if p[0] > 0 else -1, q[2] - p[2]
  contour = [
    (-21, -3),
    (-15, -h),
    (1, -h * 0.93),
    (27, -3),
    (31, 0),
    (20, h * 0.63),
    (-13, h),
    (-21, 3),
  ]

  def cut(t, s):
    x1, y1, z1 = p
    dx, dy = q[0] - x1, q[1] - y1
    return [
      (x1 + dx * t - a * b * s * z / 452, y1 + dy * t + s * y, z1 + b * t + s * z)
      for z, y in contour
    ]

  molded(
    'Wishbone' + label,
    [cut(t, c) for t, c in [(0, 0.96), (0.24, 1.18), (0.87, 0.78), (1, 0.68)]],
    m['carbon'],
    root,
    1.1,
  )


def running(body, m):
  for f, z in [('F', -1385), ('R', 1465)]:
    axle = mount('Drive' + f, xyz((0, 0, z)), body)
    # Transverse motor, integral reduction housing and twin output boots.
    lathe(
      'Motor' + f,
      [
        (-0.293, 0.135),
        (-0.292, 0.159),
        (-0.211, 0.161),
        (0.159, 0.161),
        (0.18, 0.146),
        (0.18, 0.053),
        (-0.293, 0.053),
      ],
      m['hub'],
      axle,
      center=(0, 0.302, 0),
      steps=28,
    )
    billet('Reduction' + f, (239, 296, 0), (205, 302, 319), m['mg'], axle, 32)
    for i in range(9):
      x = 171 + i * 18
      billet('GearRib' + f + str(i), (x, 430, 0), (5, 52, 241), m['hub'], axle, 1.5)
    seam(
      'Power' + f,
      [(-170, 412, 57), (-185, 449, 94), (-220, 463, 161), (-252, 418, 263), (-255, 304, 434)],
      13,
      m['hv'],
      axle,
    )
    for s, k in pair():
      key = f + k
      lathe(
        'Halfshaft' + key,
        [
          (s * x * 0.001, r * 0.001)
          for x, r in [
            (272, 33),
            (314, 57),
            (355, 57),
            (426, 44),
            (457, 19),
            (717, 19),
            (757, 37),
            (799, 45),
            (855, 36),
            (855, 8),
            (272, 8),
          ]
        ],
        m['dark'],
        axle,
        center=(0, 0.36, 0),
        steps=24,
      )
      for j in range(4):
        x = 733 + j * 16
        lathe(
          'Boot' + key + str(j),
          [
            (s * u * 0.001, r * 0.001)
            for u, r in [(x, 24), (x + 1, 37 + 4 * j), (x + 6, 38 + 4 * j), (x + 9, 26 + j * 2)]
          ],
          m['seal'],
          axle,
          center=(0, 0.36, 0),
          steps=20,
        )
      billet('Web' + key, (s * 369, 296, 0), (184, 312, 370), m['hub'], axle, 25)
      for i in range(4):
        billet(
          'Ear' + key + str(i), (s * 392, 296, -143 + 95 * i), (167, 337, 11), m['floor'], axle, 4
        )
      billet('Carrier' + key, (s * 813, 355, 0), (52, 258, 51), m['hub'], axle, 11)
      for u, y in [('Low', 257 if f == 'F' else 221), ('High', 408)]:
        # The front inner pivots converge to leave room inside the rim
        # at both extremes of yaw and bump. The rear axle does not steer.
        reach = (154 if u == 'High' else 137) if f == 'F' else (248 if u == 'High' else 271)
        for j, t in enumerate([-1, 1]):
          p = (s * 425, y + 19, t * reach)
          q = (s * 812, y, t * 7)
          tag = key + u + str(j)
          link(tag, axle, p, q, 13, m)
          billet('Bush' + tag, p, (84, 43, 51), m['hub'], axle, 11)
        billet('Ball' + key + u, (s * 817, y, 0), (46, 48, 48), m['mg'], axle, 16)
      seam(
        'Pushrod' + key,
        [(s * 794, 258 if f == 'F' else 228, 6), (s * 625, 327, 54), (s * 431, 434, 111)],
        13,
        m['hub'],
        axle,
      )
      billet('Lever' + key, (s * 442, 427, 111), (51, 27, 84), m['gold'], axle, 6)
      seam(
        'TieRod' + key,
        [(s * 437, 285, -135), (s * 750, 299, -64), (s * 818, 308, -17)],
        9,
        m['mg'],
        axle,
      )
      billet('TorqueBox' + key, (s * 474, 249, 0), (120, 333, 572), m['floor'], axle, 28)
