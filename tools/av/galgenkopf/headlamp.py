"""Open sockets in the nose. All optical parts follow the same curved aperture."""

from flugplatz.form import pair, path, print_on
from kit import material
from meuspath.form import centre as focus
from meuspath.form import curve, ease, run, seam, skin, tint

from .section import TIP, centre, depth, shoulders, station

# Fraction of the beam, lower and upper cuts. Each end returns to a
# narrow vertical wall instead of collapsing its glazing to a single point.
LIGHT = [
  (0.442, -2112, -2103),
  (0.451, -2120, -2096),
  (0.478, -2133, -2083),
  (0.584, -2172, -2032),
  (0.676, -2174, -1996),
  (0.804, -2152, -1938),
  (0.855, -2117, -1912),
  (0.89, -2055, -1898),
  (0.908, -1978, -1891),
  (0.909, -1918, -1902),
]


def surface(s, z, t):
  w, u, root, peak, _ = station(z)
  x = t * w
  h = centre(s, z, x / u)[1] if x <= u else curve(shoulders(1, z), x)[0]
  # Roll the centre depression away before the sharp tip of the lamp.
  support = (
    ease(TIP, -2207, z) * ease(-1840, -1875, z) * ease(0.246, 0.428, t) * ease(0.869, 0.786, t)
  )
  h += (root + (peak - root) * ease(0.333, 0.816, t) - h) * support
  return s * x, h, depth(z, x)


def lens(s, u, v, d=0):
  t = 0.442 + (0.909 - 0.442) * u
  a, b = curve(LIGHT, t)
  x, y, z = surface(s, a + (b - a) * v, t)
  return x + s * 0.241 * d, y + 0.797 * d, z - 0.602 * d


def mask(s, left, right, bounds, steps):
  # Two skin courses either side of the light. Keep the last column of
  # each course on the seal, even around the drawn-out inner tip.
  rows = []
  for q in run(0, 1, steps):
    row = []
    for t in bounds:
      a, b = curve(LIGHT, t)
      lo = TIP if left else b
      hi = -1840 if right else a
      row.append(surface(s, lo + (hi - lo) * q, t))
    rows.append(row)
  return rows


def bonnet_lamps(front, m):
  outer = tint(material('Quartz', 0x8BAABE, 0.147, 0.074), 0.155)
  cold = material('Cutoff', 0xB8D5DF, 0.244, 0.266, 0x355361)
  for s, k in pair():
    inside = run(0, 0.442, 15)
    outside = [
      0.909,
      0.918,
      0.932,
      0.946,
      0.957,
      0.968,
      0.977,
      0.984,
      0.989,
      0.993,
      0.996,
      0.998,
      0.999,
      1,
    ]
    glass = sorted(set([x[0] for x in LIGHT] + run(0.442, 0.909, 34)))
    # Match the narrow end walls below the glass.
    for n, bounds in enumerate([inside, glass, outside]):
      for j, (left, right, steps) in enumerate([(True, False, 14), (False, True, 12)]):
        skin(f'Bonnet{k}{n}_{j}', mask(s, left, right, bounds, steps), m['coat'], front, flip=s > 0)
      if n != 1:
        skin(
          'LipWeb' + k + str(n),
          [
            [surface(s, lo + (hi - lo) * q, t) for t in bounds for lo, hi in [curve(LIGHT, t)]]
            for q in run(0, 1, 6)
          ],
          m['coat'],
          front,
          flip=s > 0,
        )
    us = [(v - 0.442) / 0.467 for v in glass]
    border = [(u, 0) for u in us] + [(u, 1) for u in reversed(us)]
    skin(
      'Housing' + k,
      [[lens(s, u, v, d) for u, v in border] for d in [1, -6, -36]],
      m['seal'],
      front,
      both=True,
      wrap=True,
    )
    for name, mat, d in [('Cover', outer, 1.4), ('Cutout', m['wax'], -34)]:
      skin(name + k, [[lens(s, u, v, d) for u in us] for v in run(0, 1, 7)], mat, front, flip=s > 0)
    seam(
      'RubberBead' + k, [lens(s, u, v, 1) for u, v in [*border, border[0]]], 3.6, m['gasket'], front
    )
    seam(
      'Hook' + k,
      [
        lens(s, u, v, -4)
        for u, v in [
          (0.147, 0.188),
          (0.063, 0.218),
          (0.048, 0.442),
          (0.072, 0.842),
          (0.22, 0.873),
          (0.51, 0.91),
          (0.824, 0.94),
          (0.933, 0.921),
        ]
      ],
      5.2,
      m['head'],
      front,
    )
    focus(
      seam(
        'Signal_F' + k,
        [lens(s, u, 0.953, -4) for u in run(0.62, 0.95, 12)],
        2.5,
        m['signal'],
        front,
      )
    )
    for i, (a, b) in enumerate([(0.214, 0.4), (0.437, 0.638), (0.679, 0.872)]):
      tag = k + str(i)

      def opt(u, v, d, side=s, a=a, b=b):
        return lens(side, a + (b - a) * u + 0.031 * (v - 0.5), v, d)

      outline = path(
        [
          (0, 0.87),
          (0.01, 0.54),
          (0.15, 0.24),
          (0.51, 0.196),
          (0.82, 0.263),
          (0.97, 0.52),
          (1, 0.878),
        ],
        3,
      )
      seam('Outline' + tag, [opt(u, v, -4.6) for u, v in outline], 3.13, cold, front)
      skin(
        'Flute' + tag,
        [[opt(u, v, d) for u, v in outline] for d in (-5, -21, -31)],
        m['mach'],
        front,
        both=True,
      )
      skin(
        'Reflector' + tag,
        [
          [opt(u, v, -25.4 + (u - 0.5) ** 2 * 25) for u in run(0.12, 0.88, 8)]
          for v in run(0.34, 0.81, 6)
        ],
        m['lens'],
        front,
        both=True,
      )
      focus(
        skin(
          'Head_' + k if i == 1 else 'Matrix' + tag,
          [[opt(u, v, -17) for u in run(0.22, 0.83, 7)] for v in [0.58, 0.678]],
          m['head'],
          front,
          both=True,
        )
      )
      for j, u in enumerate([0.236, 0.44, 0.652, 0.817]):
        seam(
          'LensRib' + tag + str(j),
          [opt(u, v, -18.1) for v in [0.38, 0.54, 0.795]],
          0.91,
          m['reflector'],
          front,
        )

  def label(x, v):
    z = -2221 + v
    return surface(1 if x > 0 else -1, z, abs(x) / station(z)[0])

  print_on(
    'NoseInk',
    'A1',
    lambda u, v: tuple(x + y for x, y in zip(label(-u, v), (0, 1.68, -0.75))),
    58,
    m['frost'],
    front,
    0.16,
    0.19,
  )
