"""Measured from opposite side views B12 and B36 and the upper edges in B118–120.

The station of a pane is the longitudinal location on the centreline.
Its two corners wrap back toward the doors or forward on the rear glass.
"""

from math import pi, sin

from kit import mount

from .form import curve, ease, run, seam, skin, tint
from .quarters import shape

# Station, crown height, half width, edge height, longitudinal offset of edge.
PROFILE = (
  (-816, 821, 659, 808, 0),
  (-756, 832, 671, 821, 73),
  (-730, 844, 674, 828, 99),
  (-680, 887, 668, 863, 125),
  (-481, 1032, 637, 997, 127),
  (-266, 1166, 593, 1123, 101),
  (-132, 1223, 569, 1185, 89),
  (-76, 1242, 560, 1202, 78),
  (55, 1277, 551, 1230, 51),
  (277, 1297, 547, 1252, 11),
  (450, 1292, 546, 1246, -4),
  (617, 1274, 542, 1223, -18),
  (725, 1252, 538, 1198, -32),
  (892, 1209, 528, 1166, -43),
  (1220, 1098, 511, 1066, -68),
  (1518, 991, 487, 970, -80),
  (1563, 979, 485, 958, -80),
  (1654, 952, 487, 934, -64),
  (1784, 892, 507, 883, -42),
  (1960, 818, 555, 818, 0),
)

# Heights are fractions of the gap left between the belt and the roof.
SIDE = (
  (-513, 0.089, 0.158),
  (-466, 0.063, 0.326),
  (-323, 0.043, 0.587),
  (-182, 0.034, 0.721),
  (-71, 0.031, 0.789),
  (75, 0.029, 0.838),
  (251, 0.027, 0.852),
  (386, 0.026, 0.853),
  (474, 0.027, 0.841),
  (506, 0.028, 0.839),
)
QUARTER = (
  (553, 0.046, 0.825),
  (675, 0.062, 0.812),
  (842, 0.089, 0.779),
  (993, 0.113, 0.726),
  (1121, 0.173, 0.636),
  (1188, 0.243, 0.55),
  (1210, 0.314, 0.493),
  (1215, 0.376, 0.444),
)


def arc(z, u, h=0):
  c, w, b, d = curve(PROFILE, z)
  return u * w, c + (b - c) * u * u + h, z + d * u * u


BOUNDARY = [
  (z + d, w, b)
  for z in sorted({*run(-816, 1960, 143), *(a[0] for a in PROFILE)})
  for _, w, b, d in (curve(PROFILE, z),)
]


def flank(s, z, t, dx=0):
  z -= 68 * t * ease(-121, 457, z) * ease(1108, 612, z)
  _, _, w, h, _ = shape(z)
  up, y = curve(BOUNDARY, z)
  w += (up - w) * t + min(14, (w - up) * 0.109) * sin(t * pi)
  return (s * (w + dx), h + (y - h) * t, z)


def side(parent, trim, panel, m, s, k):
  def sliver(key, zs, interval, paint=True):
    rows = []
    liner = []
    for z in zs:
      a, b = interval(z)
      ts = run(a, b, 13)
      rows.append([flank(s, z, t) for t in ts])
      liner.append([flank(s, z, t, -33) for t in ts])
    skin('Arch' + key + k, rows, m['coat' if paint else 'gloss'], parent, s < 0)
    skin('Inner' + key + k, liner, m['seat' if paint else 'trim'], trim, s > 0)

  sliver('A', run(-815, -513, 33), lambda _: (0, 1))
  sliver('B', run(506, 553, 13), lambda _: (0, 1), False)
  sliver('C', run(1215, 1959, 62), lambda _: (0, 1))
  for name, table, glass in (('Quarter', QUARTER, parent), ('Door', SIDE, panel)):
    a, b = table[0][0], table[-1][0]
    zs = sorted({*run(a, b, 61), *(row[0] for row in table)})
    sliver('Upper' + name, zs, lambda z, table=table: (curve(table, z)[1], 1))
    if name == 'Quarter':
      sliver('Bottom' + name, zs, lambda z, table=table: (0, curve(table, z)[0]))
    else:
      skin(
        'DoorShoe' + k,
        [[flank(s, z, t) for t in run(0, curve(table, z)[0], 6)] for z in zs],
        m['gasket'],
        panel,
        s < 0,
      )

    def span(z, table=table):
      return run(*curve(table, z), 13)

    skin(
      'Pane' + name + k,
      [[flank(s, z, t, -5) for t in span(z)] for z in zs],
      m['glass'],
      glass,
      s < 0,
    )
    path = (
      [(z, span(z)[0]) for z in zs]
      + [(b, t) for t in span(b)[1:]]
      + [(z, span(z)[-1]) for z in zs[-2::-1]]
      + [(a, t) for t in span(a)[-2::-1]]
    )
    skin(
      'Seal' + name + k,
      [
        [flank(s, z, t, u) for u in (1.2, -41)]
        for z, t in (path[len(zs) - 1 :] if name == 'Door' else path)
      ],
      m['seal'],
      trim,
      s < 0,
    )
    seam(
      'Flock' + name + k,
      [flank(s, z, t, -1) for z, t in path],
      8 if name == 'Quarter' else 6,
      m['gasket'],
      glass,
    )
    seam(
      'EdgeTrim' + name + k,
      [flank(s, z, t, -34) for z, t in (path[len(zs) - 1 :] if name == 'Door' else path)],
      10.5,
      m['trim'],
      trim,
    )
    if name == 'Quarter':
      # A large black ceramic frit behind which the quarter light is bonded.
      for j in (0, 1):
        seam(
          'Frit' + k + str(j),
          [flank(s, z, curve(table, z)[j], -7) for z in zs],
          13,
          m['gloss'],
          parent,
        )
    else:
      skin(
        'Triangle' + k,
        [[flank(s, z, t, 0.2) for t in span(z)] for z in run(a, -413, 16)],
        m['seal'],
        panel,
        s < 0,
      )
      seam('Runner' + k, [flank(s, -413, t) for t in span(-413)], 6, m['dry'], panel)


def roof(parent, trim, m):
  roofZ = sorted({*run(-76, 617, 37), 277})
  for i in (-1, 0, 1):

    def panel(z, i=i):
      w = curve(PROFILE, z)[1]
      edge = 149 / w
      return run(*((-1, -edge), (-edge, edge), (edge, 1))[i + 1], 20)

    skin(
      'Roof' + str(i),
      [[arc(z, x) for x in panel(z)] for z in roofZ],
      m['weave' if i else 'coat'],
      parent,
      True,
    )
  skin('Ceiling', [[arc(z, x, -33) for x in run(-1, 1, 43)] for z in roofZ], m['fabric'], trim)
  for s in (-1, 1):
    seam('Bond' + str(s), [arc(z, s) for z in roofZ], 3, m['gasket'], parent)
    seam('Lining' + str(s), [arc(z, 0.971 * s, -23) for z in roofZ], 28, m['fabric'], trim)


def panes(parent, trim, m):
  # An opaque edge print separates the glass margins and the painted
  # roof rail. Leave a clear opening from the player's existing eye.
  for key, a, b in (('Shield', -730, -76), ('Backlight', 617, 1563)):
    zs = run(a, b, 49)

    def margin(t):
      return 0.965 - 0.023 * t**10 - 0.024 * (1 - t) ** 16

    def row(z, a=a, b=b):
      u = margin((z - a) / (b - a))
      return [arc(z, x, -2) for x in run(-u, u, 55)]

    skin(key, [row(z) for z in zs], m['glass'], parent, True)
    for s in (-1, 1):
      outer = []
      for z in zs:
        v = margin((z - a) / (b - a))
        outer.append([arc(z, x * s, h) for x, h in ((v - 0.004, -2), (v, 0.6), (1, 0))])
      skin(key + 'Print' + str(s), outer, m['gloss'], parent, s > 0)
      seam(key + 'Seal' + str(s), [r[-1] for r in outer], 3.2, m['gasket'], parent)
      seam(key + 'Liner' + str(s), [arc(z, s * 0.986, -15) for z in zs], 22, m['seat'], trim)
    for z, d in ((a, 1), (b, -1)):
      xs = run(-1, 1, 55)
      skin(
        key + 'Band' + str(d),
        [[arc(z + d * v, x, 0) for x in xs] for v in run(0, 26 if z != b or b > 0 else 65, 5)],
        m['gloss'],
        parent,
        d > 0,
      )
      seam(key + 'Joint' + str(d), [arc(z, x, 0) for x in xs], 3.5, m['gasket'], parent)
      seam(key + 'Pad' + str(d), [arc(z, x, -21) for x in xs], 24, m['trim'], trim)


def glasshouse(waist, trim, doors, m):
  parent = mount('Greenhouse', parent=waist)
  tint(m['glass'], 0.308)
  roof(parent, trim, m)
  panes(parent, trim, m)
  for s, k in ((-1, 'L'), (1, 'R')):
    side(parent, trim, doors[k], m, s, k)
  skin(
    'WiperBay',
    [[arc(z, u) for u in run(-1, 1, 63)] for z in run(-816, -730, 15)],
    m['dry'],
    parent,
    True,
  )
