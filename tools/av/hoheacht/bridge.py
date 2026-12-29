"""The rear light runs into the fender. Cut the shoulder before adding glass."""

from math import cos, pi, sin

from kit import material, mount
from meuspath.form import boxpath, centre, ease, molded, outer, run, seam, skin

from .deck import lid
from .surface import panel, sides

BREAK = 1832


def edge_at(z):
  a = (z - BREAK) / (2064 - BREAK)
  q = ease(0, 0.24, a)
  lo = 0.333 + 0.039 * a - 0.037 * q
  hi = 0.405 + 0.149 * a + 0.012 * q
  return lo, hi


def section(s, t):
  if t >= 1:
    z = 2064 - 232 * (t - 1) / 0.391
    a, b = edge_at(z)
    return panel(s, a, z), panel(s, b, z)
  foot, cap = section(s, 1)
  drop = ease(0.546, 0.721, t)
  return (
    (
      foot[0] * (t + 0.829 * t**4 * (1 - t)),
      718 - 27 * drop + (foot[1] - 691) * t**8,
      2198 - 134 * t**3.11,
    ),
    (cap[0] * (t + 0.581 * t**4 * (1 - t)), 778 + (cap[1] - 778) * t**5, 2207 - 143 * t**3.87),
  )


def optic(s, t, l, d=0):
  a, b = section(s, t)
  # Retract the light module into the two panel returns.
  x, y, z = outer(a, b, l)
  angle = 1.318 * ease(0.53, 1.32, t)
  return x + s * sin(angle) * d, y + 0.32 * d * ease(0.65, 1.08, t), z + cos(angle) * d


STEPS = [*run(0, 1, 67), *run(1, 1.391, 29)[1:]]


def shoulder(s, j, p, m):
  for i in (0, 1):
    rows = []
    for z in run(BREAK, 2064, 29):
      a, b = edge_at(z)
      rows.append([panel(s, u, z) for u in (run(0, a, 10) if i == 0 else run(b, 1, 12))])
    skin('RearCut' + j + str(i), rows, m['coat'], p, flip=s < 0)
  # Preserve the upturn to the lip and the deep roll under the centre bar.
  top = []
  for t in run(0, 1, 67):
    a, b = section(s, t)
    if t <= 0.623:
      c = lid(s, t / 0.623, 2064)
    else:
      c = panel(s, 1 - (1 - edge_at(2064)[1]) * (t - 0.623) / 0.377, 2064)
    v = 1 - t * t
    # Ease the last columns into the common outboard corner.
    if t > 0.99999:
      c = panel(s, edge_at(2064)[1] + 0.0027, 2064)
    row = []
    for f, r, h in (
      (0, 0, 0),
      (0.33, 19, 9),
      (0.67, 34, 9),
      (0.866, 21, 2),
      (0.962, 8, 0),
      (1, 0, 0),
    ):
      x, y, z = outer(c, b, f)
      row.append((x, y + h * v, z + r * v))
    top.append(row)
  skin('TailCrown' + j, top, m['coat'], p, flip=s < 0)
  fore = [[optic(s, 1.391, v, d) for v in run(0, 1, 9)] for d in (0, -24)]
  skin('PocketEnd' + j, fore, m['lining'], p, both=True)
  for i, level in enumerate((0, 1)):
    rim = [optic(s, t, level, 0) for t in STEPS]
    skin(
      'CutLine' + j + str(i),
      [rim, [optic(s, t, level, -25) for t in STEPS]],
      m['floor'],
      p,
      flip=(s > 0) == (i == 0),
    )
    seam('EdgeSeal' + j + str(i), rim, 2.3, m['gasket'], p)
  skin(
    'TintBand' + j,
    [[optic(s, t, v, -16) for v in run(0, 1, 11)] for t in STEPS],
    m['black'],
    p,
    flip=s > 0,
  )
  skin(
    'LensWrap' + j,
    [[optic(s, t, v, -3.9 + 12.7 * sin(pi * v)) for v in run(0.042, 0.958, 13)] for t in STEPS],
    m['smokedLens'],
    p,
    flip=s > 0,
  )
  for i in range(4):
    t = 1.197 + i * 0.0423
    seam(
      'GlassRib' + j + str(i),
      [optic(s, t + 0.028 * a, a, -3) for a in run(0.114, 0.88, 12)],
      3.25,
      m['alloy'],
      p,
    )


def rear_lights(s, j, p, m):
  def bar(name, a, b, l, width, d, mat):
    rows = []
    for t in run(a, b, 51):
      lo, hi = section(s, t)
      size = width / (hi[1] - lo[1])
      h = ease(a, a + 0.018, t) * ease(b, b - 0.027, t)
      center = l
      if name.startswith(('Brake', 'Chase')):
        center += 0.081 * ease(0.979, 1.122, t)
      rows.append(
        [
          optic(s, t, center + u * (0.355 + 0.645 * h), depth)
          for u, depth in boxpath(0, d, size, 4, size * 0.33, 2.79, 3)
        ]
      )
    return centre(molded(name + j, rows, m[mat], p))

  bar('Trail', 0, 1.189, 0.713, 10.1, -9.6, 'lacquer')
  bar('Line', 0, 1.175, 0.739, 5.9, -4.1, 'run')
  bar('LineReflector', 0, 1.16, 0.813, 1.25, -2.3, 'foil')
  bar('Chase', 0.61, 1.124, 0.346, 9.8, -8.4, 'lacquer')
  bar('Brake_', 0.619, 1.112, 0.341, 5.3, -4.2, 'stop')
  bar('Signal_R', 0.852, 1.025, 0.192, 3.37, -6.35, 'signal')
  bar('Reversing', 0.632, 0.787, 0.194, 3.6, -6.19, 'reverse')


def corner(s, t):
  return (s * 866 * t, 541 + 42 * (1 - t * t), 2286 - 59 * t * t - 163 * t**6)


def apron(s, j, p, m):
  rows = []
  for t in run(0, 1, 67):
    a, _ = section(s, t)
    b = corner(s, t)
    row = []
    for u, push, step in (
      (0, 0, 0),
      (0.052, -4, 0),
      (0.174, 2, 4),
      (0.382, 21, 9),
      (0.681, 17, 7),
      (0.88, 9, 3),
      (1, 0, 0),
    ):
      x, y, z = outer(a, b, u)
      if t > 0.325:
        w = ease(0.325, 1, t)
        v = panel(s, (1 - u) * edge_at(2064)[0], 2064)
        x += (v[0] - outer(section(s, 1)[0], corner(s, 1), u)[0]) * w
        y += (v[1] - outer(section(s, 1)[0], corner(s, 1), u)[1]) * w
      row.append((x + s * step * t * (1 - t), y, z + push * (1 - t * t)))
    rows.append(row)
  skin('Overrider' + j, rows, m['coat'], p, flip=s < 0)


def tail(parent, m):
  m['smokedLens'] = material('StopWindow', 0x350C1D, 0.128, 0.454)
  from meuspath.form import tint

  tint(m['smokedLens'], 0.455)
  p = mount('LightDeck', parent=parent)
  for s, j in sides():
    shoulder(s, j, p, m)
    rear_lights(s, j, p, m)
    apron(s, j, p, m)
