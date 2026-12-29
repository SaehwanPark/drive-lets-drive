"""Shield, twin expansion passages and six deeper diffuser fins."""

from math import cos, pi, sin, tau

from kit import lathe, mesh, mount
from meuspath.form import curve, ease, molded, run, seam, xyz

from .surface import sides

BASE = [
  # z, half width and height of the centre tray, upturn
  (-2114, 554, 117, 5),
  (-1800, 529, 107, 2),
  (-1616, 476, 106, 1),
  (-1210, 459, 103, 6),
  (-855, 483, 108, 3),
  (-736, 579, 110, 4),
  (-691, 796, 111, 8),
  (-499, 801, 112, 7),
  (495, 792, 110, 4),
  (763, 756, 109, 6),
  (826, 620, 109, 7),
  (1018, 565, 106, 6),
  (1301, 571, 105, 5),
  (1536, 578, 110, 12),
  (1681, 613, 134, 18),
]


def hardware(name, x, y, z, p, m):
  lathe(
    name,
    [(d / 1000, r / 1000) for d, r in ((-4, 3), (-4, 8.1), (-3, 10), (4, 10), (5, 2))],
    m['gun'],
    p,
    axis=1,
    center=xyz((x, y, z)),
    steps=14,
  )


def tray(p, m):
  seamz = []
  for z in sorted({*run(-2114, 1681, 73), *(a[0] for a in BASE)}):
    x, y, h = curve(BASE, z)
    seamz.append(
      [
        (u * x, y + h * u * u + b, z)
        for u, b in (
          (-1, 3),
          (-0.994, 1),
          (-0.926, 0),
          (-0.455, 0),
          (0.455, 0),
          (0.926, 0),
          (0.994, 1),
          (1, 3),
          (1, 17),
          (0.77, 21),
          (-0.77, 21),
          (-1, 17),
        )
      ]
    )
  molded('FlatBottom', seamz, m['floor'], p)
  for i, z in enumerate((-1804, -1342, -906, -695, -102, 381, 748, 1187, 1426)):
    w, y, h = curve(BASE, z)
    seam(
      'PanelEdge' + str(i),
      [(t * w, y + h * t * t, z) for t in run(-0.958, 0.958, 23)],
      2.4,
      m['gasket'],
      p,
    )
    for s, j in sides():
      x = 0.847 * w * s
      hardware('BaseBolt' + j + str(i), x, y + h * 0.714, z - 21, p, m)
  for i, (z0, z1, width) in enumerate(((-1976, -1574, 367), (-584, 493, 228), (762, 1123, 275))):
    sections = []
    for z in run(z0, z1, 21):
      w, y, h = curve(BASE, z)
      scale = 0.78 + 0.22 * sin(pi * (z - z0) / (z1 - z0)) ** 0.49
      sections.append(
        [
          (t * width * scale, y + d, z)
          for t, d in ((-1, 1), (-0.976, -4), (0.976, -4), (1, 1), (0.974, 9), (-0.974, 9))
        ]
      )
    molded('Cover' + str(i), sections, m['bell'], p)
  # Close the dark engine bay behind the pipes without sealing the exposed can.
  sections = []
  for z in run(1510, 2127, 23):
    a = ease(1510, 1943, z)
    r = 457 + a * 194
    sections.append(
      [
        (q * r, h, z)
        for q, h in ((-1, 267), (-0.973, 232), (0.973, 232), (1, 267), (0.71, 588), (-0.71, 588))
      ]
    )
  molded('Bay', sections, m['deep'], p)


def floor(s, q, z, d=0):
  # q spans the working width between the hot shield and the outer fence.
  w = ease(1291, 2224, z)
  x = (114 + 52 * w) + q * (447 + 69 * w)
  height = 106 + 115 * ease(1480, 2192, z) + w * (5.7 - 9 * q * q)
  return (s * x, height + d, z - 76 * q * q * w)


def tunnels(s, j, p, m):
  sections = []
  for z in run(1252, 2213, 55):
    lower = [floor(s, q, z) for q in run(0, 1, 12)]
    upper = [floor(s, q, z, 19.8) for q in run(1, 0, 12)]
    sections.append([*lower, *upper])
  molded('ExitRamp' + j, sections, m['cf'], p)
  rim = []
  for q in run(0, 1, 46):
    x, y, z = floor(s, q, 2213)
    h = 17 + 9 * ease(0.124, 0, q)
    rim.append(
      [
        (x, y + v, z + d)
        for d, v in ((-69, 10), (-33, -3), (4, -1), (12, 3), (11, h), (-35, h + 5), (-73, 14))
      ]
    )
  molded('DiffuserHem' + j, rim, m['lip'], p)
  # Perforation shadows on the return. The turning vanes have their own
  # double walls and underside fastenings, visible on a low rear approach.
  verts, faces = [], []
  for row in range(2):
    for i in range(46):
      q = 0.037 + 0.0206 * (i + 0.50 * row)
      x, y, z = floor(s, q, 2213)
      r = len(verts)
      for t in run(0, tau, 6)[:-1]:
        verts.append(
          xyz(
            (
              x + 3.85 * cos(t),
              y + 5.28 + row * 8.2 + 3.64 * sin(t),
              z + 14.4 - 1.21 * q * s * cos(t),
            )
          )
        )
      faces.append(tuple(range(r, r + 6)))
  mesh('Perforations' + j, verts, faces, m['deep'], p)
  for i, (q, length) in enumerate(((0.007, 1056), (0.519, 934), (0.996, 771))):
    sections = []
    for t in run(0, 1, 31):
      z = 2207 - (1 - t) * length
      x, y, w = floor(s, q, z)
      height = 17 + 28 * sin(pi * t) ** 0.807 + 131 * ease(0.037, 1, t)
      y0 = max(64, y - height)
      u = (1 - t) * 19
      foot = 3.7 + 1.2 * i
      sections.append(
        [
          (x + s * b, h, w + dz)
          for b, h, dz in (
            (-foot, y + 4, 0),
            (-foot, y0 + 8, -u),
            (-foot + 0.9, y0 + 1, -u),
            (0.4, y0, -u),
            (foot - 0.9, y0 + 2, -u),
            (foot, y0 + 7, -u),
            (foot, y + 4, 0),
          )
        ]
      )
    molded('Strake' + j + str(i), sections, m['resin'], p)
    for mnt in range(3):
      x, y, z = floor(s, q, 2134 - 206 * mnt)
      hardware('Stud' + j + str(i) + str(mnt), x + s * (16 if i < 2 else -16), y - 1, z, p, m)
  # Cover the existing tyre screen's foot and follow the swept rear skirt.
  rings = []
  for t in run(0, 1, 29):
    z = 1668 + 462 * t
    x = 947 - 14 * t - 114 * t**5
    y = 108 + 12 * t + 19 * ease(0.71, 1, t)
    spread = 233 + 39 * t
    rings.append(
      [
        (s * (x - u), y + v, z)
        for u, v in (
          (22, -7),
          (6, -6),
          (-1, 3),
          (-2, 15),
          (2, 23),
          (14, 27),
          (41, 32),
          (87, 24),
          (spread, 54),
          (spread, 0),
        )
      ]
    )
  molded('WakeBlade' + j, rings, m['lip'], p)
  sections = []
  for t in run(0, 1, 33):
    x, y, z = floor(s, 1, 1696 + t * 502)
    sections.append(
      [
        (s * q, h, z)
        for q, h in (
          (abs(x) - 6, y),
          (abs(x), y - 13),
          (744 + 54 * t, 132),
          (841 - t * 23, 132),
          (801 - t * 41, 198),
          (abs(x) - 3, y + 43),
        )
      ]
    )
  molded('CornerDuct' + j, sections, m['floor'], p)


def underbody(waist, m):
  p = mount('RearFloor', parent=waist)
  tray(p, m)
  for s, j in sides():
    tunnels(s, j, p, m)
