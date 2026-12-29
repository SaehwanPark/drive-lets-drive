"""Semi-active damper housings and fixed visual stays. No kinematic inputs."""

from math import cos, sin, sqrt, tau

from kit import lathe, mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .surface import edge, sides


def upright(s, j, front, p, m):
  z = -1210 if front else 1247
  base = 433 if front else 522
  axis = mount('Damper' + j, xyz((s * base, 0, z)), p)

  def tube(name, profile, mat):
    lathe(name + j, [(y / 1000, r / 1000) for y, r in profile], m[mat], axis, axis=1, steps=36)

  tube('Cylinder', [(210, 8), (210, 24), (331, 26), (478, 26), (483, 21), (481, 10)], 'gun')
  tube('Rod', [(398, 1), (391, 14), (715, 14), (715, 2)], 'cnc')
  tube('BottomSeat', [(376, 9), (373, 49), (386, 58), (393, 58), (399, 48), (398, 12)], 'lip')
  tube(
    'TopSeat', [(684, 9), (683, 49), (687, 57), (701, 57), (712, 33), (778, 42), (778, 17)], 'bell'
  )
  seam(
    'GreenSpring' + j,
    [(44 * cos(t), 400 + 276 * t / (7.4 * tau), 44 * sin(t)) for t in run(0, tau * 7.4, 194)],
    7.4,
    m['spring'],
    axis,
  )
  for i, y in enumerate([313, 355]):
    seam(
      'ValvePipe' + j + str(i),
      [(0, y, 6), (-s * 39, y, 5), (-s * 54, y + 9, 8), (-s * 54, 464 - i * 63, 22)],
      10,
      m['gun'],
      axis,
    )
    seam(
      'ValveLine' + j + str(i),
      [(-s * 54, 452 - i * 63, 22), (-s * 75, 500, 27), (-s * 101, 534, 30)],
      5,
      m['gasket'],
      axis,
    )
  for level in (223, 459):
    for side in (-1, 1):
      seam(
        f'Armature{j}{level}_{side}',
        [
          (s * 232, level + 18, z + side * 253),
          (s * 318, level + 14, z + side * 213),
          (s * 449, level + 18, z + side * 117),
          (s * 523, level + 21, z + side * 84),
        ],
        11,
        m['bell'],
        p,
      )
  # The curved back of the liner hides the inside of the opposite well.
  # Set the front wall behind the dampers, inboard of the swept tyre at 35°.
  limit = 371 if front else 449
  rows = []
  for a in run(-1, 1, 42):
    w = 432 * a
    rows.append([(s * limit, y, z + w) for y in (114, 362 + sqrt(max(0, 434**2 - w * w)))])
  skin('InnerWell' + j, rows, m['lining'], p, flip=s < 0)


def lip(s, j, zc, r, sign, end, close, p, m):
  # Meet the upper arch tangent, then descend alongside the swept volume.
  za = zc + sign * (r - 57)
  for _ in range(6):
    height = curve_at_belt(za) - 357
    za = zc + sign * sqrt(r * r - height * height)
  rows = []
  steps = run(0.012, 1, 24)
  for u in steps:
    z = za + (end - za) * u
    x, h = edge(z)
    dz = min(r, abs(z - zc))
    if close:
      bottom = min(h - 1.2, 357 + sqrt(max(0, r * r - dz * dz)))
      if abs(z - zc) > r:
        bottom -= min(217, (abs(z - zc) - r) * 16)
    else:
      bottom = h - 14 * u - 23 * u * u
    t = max(0, min(1, (h - bottom) / 182))
    rows.append(
      [(s * (x - q * t), y, z) for q, y in ((7, bottom), (1, bottom + (h - bottom) * 0.22), (0, h))]
    )
  skin('Brow' + j, rows, m['coat'], p, flip=s * sign < 0)
  seam('RolledEdge' + j, [sub[0] for sub in rows], 3.2, m['floor'], p)
  skin(
    'LipBack' + j,
    [
      [sub[0], (sub[0][0] - s * (31 + u * (61 if close else 94)), sub[0][1] + 9, sub[0][2])]
      for sub, u in zip(rows, steps)
    ],
    m['lining'],
    p,
    flip=sign * s < 0,
  )


def curve_at_belt(z):
  from .surface import STATIONS

  return curve(STATIONS, z)[1]


def vanes(s, j, front, p, m):
  tag = ('Front' if front else 'Back') + j

  def profile(t):
    h = 493 if front else 458
    y = 120 + (h - 120) * t
    z0 = (-809 + 30 * t) if front else (1657 + 12 * t)
    z1 = (-596 - 82 * t) if front else (1872 - 62 * t)
    x = (941 if front else 945) - 37 * t
    return y, z0, z1, x

  rings = []
  for u in [0, 0.022, 0.081, 0.24, 0.44, 0.62, 0.8, 0.944, 0.986, 1]:
    y, a, b, x = profile(u)
    corner = 0 if u <= 0.944 else (u - 0.944) * 171
    rings.append(
      [
        (s * (x + v), y, z)
        for v, z in (
          (-4, a + corner),
          (2, a + corner),
          (5, a + 22),
          (3.5, (a + b) / 2),
          (1, b - 9),
          (-5, b - 2 - corner),
          (-12, b - 3 - corner),
          (-7, (a + b) / 2),
          (-5, a + 14),
        )
      ]
    )
  molded('Guide' + tag, rings, m['lip'], p)
  for i, h in enumerate((0.234, 0.778)):
    y, a, b, x = profile(h)
    z = (a + b) * 0.5
    molded(
      'Web' + tag + str(i),
      [
        [
          (s * xx, yy, zz)
          for yy, zz in ((y - 3, z - 38), (y - 3, z + 28), (y + 3, z + 38), (y + 4, z - 27))
        ]
        for xx in (622, x - 1)
      ],
      m['cf'],
      p,
    )
  z0, z1 = (-779, -728) if front else (1672, 1762)
  walls = []
  for t in run(0, 1, 19):
    x = abs(edge(z1)[0]) - 43 * (1 - t)
    walls.append(
      [
        (s * q, 126 + 419 * t, z)
        for q, z in ((378, z0), (649, z0), (731, z0 + 6), (x - 42, z1), (x, z1))
      ]
    )
  skin('WebWall' + tag, walls, m['lining'], p, flip=s > 0)
  if front:
    skin(
      'ApronFold' + j,
      [
        [(x, y, z), (x - 34 * s, y + 13, z - 6), (s * 612, y + 12, z - 12)]
        for x, y, z in (sideskin_at_end(s, h) for h in run(138, 542, 19))
      ],
      m['coat'],
      p,
      flip=s > 0,
    )


def sideskin_at_end(s, y):
  from .panels import sideskin

  return sideskin(s, y, -728)


def suspension(p, m):
  for s, k in sides():
    for front in (True, False):
      j = ('F' if front else 'R') + k
      upright(s, j, front, p, m)
      vanes(s, k, front, p, m)
    lip(s, 'FrontEntry' + k, -1210, 418, -1, -1640, True, p, m)
    lip(s, 'FrontExit' + k, -1210, 418, 1, -723, False, p, m)
    lip(s, 'RearExit' + k, 1247, 410, 1, 1704, False, p, m)
