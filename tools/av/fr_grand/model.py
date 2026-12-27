"""Front inline six, long nose and rounded quarters with an elevated bow."""

from importlib import import_module
from math import tau, cos, sin
from arches import HANDS, focus
from running import running, blade
from street import lens, registration
from kit import sheet
from surface import steps, cubic


def cast(k, h, p, r, w, m):
  for i in range(5):
    blade(
      'Root' + k + str(i),
      tau * (i + 0.5) / 5,
      h,
      [
        (0.041, 0.07, 0.038, 0.031, 0),
        (0.093, 0.081, 0.066, 0.027, -0.004),
        (0.14, 0.089, 0.074, 0.024, -0.008),
        (r, 0.074, 0.104, 0.022, 0),
      ],
      m['rim'],
      p,
      0.01,
    )


def span(p, m, high):
  # Vary the incidence from the two feet to a thin trailing edge.
  for h, k in HANDS:
    mesh = []
    path = [
      (0.653, 0.899),
      (0.687, 0.947),
      (0.716, 1.221 if high else 1.189),
      (0.653, 1.253 if high else 1.156),
      (0.388, 1.262 if high else 1.17),
      (0, 1.262 if high else 1.17),
    ]
    for t in steps(64):
      x, y = cubic(path, t)
      x1, y1 = cubic(path, min(1, t + 0.001))
      x0, y0 = cubic(path, max(0, t - 0.001))
      length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
      dx, dy = (y1 - y0) / length, (x0 - x1) / length
      chord = 0.127 + 0.035 * (1 - t) ** 5
      r = 0.021 + 0.023 * (1 - t) ** 5
      row = []
      for a in steps(26, 0, tau)[:-1]:
        z = cos(a)
        d = r * sin(a) * (1 - 0.37 * z)
        row.append((h * (x + dx * d), y + dy * d + z * 0.014 * t, 1.922 + 0.147 * t + chord * z))
      mesh.append(row)
    sheet('Bow' + k, mesh, m['coat'], p, wrap=True, flip=h < 0)


def assemble(spec, root, body, p, m, variant):
  m.update(closure=True, mould=True, blackPosts=True, valley=0.22)
  running(spec, root, m, cast, (16, 16), studs=5, brakes=(0.148, 0.143))
  if variant in ('bridge', 'hip'):
    panel, deck, f = import_module('fr_grand.' + variant).shape(spec, p, m)
    span(p, m, variant == 'bridge')
    for h, k in HANDS:
      lens(
        'Head_' + k,
        p,
        f,
        -1,
        0.57 * h,
        0.61,
        0.193,
        0.083,
        m['head'],
        skew=0.018 * h,
        exp=0.83,
        rim=(0.007, m['seal']),
      )
      lens('Signal_F' + k, p, f, -1, 0.71 * h, 0.417, 0.088, 0.024, m['signal'])
      lens('Mask' + k, p, f, 1, 0.571 * h, 0.759, 0.274, 0.091, m['dark'])
      for i in range(4):
        lens(
          ('Signal_R' if i == 3 else 'Brake_' if i == 1 else 'Disk' + str(i)) + k,
          p,
          f,
          1,
          (0.37 + 0.131 * i) * h,
          0.751 + i * 0.003,
          0.06,
          0.06,
          m[['reverse', 'stop', 'stop', 'signal'][i]],
          lift=0.026,
          exp=1,
        )
    lens('Intake', p, f, -1, 0, 0.297, 0.491, 0.117, m['gasket'], exp=0.45)
    registration(p, m, 2.281, 0.505)
  else:
    from .finish import complete

    complete(spec, body, p, m, variant)
  focus(p)
