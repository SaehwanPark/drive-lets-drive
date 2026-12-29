"""Butterfly-door undercut, floor return and two separate floor-level fences.

The red track car carries the plain dark duct, without the optional turquoise
side graphic seen on the silver car. The surfaces converge on the rear core.
"""

from flugplatz.form import pair
from meuspath.form import curve, ease, run, seam, skin

from .section import station, steps


def draw(z):
  # Surface lost to the outlet behind the front arch. The rapid change of
  # depth close to -100 is what produces the triangular pocket in side view.
  return curve(
    [
      (-908, 5, 502),
      (-840, 118, 496),
      (-608, 205, 487),
      (-391, 187, 467),
      (-293, 150, 441),
      (-189, 110, 375),
      (-87, 70, 325),
      (19, 54, 318),
      (331, 52, 318),
      (599, 51, 322),
      (733, 36, 327),
      (832, 14, 329),
      (1025, 6, 332),
    ],
    z,
  )


def flank(s, z, t):
  w, _, _, _, e = station(z)
  dx, h = draw(z)
  d = min(h, e - 6)
  # Keep a hard fold along the shoulder on entry, fading into a soft
  # reflex just ahead of the rear wheel.
  edge = ease(-120, -450, z)
  x, y = curve(
    [
      (0, w, e),
      (0.095, w - 0.64, e - 0.168 * (e - d)),
      (0.236, w - 0.071 * dx, e - 0.454 * (e - d)),
      (0.38, w - 0.16 * dx, e - 0.707 * (e - d)),
      (0.58, w - (0.37 + 0.14 * edge) * dx, e - 0.917 * (e - d)),
      (0.76, w - (0.68 + 0.13 * edge) * dx, d + 1.62),
      (0.87, w - 0.92 * dx, d + 0.24),
      (1, w - dx, d),
    ],
    t,
  )
  return s * x, y, z


def foot(z):
  return curve(
    [(-908, 978), (-727, 974), (-472, 947), (5, 936), (476, 948), (800, 976), (1025, 993)], z
  )[0]


def throat(s, z, t):
  x, y, _ = flank(1, z, 1)
  lead = ease(-908, -749, z)
  end = ease(568, 798, z)
  w = foot(z)
  u = min(x - 3, w - 162 * lead - 49 * end)
  # The intake starts under the red crease. Fold back under the sill
  # in the middle. The core is tucked behind the rear deflector.
  h = 134 + 4 * end
  v = y - h
  a, b = curve(
    [
      (0, x, y),
      (0.089, x - 7 * lead, y - v * 0.023),
      (0.236, u + 0.27 * (x - u), y - v * 0.129),
      (0.391, u + 0.035 * (x - u), y - v * 0.306),
      (0.532, u, h + v * 0.383),
      (0.678, u + 8 * lead, h + v * 0.154),
      (0.784, u + 0.201 * (w - u), h + v * 0.046),
      (0.901, u + 0.608 * (w - u), h + 1.5),
      (1, w, h),
    ],
    t,
  )
  return s * a, b, z


def lower(s, z):
  x = foot(z)
  h = throat(s, z, 1)[1]
  return [
    (s * (x - dx), y, z)
    for dx, y in [
      (0, h),
      (0.48, h - 4),
      (4.8, 119),
      (9, 89),
      (19, 83),
      (88, 82),
      (322, 82),
      (x, 82),
    ]
  ]


def fence(s, k, rear, par, m):
  tag = ('BackFence' if rear else 'FrontFence') + k
  cuts = run(0, 1, 15)

  def ridge(z0, t, a):
    if rear:
      z = z0 + (1025 - z0) * a
      w = station(z)[0]
      x = w - (3.6 + 7 * t) - (1 - a) ** 2 * (5 + 30 * t)
      y = 331 + (92 - 331) * t
      x += 6.5 * (1 - a) * t
    else:
      z = -908 + (z0 + 908) * a
      w = station(z)[0]
      x = w - (1.2 + 7 * t) - a * (7 + 6 * t) + t * 14 * ease(-826, -514, z)
      y = (station(z)[4] - 5) * (1 - t) + 91 * t
    return (s * x, y, z)

  rows = []
  for t in cuts:
    z0 = 914 - 249 * t if rear else -759 + 357 * t
    row = [ridge(z0, t, a) for a in run(0, 1, 10)]
    rows.append(row)
  # Return the exposed cut to the inside and highlight only that edge.
  skin(tag, rows, m['carbon'], par, both=True)
  edge = [r[0 if rear else -1] for r in rows]
  skin(
    tag + 'Cut',
    [[(x - s * d, y, z) for d in (0, 3, 8, 11)] for x, y, z in edge],
    m['tray'],
    par,
    both=True,
  )
  seam(tag + 'Lip', edge, 1.75, m['mg'], par)
  for i, row in enumerate((rows[0], rows[-1])):
    skin(
      tag + 'Flange' + str(i),
      [[(x - s * d, y - 1.5, z) for d in (0, 18, 41, 71 if rear or i else 146)] for x, y, z in row],
      m['tray'],
      par,
      both=True,
    )


def channels(par, m):
  zs = [
    z
    for z in steps(
      -895, -850, -758, -734, -608, -391, -293, -189, -87, 19, 331, 599, 733, 816, 832, 919
    )
    if -908 <= z <= 1025
  ]
  for s, k in pair():
    skin(
      'Sweep' + k, [[flank(s, z, t) for t in run(0, 1, 18)] for z in zs], m['coat'], par, flip=s > 0
    )
    for i, (a, b, mat) in enumerate([(-908, 712, 'tray'), (712, 1025, 'darken')]):
      skin(
        'Tunnel' + k + str(i),
        [[throat(s, z, t) for t in run(0, 1, 19)] for z in sorted({*zs, a, b}) if a <= z <= b],
        m[mat],
        par,
        both=True,
      )
    # The intercooler inlet recedes behind the deflector.
    grid = [throat(s, 712, t) for t in run(0, 1, 26)]
    skin(
      'DoorCore' + k,
      [
        [(x + s * (916 - s * x) * v, y, 712 + 164 * v + 17 * v * v) for v in run(0, 1, 8)]
        for x, y, _ in grid
      ],
      m['darken'],
      par,
      both=True,
    )
    for j, t in enumerate(run(0.193, 0.719, 10)):
      x, y, _ = throat(s, 712, t)
      seam(
        'IntercoolerFin' + k + str(j),
        [(x + s * ((917 - s * x) * v), y, 711 + 164 * v + 17 * v * v) for v in run(0, 1, 6)],
        2.1,
        m['under'],
        par,
      )
    skin('Rocker' + k, [lower(s, z) for z in zs], m['carbon'], par, both=True)
    for rear in (False, True):
      fence(s, k, rear, par, m)
    seam(
      'Divider' + k,
      [(x + s * 0.68, y - 0.3, z) for x, y, z in (flank(s, z, 1) for z in zs)],
      1.3,
      m['wax'],
      par,
    )
