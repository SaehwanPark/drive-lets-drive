"""Forged five-fork wheels and removable rear airflow discs."""

from math import cos, pi, sin, tau

from kit import lathe, mesh, mount
from meuspath.form import molded, seam, xyz

from .brakes import brake


def tire(w, spin, s, j, lip, half, m):
  bead = half - 7
  corner = [
    (-bead, lip - 7),
    (-bead - 2, lip),
    (-half, 303),
    (-half, 318),
    (-half + 3, 333),
    (-half + 9, 345),
    (-half + 15, 352),
    (-half + 25, 355),
  ]
  # The slicker outside shoulder is continuous. The inboard band carries
  # two linked water channels and the outer band a narrow third channel.
  profile = [*corner]
  for k, width in [(-0.45, 8.5), (-0.15, 8.7), (0.28, 6.2)]:
    a = k * half
    profile.extend(
      (
        (a - width, 356),
        (a - width * 0.64, 355),
        (a - width * 0.52, 350),
        (a + width * 0.52, 350),
        (a + width * 0.72, 355),
        (a + width, 356),
      )
    )
  profile.extend((-x, y) for x, y in reversed(corner))
  lathe('Tyre_' + j, [(s * x / 1000, y / 1000) for x, y in profile], m['rubber'], spin, steps=112)
  for n, r in enumerate((305, 316)):
    lathe(
      f'EdgeMark{j}{n}',
      [
        (s * (half + x) / 1000, (r + y) / 1000)
        for x, y in ((-0.5, -1), (0.32, -1), (0.44, 0.4), (-0.45, 0.85))
      ],
      m['line'],
      spin,
      steps=112,
    )
  pts, faces = [], []
  for n in range(46):
    a = n * tau / 46
    k = len(pts)
    for x, r, angle in [
      (-half + 9, 345.3, a - 0.012),
      (-half + 15, 352.4, a - 0.006),
      (-half + 25, 355.34, a + 0.014),
      (-half * 0.55, 356.02, a + 0.059),
    ]:
      for off in (0, 0.009):
        pts.append(xyz((s * x, r * cos(angle + off), r * sin(angle + off))))
    for step in (0, 2, 4):
      faces.append((k + step, k + step + 1, k + step + 3, k + step + 2)[::s])
  mesh('Sipes' + j, pts, faces, m['lining'], spin)
  pts, faces = [], []
  for n in range(8):
    for k in range(24 if n % 2 == 0 else 6):
      a = n * tau / 8 + 0.016 * k
      base = len(pts)
      for x, r, t in (
        (half + 0.65, 317, a),
        (half + 0.67, 317, a + 0.007),
        (half - 1.92, 332, a + 0.036),
        (half - 1.9, 332, a + 0.028),
      ):
        pts.append(xyz((s * x, r * cos(t), r * sin(t))))
      faces.append(tuple(range(base, base + 4))[::-s])
  mesh('ShoulderGrain' + j, pts, faces, m['line'], spin)


def wheel(w, root, m):
  j = w['label']
  front = j[0] == 'F'
  s = 1 if j[1] == 'R' else -1
  pivot = mount('Steer_' + j, w['center'], root)
  spin = mount('Spin_' + j, parent=pivot)
  half = w['width'] * 500
  lip = 263 if front else 276
  ax = 25 if front else 14
  tire(w, spin, s, j, lip, half, m)
  brake(ax, spin, pivot, s, front, j, m)
  rim = half - 5

  def turn(name, profile, mat, steps=96, parent=spin):
    return lathe(
      name + j, [(s * x / 1000, r / 1000) for x, r in profile], m[mat], parent, steps=steps
    )

  turn(
    'Tub',
    [
      (-rim, lip),
      (-rim - 1, lip + 3),
      (-rim + 4, lip + 6),
      (-rim + 13, lip + 3),
      (-rim + 14, lip - 2),
      (rim - 18, lip - 2),
      (rim - 4, lip + 5),
      (rim, lip + 4),
      (rim + 1, lip - 5),
      (rim - 6, lip - 8),
      (rim - 24, lip - 10),
      (rim - 29, lip - 21),
      (-rim + 40, lip - 23),
      (-rim + 33, lip - 9),
      (-rim + 2, lip - 8),
    ],
    'alloy',
  )
  turn(
    'Shoulder',
    [(-rim + 23, lip - 12), (-rim + 35, lip - 12), (-rim + 47, lip - 26), (-rim + 41, lip - 27)],
    'gun',
  )
  turn(
    'Chamfer',
    [(rim - 0.8, lip - 3), (rim, lip + 2), (rim + 1, lip + 2), (rim + 1.4, lip - 3)],
    'cnc',
  )
  turn(
    'Hub',
    [
      (ax + 29, 28),
      (ax + 29, 61),
      (ax + 34, 76),
      (ax + 49, 81),
      (ax + 58, 72),
      (ax + 65, 56),
      (ax + 62, 42),
      (ax + 56, 36),
    ],
    'alloy',
  )

  def section(a, x, r, q):
    return s * x, r * cos(a) - q * sin(a), r * sin(a) + q * cos(a)

  # Each fork has a continuous, radiused lip from the bell to the rim.
  # Both branches meet on the centre line through the saddle at 103 mm.
  for i in range(5):
    a = (i + 0.5) * tau / 5
    for hand in (-1, 1):
      rings = []
      for r, x, q, b, d in (
        (46, ax + 61, -0.4, 38, 29),
        (56, ax + 65.2, -0.4, 36, 31),
        (64, ax + 69.4, -0.4, 32, 31),
        (72, ax + 73, -0.4, 26, 31),
        (83, ax + 76, -0.4, 21, 30),
        (94, ax + 78, -0.4, 18.4, 29),
        (101, ax + 79.3, -0.4, 18.4, 28),
        (104, ax + 80, 1.8, 19.2, 27),
        (111, ax + 82, 7.2, 21.4, 26),
        (120, ax + 84, 12.6, 24.4, 26),
        (155, 119 if front else 133, 31.4, 41.8, 25),
        (195, rim - 6 if front else rim - 9, 51.2, 61.8, 25),
        (lip - 39, rim - 4, 67, 79, 29),
        (lip - 25, rim - 3, 73, 88, 26),
        (lip - 14, rim - 3, 74, 96, 20),
      ):
        inside = min(2, max(0.15, q + 0.55))
        line = [
          (x - d, q - 0.3),
          (x - 4, q),
          (x - inside * 0.5, q + inside * 0.5),
          (x, q + inside),
          (x + 0.3, (q + b) * 0.5),
          (x, b - 2),
          (x - 1, b - 0.6),
          (x - 3, b),
          (x - d + 2, b + 1.6),
          (x - d, b),
        ]
        rings.append([section(a, t, r, hand * v) for t, v in line])
      molded('Rib' + j + str(i) + ('A' if hand < 0 else 'B'), rings, m['alloy'], spin)
  turn(
    'Latch',
    [(ax + 60, 23), (ax + 60, 44), (ax + 63, 47), (ax + 72, 45), (ax + 79, 35), (ax + 77, 25)],
    'gun',
    64,
  )
  turn(
    'DriveKey',
    [(ax + 65, 22), (ax + 68, 38), (ax + 79, 39), (ax + 82, 33), (ax + 82, 27), (ax + 76, 22)],
    'gun',
    12,
  )
  turn(
    'Cover', [(ax + 72, 1), (ax + 74, 24), (ax + 82, 27), (ax + 83, 25), (ax + 84, 1)], 'gun', 48
  )
  turn('Seat', [(ax + 81, 21), (ax + 83.8, 22), (ax + 83.5, 23), (ax + 81, 24)], 'cnc', 48)
  turn(
    'Plug',
    [(ax + 82, 0.3), (ax + 83, 19), (ax + 84.4, 20), (ax + 84.8, 17), (ax + 85, 0.3)],
    'dark',
    48,
  )
  turn('KeySeat', [(ax + 79, 32), (ax + 82.4, 33), (ax + 82.8, 34), (ax + 79, 36)], 'cnc', 12)
  # Seat the valve through the actual edge of the rim.
  seam(
    'Valve' + j,
    [(s * (rim - 15), -lip + 4, 0), (s * (rim - 4), -lip + 18, 0)],
    4.8,
    m['gasket'],
    spin,
  )
  if not front:
    disc = mount('Disc' + j, parent=spin)
    turn(
      'AeroDisc',
      [
        (ax + 88, 48),
        (ax + 109, 63),
        (152, 110),
        (rim + 1, 187),
        (rim + 1, 202),
        (rim - 1, 204),
        (rim - 4, 204),
        (rim - 4, 184),
        (148, 109),
        (ax + 103, 64),
        (ax + 84, 49),
      ],
      'resin',
      128,
      disc,
    )
    turn(
      'OuterLock', [(rim - 6, 200), (rim + 1, 202), (rim + 1, 213), (rim - 5, 213)], 'gun', 96, disc
    )
    turn(
      'CentreBead', [(ax + 78, 46), (ax + 90, 46), (ax + 92, 51), (ax + 85, 54)], 'gun', 72, disc
    )
    for i in range(10):
      a = (i + 0.5) * pi / 5
      seam(
        'DiscFix' + j + str(i),
        [section(a, rim - 6, 206, 0), section(a, rim + 1.8, 206, 0)],
        2.8,
        m['cnc'],
        disc,
      )
