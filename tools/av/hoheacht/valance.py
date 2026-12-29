"""Bumper insert, number recess and the wheel wake fence returns."""

from math import pi, sin

from kit import block, lathe, material, mount
from meuspath.form import boxpath, curve, ease, molded, run, seam, skin, xyz

from .bridge import corner
from .surface import edge, sides


def face(s, t, h):
  lip = ease(263, 296, h)
  v = ease(0.16, 0.31, t)
  # t follows the bumper's own changing half width. The centre pocket
  # leaves a flat surface for the live registration.
  x, y, z = corner(s, t)
  retreat = curve(
    [
      (228, 40),
      (254, 49),
      (310, 64),
      (375, 60),
      (425, 65),
      (481, 39),
      (506, 12),
      (541, 2),
      (583, 0),
    ],
    h,
  )[0]
  step = min(1, h / 495) * ease(0.958, 0.713, t)
  q = (retreat + (1 - v) * 19) * (1 - 0.49 * t**6) * (1 - ease(478, y, h))
  delta = ease(558, 284, h) * (1 - step) * 27
  return x - s * t * delta, h, z - q - 9 * sin(pi * t) * lip


def lip_point(s, t, h):
  x, y, z = face(s, t, h)
  v = ease(483, 272, h)
  return x, y, z - 5.5 * v


def floor_y(t):
  return 252 - 23 * ease(0.12, 0.36, t) - 77 * ease(0.671, 0.946, t)


def insert(s, j, p, m):
  # Land both materials on a common row, then roll right round to the
  # wheel screen. This keeps the reflector entirely in its dark socket.
  def end(v):
    return 0.777 + 0.17 * (1 - (1 - v) ** 2) ** 0.54

  def next_point(t, v):
    h = 483 - (483 - floor_y(t)) * v
    return lip_point(s, t, h)

  low, outside, reveal = [], [], []
  steps = run(0, 1, 31)
  for v in steps:
    a = end(v)

    def inner(t, v=v, a=a):
      x, y, z = next_point(t, v)
      h = sin(pi * v) ** 0.473
      return x, y, z - 13 * ease(0.4, 0.79, t) * h - 16 * ease(a - 0.045, a, t) * h

    low.append([inner(t) for t in run(0, a, 52)])
    reveal.append([inner(a), next_point(a, v)])
    outside.append([next_point(t, v) for t in run(a, 1, 21)])
  for name, rows, mat in (
    ('RearInsert', low, 'floor'),
    ('LipEdge', reveal, 'lip'),
    ('Spat', outside, 'coat'),
  ):
    if name == 'LipEdge':
      rows[0][0] = low[0][-2]
      rows[-1][0] = low[-1][-2]
    skin(name + j, rows, m[mat], p, flip=s > 0)
  fascia = []
  for t in run(0, end(0), 52) + run(end(0), 1, 21)[1:]:
    x, y, z = corner(s, t)
    fascia.append(
      [(x, y, z), *(face(s, t, h) for h in (y - 7, y - 15, 511 + 7 * (1 - t), 494, 483))]
    )
  # Continue these rows along the rear quarter. Each row starts on the
  # fender and finishes at the lip of the side blade.
  ring = []
  for z in run(2064, 1692, 36):
    w = (z - 1692) / (2064 - 1692)
    x, y = edge(z)
    row = []
    seamline = fascia[-1] + [r[-1] for r in outside[1:]]
    for ix, (x1, y1, z1) in enumerate(seamline):
      weight = w**4
      tuck = ease(525, 180, y1)
      normal_x = x - 54 * tuck
      row.append(
        (
          s * normal_x + (x1 - s * (866 - 54 * tuck)) * weight,
          y1 + (y - 541) * ease(152, 541, y1),
          z + (z1 - 2064) * weight,
        )
      )
    ring.append(row)
  skin('BumperLip' + j, fascia + [r[:6] for r in ring[1:]], m['coat'], p, flip=s < 0)
  skin('BumperEnd' + j, [r[5:] for r in ring], m['coat'], p, flip=s < 0)
  skin(
    'BumperVent' + j,
    [[(x, y, z), (x - 14 * s, y, z - 13), (x - 100 * s, y + 7, z - 11)] for x, y, z in ring[-1]],
    m['lining'],
    p,
    both=True,
  )
  path = low[-1] + outside[-1][1:] + [r[-1] for r in ring[1:]]
  skin(
    'FootRadius' + j,
    [
      path,
      [(x, y - 5, z - 10) for x, y, z in path],
      [(x * 0.956, y - 6, z - 114) for x, y, z in path],
    ],
    m['lip'],
    p,
    flip=s > 0,
  )
  seam('InsertLine' + j, [face(s, t, 481) for t in run(0, end(0), 39)], 2.8, m['rubber'], p)
  # Black step with a shallow red reflector and a return round the corner.
  for i, (rv, d, mat) in enumerate(((33, -15, 'gasket'), (18, -4, 'lacquer'), (11, 2, 'reflect'))):
    ribs = []
    for t in run(0, 1, 19):
      scale = 0.51 + 0.49 * sin(pi * t) ** 0.45
      x, y, z = face(s, 0.651 + 0.215 * t, 338 + 9 * t)
      ribs.append([(x, y + v, z + q) for q, v in boxpath(d, 0, 8, rv * scale, 6, rv * 0.43)])
    molded('BumperFlash' + j + str(i), ribs, m[mat], p)
  for t in (0.376, 0.623):
    x, y, z = face(s, t, 419)
    z -= 3 + 6 * ease(0.4, 0.76, t)
    lathe(
      'Park' + str(int(100 * t)) + j,
      [(d / 1000, r / 1000) for d, r in ((-5, 4), (2, 4), (3, 14), (-8, 13))],
      m['lip'],
      p,
      axis=2,
      center=xyz((x, y, z)),
      steps=24,
    )


def recess(p, m):
  def rectangle(rx, ry, r, z):
    return [(x, y, z) for x, y in boxpath(0, 391, rx, ry, r)]

  skin(
    'NumberRecess',
    [
      rectangle(*q)
      for q in (
        (243, 95, 16, 2199),
        (222, 95, 16, 2227),
        (211, 95, 13, 2230),
        (205, 91, 9, 2227),
        (196, 90, 7, 2218),
      )
    ],
    m['cf'],
    p,
    wrap=True,
  )
  block('NumberBack', (0, 0.391, 2.204), (0.396, 0.18, 0.03), m['deep'], p, 0.007)
  block('Registration', (0, 0.391, 2.221), (0.346, 0.146, 0.009), m['disc'], p, 0.003)
  for s, j in sides():
    block('TagLamp' + j, (s * 0.109, 0.474, 2.235), (0.046, 0.009, 0.022), m['reflector'], p, 0.003)
    for i in (-1, 1):
      lathe(
        'BoltPlate' + j + str(i),
        [(0, 0.002), (0.004, 0.003), (0.004, 0.007), (-0.002, 0.007)],
        m['gun'],
        p,
        axis=2,
        center=(s * 0.186, 0.391 + i * 0.06, 2.22),
        steps=16,
      )


def fascia(parent, m):
  p = mount('Valance', parent=parent)
  m['reflect'] = material('PrismRed', 0x850E17, 0.22, 0.45)
  recess(p, m)
  for s, j in sides():
    insert(s, j, p, m)
