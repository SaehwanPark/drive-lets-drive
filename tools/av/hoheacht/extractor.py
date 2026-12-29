"""Centre cooler exhausts and the V of exposed carbon on the hood."""

from math import pi, sin

from kit import mesh, mount
from meuspath.form import ease, molded, run, seam, skin, xyz

from .surface import rail, sides


def grating(name, point, nx, ny, mat, parent, flip=False):
  """Lay narrow slats on two separate depths over an air space."""
  verts, faces = [], []
  for j in range(2):
    a, b = (nx, 5) if j == 0 else (ny, 6)
    for k in range(a):
      start = len(verts)
      for t in run(0, 1, b):
        for u in ((k + 0.41) / a, (k + 0.59) / a):
          verts.append(xyz(point(u, t, 0) if j == 0 else point(t, u, 1.6)))
      for i in range(b):
        w = start + 2 * i
        face = (w, w + 1, w + 3, w + 2)
        faces.append(face[::-1] if bool(j) != flip else face)
  mesh(name, verts, faces, mat, parent)


def lid(s, u, z, h=0):
  width, height = rail(z)
  v = ease(-2115, -1600, z)
  crown = (24 - 53 * v + 43 * ease(-1260, -713, z)) * (1 - u * u)
  ripple = 8 * sin(pi * u) ** 2 * v
  return s * u * width, height + crown + ripple + h, z


FORE, AFT = -1767, -1298
I, O = 0.19, 0.829


def winglet(s, j, p, m):
  for i, z0 in enumerate((-1681, -1533, -1386)):
    section = []
    for z in run(z0 - 82, z0 + 86, 8):
      x, y, _ = lid(s, I, z)
      a = (z - z0) / 86
      section.append(
        [
          (x + s * (w + 13 * a), y + h, z)
          for w, h in ((-31, 1), (11, 0), (36, -17), (73, -103), (64, -106), (30, -26), (-20, -8))
        ]
      )
    molded('Deflect' + j + str(i), section, m['lip'], p)
  trim = []
  for z in run(FORE - 42, AFT + 39, 32):
    v = ease(FORE - 42, FORE + 77, z) * ease(AFT + 39, AFT - 115, z)
    x, y, _ = lid(s, I, z)
    trim.append(
      [
        (x + s * w, y + h * v + d, z)
        for w, h, d in (
          (-40, 0, -2),
          (-41, 1, 1),
          (-31, 9, 1),
          (-3, 15, 1),
          (22, 13, 1),
          (27, 8, -1),
          (20, 0, -5),
          (-29, 0, -5),
        )
      ]
    )
  molded('Spillway' + j, trim, m['lip'], p)
  eyebrow = []
  for t in run(0, 1, 28):
    u = I - 0.041 + t * (O - I + 0.052)
    v = 1 - (t * 2 - 1) ** 6
    eyebrow.append(
      [
        lid(s, u, FORE + shift + 22 * sin(pi * t), lift * v + d)
        for shift, lift, d in (
          (-59, 0, -3),
          (-58, 1, 1),
          (-27, 14, 1),
          (0, 19, 1),
          (9, 17, 1),
          (14, 9, -1),
          (12, 0, -12),
          (-43, 0, -6),
        )
      ]
    )
  molded('HoodRamp' + j, eyebrow, m['lip'], p)


def extractors(parent, m):
  p = mount('Bonnet', parent=parent)
  for s, j in sides():
    for i, (z0, z1, a, b, col) in enumerate(
      (
        (-2115, FORE, 0, 1, 'resin'),
        (FORE, -713, 0, I, 'resin'),
        (FORE, -713, O, 1, 'resin'),
        (AFT, -713, I, O, 'coat'),
      )
    ):
      skin(
        'Lid' + j + str(i),
        [[lid(s, u, z) for u in run(a, b, 14)] for z in run(z0, z1, 32)],
        m[col],
        p,
        flip=s > 0,
      )
    seam('LidShut' + j, [lid(s, 1, z) for z in run(-2115, -713, 68)], 2.1, m['gasket'], p)

    def ramp(a, b, d=0, s=s):
      u = I + (O - I) * a
      z = FORE + (AFT - FORE) * b
      return lid(s, u, z, -12 - 119 * b**0.853 - d)

    # The green pressing falls away from the cowl into the carbon duct.
    # This leaves all three vertical air guides and the screen visible.
    for index, (a, b, c, d) in enumerate(((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0))):
      rows = []
      for v in (0, 0.023, 0.11, 0.21, 0.55, 1, 1.16):
        row = []
        for t in run(0, 1, 22):
          u, w = a + (c - a) * t, b + (d - b) * t
          x, y, z = lid(s, I + (O - I) * u, FORE + (AFT - FORE) * w)
          depth = y - ramp(u, w)[1]
          fillet = sin(pi * min(1, v)) ** 0.39 * sin(pi * t) ** 0.56
          row.append((x - s * (d - b) * 6 * fillet, y - depth * v, z + (c - a) * 8 * fillet))
        rows.append(row)
      skin('Chute' + j + str(index), rows, m['coat' if index == 2 else 'resin'], p, flip=s > 0)
    skin(
      'Core' + j,
      [[ramp(a, b, 9) for a in run(0, 1, 14)] for b in run(0, 1, 18)],
      m['deep'],
      p,
      flip=s > 0,
    )
    grating('ExitGuard' + j, ramp, 36, 49, m['gun'], p, s > 0)
    for index in (1, 2, 3):
      seam(
        'CoreBar' + j + str(index), [ramp(index / 4, b, 5) for b in run(0, 1, 14)], 3, m['alloy'], p
      )
    winglet(s, j, p, m)
  seam(
    'FrontShut',
    [lid(-1, u, -2115) for u in run(1, 0, 16)] + [lid(1, u, -2115) for u in run(0, 1, 16)[1:]],
    2,
    m['deep'],
    p,
  )
