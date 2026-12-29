"""Body-fixed door mirrors and roof monitor. The fin blocks a centre mirror."""

from math import cos, sin, sqrt, tau

from flugplatz.form import pair
from kit import material, mesh, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin, xyz


def stalk(s, k, par, m):
  # Each station describes an airfoil across the wide front-to-back strut.
  rail = [
    (0, 854, 687, -628, 15, 51),
    (0.136, 868, 711, -602, 14, 48),
    (0.47, 899, 766, -538, 12, 49),
    (0.749, 930, 810, -488, 13, 47),
    (0.897, 962, 830, -456, 20, 45),
    (1, 1006, 846, -418, 28, 52),
  ]

  def cross(t, add=0):
    x, y, z, a, b = curve(rail, t)
    return [(s * (x + u), y - 0.193 * u, z + v) for u, v in boxpath(0, 0, a + add, b + add, 10, 27)]

  molded('ArmShoe' + k, [cross(t, d) for t, d in [(0, 11), (0.119, 6), (0.151, 4)]], m['tray'], par)
  molded('Arm' + k, [cross(t) for t in run(0, 1, 23)], m['wax'], par)
  seam('ArmParting' + k, [cross(t)[3] for t in run(0.153, 0.93, 22)], 1.34, m['carbon'], par)


def outside(s, k, holder, par, m):
  stalk(s, k, par, m)
  slope, up = (0.542, -0.034) if s < 0 else (0.696, -0.009)

  def point(x, y, d):
    w, h = 89 * x, 46 * y + 7 * x - 4 * x * x
    sag = sqrt(1235**2 - w * w - h * h) - 1235
    return s * (1009 + w), 882 + h, -336 + sag + w * slope + up * h + d

  def signed(a, b):
    return (-1 if a < 0 else 1) * abs(a) ** b

  contour = [(signed(cos(t), 0.679), signed(sin(t), 0.81)) for t in run(0, tau, 58)[:-1]]

  def ring(a, d=0, dx=0, dy=0):
    return [point(a * u + dx, a * v + dy, d) for u, v in contour]

  shell = [
    ring(*r)
    for r in [
      (0.121, -139, -0.19, -0.04),
      (0.477, -132, -0.16, -0.027),
      (0.843, -107, -0.082, 0.023),
      (1.027, -71, -0.048, 0.045),
      (1.102, -38, -0.011, 0.03),
      (1.127, -23, 0, 0.012),
      (1.128, -9, 0, 0),
    ]
  ]
  skin('MirrorCase' + k, [r[:30] for r in shell], m['coat'], par, flip=s < 0)
  skin('MirrorUnderside' + k, [r[29:] + r[:1] for r in shell], m['wax'], par, flip=s < 0)
  molded('MirrorTip' + k, [ring(0.033, -140, -0.19, -0.04), shell[0]], m['wax'], par)
  skin(
    'MirrorLip' + k,
    [
      ring(1.124, -14),
      ring(1.135, -4),
      ring(1.126, 3),
      ring(1.1, 7),
      ring(1.047, 9),
      ring(1.014, 6),
      ring(0.99, 0),
      ring(0.97, -9),
    ],
    m['tray'],
    par,
    flip=s < 0,
    wrap=True,
  )
  seam('MirrorReveal' + k, ring(1.131, -10) + [ring(1.131, -10)[0]], 1.7, m['under'], par)
  seam('MirrorStrip' + k, [r[0] for r in shell[1:]], 2.48, m['frost'], par)
  seam('MirrorCord' + k, [r[29] for r in shell], 1.56, m['under'], par)
  # Position and averaged normals define the live reflected rays from
  # the actual eye. Use a 1.235 m convex radius as in the optics solver.
  v = [xyz(point(0, 0, 0))]
  faces = []
  n = len(contour)
  for i, r in enumerate([0.136, 0.287, 0.475, 0.663, 0.827, 0.963, 1]):
    v.extend(xyz(p) for p in ring(r))
    for j in range(n):
      a = 1 + i * n + j
      b = 1 + i * n + (j + 1) % n
      face = (0, a, b) if i == 0 else (a - n, a, b, b - n)
      faces.append(face[::-1] if s < 0 else face)
  mesh('MirrorPane' + k, v, faces, m['silvering'], holder, smooth=True)


def mirrors(offset, cabin, front, m):
  m['silvering'] = material('Silvering', 0x818FA1, 0.116, 0.828)
  holder = mount('MirrorSupport', offset, cabin)
  for s, k in pair():
    outside(s, k, holder, front, m)

  monitor(holder, m)


def monitor(holder, m):
  # Physical camera under the rear wing, fixed in the same frame as
  # the monitor. Keep the optic node when packing the delivered asset.
  from kit import lathe

  lens = mount('TailCamera', xyz((0, 647, 2304)), holder)
  lathe(
    'RearBarrel',
    [(-0.039, 0.016), (-0.014, 0.018), (-0.004, 0.016), (0, 0.014), (0, 0.011), (-0.03, 0.011)],
    m['wax'],
    lens,
    axis=2,
    steps=29,
  )
  lathe(
    'RearBezel',
    [(-0.002, 0.014), (-0.001, 0.014), (0.001, 0.012), (0.001, 0.01), (-0.002, 0.01)],
    m['mg'],
    lens,
    axis=2,
    steps=30,
  )
  lathe(
    'CameraEye',
    [(-0.004, 0.011), (0.001, 0.01), (0.002, 0.006), (0.002, 0.0005), (-0.004, 0.0005)],
    material('Aspheric', 0x25374B, 0.107, 0.538),
    lens,
    axis=2,
    steps=24,
  )

  def face(u, v, b):
    return -117 + u * 0.918 - b * 0.396, 1006 + v, -335 + u * 0.396 + b * 0.918 + v * 0.068

  def rim(w, h, r, b):
    return [face(u, v, b) for u, v in boxpath(0, 0, w, h, r, r * 0.88)]

  molded(
    'RearMonitor',
    [rim(87, 21, 14, -43), rim(110, 31, 13, -29), rim(120, 35, 11, -13), rim(120, 34, 10, -5)],
    m['under'],
    holder,
  )
  skin(
    'RearDisplayEdge',
    [
      rim(120, 35, 11, -9),
      rim(121, 35, 10, -2),
      rim(118, 34, 9, 4),
      rim(110, 30, 7, 5),
      rim(107, 26, 5, 3),
      rim(106, 25, 5, -1),
    ],
    m['mg'],
    holder,
    wrap=True,
    both=True,
  )
  display = material('RearVideo', 0x1B242B, 0.27, 0.122)
  skin('CameraPanel', [[face(u, v, 0) for u in (-107, 107)] for v in (-26, 26)], display, holder)
  seam(
    'ImagerMount',
    [(-109, 1074, -306), (-109, 1059, -338), (-106, 1045, -351), (-105, 1026, -363)],
    13,
    m['tray'],
    holder,
  )
  seam('MonitorPilot', [face(u, -30.7, 5.4) for u in (-8, 8)], 1.31, m['core'], holder)
