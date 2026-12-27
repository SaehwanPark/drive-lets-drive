"""Separate panels sharing the edges of a side elevation control cage."""

from kit import rail, sheet
from surface import curve, blend, steps, mix, cubic, well, arc
from .ends import join

# z, crown, edge, door press
crease = curve(
  [
    (-1.71, 0.791, 0.764, 0.832),
    (-1.286, 0.842, 0.813, 0.834),
    (-0.871, 0.877, 0.836, 0.811),
    (0.156, 0.919, 0.873, 0.802),
    (1.143, 0.963, 0.919, 0.811),
    (1.542, 0.987, 0.946, 0.831),
    (1.71, 0.976, 0.949, 0.832),
  ]
)
hip = curve(
  [
    (-1.71, 0.832),
    (-1.294, 0.845),
    (-0.945, 0.841),
    (-0.322, 0.821),
    (0.577, 0.821),
    (1.226, 0.845),
    (1.48, 0.845),
    (1.71, 0.832),
  ]
)
axles = (-1.26, 1.26)


def width(y, z):
  top, b, w = crease(z)
  a = min(1, max(0, (b - y) / 0.254))
  return mix(w, hip(z)[0], 1 - (1 - a) ** 2) - 0.027 * max(0, (0.551 - y) / 0.416) ** 2 * min(
    1, 7 * (join - abs(z))
  )


def deck(v, z):
  a, h, w = crease(z)
  return w * v, mix(a, h, v * v), z


def build(p, m, trim=None, optics=None):
  finish = getattr(optics, 'roof', None)
  for s, k in ((-1, 'L'), (1, 'R')):

    def wall(t, z):
      y = mix(well(z, axles, 0.361, (0.134 if z < 0 else 0.18) if trim else 0.155, 0.3057), crease(z)[1], t)
      return s * width(y, z), y, z

    for i, c in enumerate(axles):
      arc(c, s, 0.361, 0.3057, width, m['liner'], p, k + str(i), 0.363)
    for i, (a, b) in enumerate([(-join, -0.786), (-0.786, 0.176), (0.176, 1.024), (1.024, join)]):
      sheet(
        'Door' + k + str(i),
        [[wall(t, z) for t in steps(19)] for z in steps(80, a, b)],
        m['coat'],
        p,
        flip=s < 0,
      )
      if i:
        rail('DoorGap' + k + str(i), [wall(t, a) for t in steps(24, 0.017, 1)], 0.0037, m['gasket'], p)
    for i, y in enumerate((0.524, 0.557)):
      rail(
        'Buffer' + k + str(i),
        [(s * width(y, z), y, z) for z in steps(48, -0.949, 0.949)],
        0.007,
        m['coat'],
        p,
      )
    rail(
      'Fold' + k,
      [(s * width(y, z), y, z) for z in steps(108, -join, join) for y in [crease(z)[1] - 0.048]],
      0.006,
      m['coat'],
      p,
    )

  # A and C frame feet are pulled behind the middle of each screen.
  def canopy(x, u):
    ex, h, z = cubic(
      [(0.617, 1.298, -0.245), (0.628, 1.416, -0.08), (0.616, 1.409, 0.648), (0.611, 1.314, 0.902)], u
    )
    if finish:
      ex = finish(ex, u)
    return x * ex, h + 0.038 * (1 - x * x) - (0.01891 if trim else 0), z + 0.032 * x * x * (1 - 2 * u)

  sheet('Roof', [[canopy(x, u) for x in steps(46, -1, 1)] for u in steps(55)], m['coat'], p, flip=True)
  for s, k in ((-1, 'L'), (1, 'R')):

    def flank(t, u):
      if trim:
        u = trim.opening(u, t)
      x, y, z = blend(deck(s, mix(-0.861, 1.561, u)), canopy(s, u), t)
      return x + s * 0.016 * t * (1 - t), y, z

    for i, (a, b, mat) in enumerate(
      [
        (0, 0.046, 'coat'),
        (0.046, 0.408, 'glass'),
        (0.408, 0.461, 'seal'),
        (0.461, 0.747, 'glass'),
        (0.747, 1, 'coat'),
      ]
    ):
      sheet(
        'Window' + k + str(i),
        [[flank(t, u) for t in steps(20)] for u in steps(34, a, b)],
        m[mat],
        p,
        flip=s < 0,
      )
      if mat == 'glass':
        for j, u in enumerate((a, b)):
          rail('Bead' + k + str(i) + str(j), [flank(t, u) for t in steps(16)], 0.012, m['gasket'], p)
    rail('Sill' + k, [flank(0, u) for u in steps(60, 0.022, 0.772)], 0.017, m['seal'], p)
    rail('Drip' + k, [flank(0.968, u) for u in steps(60, 0.02, 0.792)], 0.013, m['seal'], p)
    rail('Cant' + k, [flank(1, u) for u in steps(65)], 0.015, m['coat'], p)
  for s, name, z, u in ((-1, 'Front', -0.861, 0), (1, 'Back', 1.561, 1)):
    sheet(
      'Panel' + name,
      [[deck(x, r) for x in steps(60, -1, 1)] for r in steps(42, s * join, z)],
      m['coat'],
      p,
      flip=s < 0,
    )

    def screen(x, t):
      a, b, r = blend(deck(x, z), canopy(x, u), t)
      return a, b + 0.063 * t * (1 - t) * (1 - x * x), r + s * 0.156 * t * (1 - t) * (1 - x * x)

    sheet(
      'Pane' + name,
      [[screen(x, t) for x in steps(52, -1, 1)] for t in steps(22)],
      m['glass'],
      p,
      flip=s < 0,
    )
    for i in (0, 1):
      rail('Rubber' + name + str(i), [screen(x, i) for x in steps(42, -1, 1)], 0.013, m['seal'], p)
    for k in (-1, 1):
      if finish:
        optics.pillar(p, m, name, k, screen)
      else:
        rail('Pillar' + name + str(k), [screen(k, t) for t in steps(26)], 0.026, m['coat'], p)
