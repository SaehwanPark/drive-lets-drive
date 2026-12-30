"""A curled leading lamina, the moving throat floor and fixed dive planes."""

from flugplatz.form import billet, pair, ribs
from kit import mount
from meuspath.form import curve, molded, run, seam, skin, xyz

# x, z of leading lip, y at upper edge, panel thickness.
EDGE = [
  (0, -2539, 83, 18),
  (249, -2538, 82, 19),
  (398, -2536, 76, 22),
  (471, -2533, 63, 22),
  (538, -2521, 57, 21),
  (665, -2495, 56, 19),
  (786, -2461, 62, 18),
  (864, -2429, 68, 17),
  (908, -2381, 79, 14),
  (925, -2310, 94, 12),
]


def section(x, back):
  z, y, h = curve(EDGE, abs(x))
  return [
    (x, y - 4, z),
    (x, y - 1, z + 5),
    (x, y, z + 18),
    (x, y + 0.7, back - 19),
    (x, y - 2, back),
    (x, y - h + 3, back),
    (x, y - h, back - 19),
    (x, y - h, z + 15),
    (x, y - h * 0.7, z + 1.9),
  ]


def plane(parent, m):
  hinge = mount('DiffuserPivot', xyz((0, 73, -2295)), parent)
  line = [
    (-11, 0),
    (-8, 6),
    (11, 10),
    (89, 11),
    (263, 6),
    (365, 0),
    (377, -2),
    (365, -5),
    (202, -8),
    (7, -10),
    (-9, -6),
  ]
  molded(
    'DiffuserEdge',
    [[(x, y + (x / 418) ** 2 * 1.7, z) for z, y in line] for x in run(-410, 410, 22)],
    m['well'],
    hinge,
  )
  hinge.rotation_euler.x = -0.105
  hinge['closedRadians'] = -0.105
  hinge['releaseRadians'] = 0.0
  hinge['openRadians'] = 0.105
  seam('ActuationRod', [(-410.65, 0, 0), (410.65, 0, 0)], 6, m['lip'], hinge)
  seam('FlapLip', [(-410, -2, 376), (0, -2, 376), (410, -2, 376)], 2, m['nut'], hinge)
  for s, k in pair():
    ribs(
      'Bearing' + k,
      s,
      [(-2327, 60), (-2320, 99), (-2277, 105), (-2264, 76), (-2270, 59)],
      (411, 437),
      m['mg'],
      parent,
      3,
    )
    # Fixed end fences run outside the free ends of the flap.
    ribs(
      'Scroll' + k,
      s,
      [(-2291, 92), (-2170, 123), (-1938, 148), (-1851, 164), (-1847, 63), (-2291, 61)],
      (412, 421),
      m['tray'],
      parent,
      1,
    )
    billet('Joint' + k, (s * 254, 9, 294), (24, 12, 56), m['lip'], hinge, 3)
    seam(
      'DriveLink' + k,
      [(s * 254, 8, 287), (s * 254, 103, 275), (s * 254, 142, 298)],
      6.7,
      m['tray'],
      hinge,
      8,
    )


def cheeks(s, k, parent, m):
  xs = run(415, 925, 44)
  molded('Plank' + k, [section(s * x, -1852) for x in xs], m['carbon'], parent)
  lip = []
  for x in xs:
    z, y, h = curve(EDGE, x)
    lip.append((s * x, y - 0.47 * h, z + 1))
  seam('NickelSkid' + k, lip, 1.57, m['lip'], parent, 6)
  skin(
    'Apron' + k,
    [[p, (p[0], p[1] + 24, p[2] + 22), (p[0], 98, p[2] + 98)] for p in lip if abs(p[0]) > 440],
    m['tray'],
    parent,
    both=True,
  )
  # One rolled turning vane. It fades into the side as it runs aft.
  deck = [
    (-2416, 704, 781, 92, 105),
    (-2371, 754, 858, 97, 125),
    (-2302, 816, 908, 112, 152),
    (-2190, 879, 935, 131, 197),
    (-2019, 890, 945, 157, 243),
    (-1927, 905, 932, 176, 237),
  ]
  strips = []
  for z in run(-2416, -1927, 29):
    x, w, y, h = curve(deck, z)
    strips.append(
      [
        (s * (x + (w - x) * t), y + (h - y) * (t * 0.61 + t * t * 0.39) + lift, z)
        for t, lift in (
          (0, 0),
          (0.35, 0),
          (0.75, 0),
          (0.97, 0.31),
          (1, -1.7),
          (0.99, -4.45),
          (0.74, -6),
          (0.33, -7),
          (0, -6),
        )
      ]
    )
  molded('DivePlane' + k, strips, m['carbon'], parent)
  seam('VaneTick' + k, [r[3] for r in strips[1:-1]], 1.15, m['ice'], parent, 6)


def splitter(front, m):
  par = mount('Splitter', parent=front)
  molded('Keel', [section(x, -2307) for x in run(-415, 415, 46)], m['tray'], par)
  for s, k in pair():
    cheeks(s, k, par, m)
  plane(par, m)
