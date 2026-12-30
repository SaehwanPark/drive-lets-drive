"""Four closed wheel houses with two very different inlets.

The inner lip is a seam with the nose or with the engine deck. The other
edge follows the actual steering envelope, then turns down into the fence.
"""

from functools import lru_cache
from math import cos, pi, sin, sqrt

from flugplatz.form import pair, print_on
from meuspath.form import curve, ease, run, seam, skin

# Station, inner edge height, crest height, outside width, inner edge x.
BOW = [
  (-2450, 192, 220, 782, 435),
  (-2439, 227, 261, 804, 435),
  (-2400, 265, 340, 841, 435),
  (-2340, 305, 425, 870, 435),
  (-2250, 346, 511, 889, 435),
  (-2110, 404, 613, 908, 435),
  (-1950, 462, 698, 922, 435),
  (-1838, 501, 736, 928, 435),
  (-1670, 557, 782, 932, 435),
  (-1520, 591, 802, 934, 435),
  (-1439, 606, 806, 935, 435),
  (-1350, 616, 802, 936, 435),
  (-1210, 618, 783, 938, 435),
  (-1042, 589, 722, 940, 435),
  (-873, 544, 642, 944, 449),
  (-649, 502, 585, 946, 602),
  (-431, 479, 537, 946, 808),
  (-334, 451, 511, 945, 913),
]
AFT = [
  (595, 410, 685, 893, 548),
  (639, 413, 712, 903, 548),
  (776, 427, 738, 915, 548),
  (1010, 439, 765, 927, 548),
  (1250, 448, 791, 931, 548),
  (1443, 440, 798, 935, 548),
  (1550, 430, 796, 936, 548),
  (1710, 406, 777, 940, 548),
  (1890, 375, 741, 943, 548),
  (2048, 347, 707, 946, 548),
  (2125, 330, 679, 946, 548),
]
# side fence ordinates. The rear tyre can be seen from behind.
CUT = [
  (-2450, 93),
  (-2355, 93),
  (-1953, 122),
  (-1838, 146),
  (-1042, 125),
  (-923, 107),
  (-500, 111),
  (-334, 119),
  (595, 182),
  (964, 142),
  (1115, 138),
  (1885, 163),
  (2032, 181),
  (2125, 182),
]
U = sorted(
  set(run(0, 1, 32) + [0.027, 0.07, 0.13, 0.21, 0.32, 0.47, 0.64, 0.78, 0.89, 0.95, 0.982, 0.995])
)
RIMS = [(-1440, 398), (1500, 385)]


def base(z):
  return curve(CUT, z)[0]


@lru_cache(maxsize=2048)
def station(z):
  y, h, w, x = curve(BOW if z < 0 else AFT, z)
  spread = min(1, (w - x) / 367)
  axle, r = RIMS[z > 0]
  d = z - axle
  arch = abs(d) < r + 0.000001
  edge = 386 + sqrt(max(0, r * r - d * d)) if arch else base(z)
  edge = min(h - 8, edge)
  # The front surface rolls over across a narrow central valley. On the
  # rear pod the inside wall is considerably steeper, above a radiator.
  inner = 0 if z < 0 else 1
  t = max(0, 1 - abs(d) / 480)
  q = h - y
  v = h - edge
  return [
    (0, x, y),
    (0.027, x + (8 * spread if not inner else 1.1), y + q * 0.038),
    (0.07, x + (21 * spread if not inner else 2.3), y + q * 0.165),
    (0.13, x + (37 * spread if not inner else 5), y + q * 0.411),
    (0.21, x + (69 * spread if not inner else 11), y + q * 0.718),
    (0.32, x + (111 * spread if not inner else 34), y + q * 0.889),
    (0.47, x + 0.421 * (w - x), h - q * 0.023),
    (0.64, x + 0.646 * (w - x), h),
    (0.78, x + 0.825 * (w - x), h - v * 0.033),
    (0.89, w - spread * (27 if q > 70 else 25), h - v * 0.162),
    (0.95, w - 6 * spread - t * 3, h - v * 0.398),
    (0.982, w - spread, h - v * 0.724),
    (1, w, edge),
  ]


def pod(s, z, u, delta=0):
  x, y = curve(station(z), u)
  # Narrow the aft point of the front triangle, keeping the top and
  # the inside fence visible when looking down into the side channel.
  if z < -1838:
    retreat = ease(-1838, -2450, z)
    z += (31 * u * u + 64 * u**6) * retreat
  if z > 1885:
    z -= 50 * ease(1885, 2125, z) * u
  return s * (x + delta * (u - 0.365) * 1.49), y + delta * (1 - ease(0.71, 1, u)), z


def shell(name, s, grid, paints, p, parent, flip):
  """Share the actual vertices at ink cuts to keep the clear-coat normal."""
  obj = skin(name, grid, paints[0], parent, flip=flip)
  for mat in paints[1:]:
    obj.data.materials.append(mat)
  for poly in obj.data.polygons:
    i, j = divmod(poly.index, len(grid[0]) - 1)
    poly.material_index = p(i, j)


def front_edge(t, u):
  end = -2288 + 344 * ease(0.02, 1, u) + 104 * ease(0.85, 0.984, u)
  return curve(
    [(0, -2450), (1, end - 67), (2, end - 35), (3, end - 11), (4, end), (5, -1838.08)], t
  )[0]


def band(s, k, parent, m):
  # Diagonal white and ember flash on either side of the black blank.
  rows = run(0, 1, 21)[:-1] + run(1, 2, 3)[:-1] + run(2, 3, 3)[:-1] + [3] + run(4, 5, 11)
  grid = [[pod(s, front_edge(t, u), u) for u in U] for t in rows]

  def paint(i, j):
    return (0, 1, 1, 2, 3)[min(4, int(rows[i]))]

  shell('Blank' + k, s, grid, [m['carbon'], m['ice'], m['flame'], m['coat']], paint, parent, s > 0)

  # Embossed retainers in the very shallow service seam on the blank.
  def marking(u, v):
    x, y, z = pod(s, -2416 + v * 0.54, 0.637 - s * u / 726)
    return x, y + 1.9, z - 2.15

  print_on('NoseLogo' + k, 'EVO', marking, 36, m['ice'], parent, 0.146, 0.159, 1.1)
  for i in range(2):
    seam(
      'NameBand' + k + str(i),
      [marking(t, -32 - i * 9) for t in run(-61, 67, 32)],
      2.2,
      m['flame' if i else 'ice'],
      parent,
      5,
    )
  seam(
    'CoverBead' + k,
    [pod(s, -2427, u, 1.4) for u in run(0.023, 0.44, 18)],
    1.54,
    m['tray'],
    parent,
    6,
  )
  for j, u in enumerate((0.111, 0.25, 0.4)):
    x, y, z = pod(s, -2426, u, 1.5)
    seam('Dzus' + k + str(j), [(x, y, z), (x, y + 2, z - 3)], 3.5, m['lip'], parent, 8)


def arch(name, s, k, axle, r, parent, m):
  f = s > 0
  fore = name == 'Bow'
  a, b = axle - r, axle + r
  # The wheel cut is parameterised by angle to concentrate sections near
  # the two tangents. Lower return surfaces extend down to the sill.
  rim = [axle - r * cos(t) for t in run(0, pi, 68)]
  lead = [] if fore else run(595, a - 0.08, 22)[:-1]
  tail = run(b + 0.08, -334 if fore else 2125, 37 if fore else 14)
  sections = lead + [a - 0.08] + rim + [b + 0.08] + tail[1:]
  grid = [[pod(s, z, u) for u in U] for z in sections]

  # At the exact ends, the two sections only differ near the outer edge.
  # Keep a small station gap to form the vertical returns without folded faces.
  def finish(i, j):
    if not fore:
      z = sections[i]
      if z >= 1998 or z >= 1885 and U[j] > 0.89:
        return 1
      if z >= 1987:
        return 2
    return 0

  shell(name + 'Shell' + k, s, grid, [m['coat'], m['carbon'], m['flame']], finish, parent, f)
  lip = [pod(s, z, 1) for z in [a - 0.08, *rim, b + 0.08]]
  skin(
    name + 'Edge' + k,
    [[pt, (pt[0] - s * 9, pt[1] - 1.5, pt[2]), (pt[0] - s * 16, pt[1] - 3.8, pt[2])] for pt in lip],
    m['carbon'],
    parent,
    both=True,
  )
  seam(name + 'Cut' + k, lip, 1.61, m['tray'], parent, 7)
  # Inner tub leaves room for maximum steering plus 40 mm of jounce.
  inner = 444 if fore else 589
  wall = []
  for i, p in enumerate(lip):
    x, y, z = p
    limit = (
      inner
      if i in (0, len(lip) - 1)
      else inner + (179 if fore else 35) * sin(pi * (i - 1) / (len(lip) - 3)) ** 2
    )
    wall.append([(x - s * 13, y - 3, z), (s * 763, y - 6, z), (s * limit, y - 11, z)])
  skin(name + 'UnderLip' + k, wall, m['well'], parent, both=True)
  sep = [(s * inner, base(axle) + 9, axle - r), (s * inner, base(axle) + 9, axle + r)]
  skin(
    name + 'Inside' + k,
    [
      [sep[0], (s * inner, 498 if fore else 451, a)],
      [sep[1], (s * inner, 501 if fore else 371, b)],
    ],
    m['well'],
    parent,
    both=True,
  )
  if not fore:

    def stripe(u, d):
      return pod(s, 953 + 291 * ease(0.08, 0.958, u) + d, u, 2.4)

    for i, (a0, b0, mat) in enumerate(((0, 69, 'ice'), (82, 102, 'flame'))):
      skin(
        'Stream' + k + str(i),
        [[stripe(u, d) for u in U] for d in run(a0, b0, 7)],
        m[mat],
        parent,
        both=True,
      )

    # Use the same rolling lower line as on the door, with a dark return
    # to the sill at the rear tyre. A fine seam continues up to the ridge.
    def flank(z, h, d):
      u = 0.95
      a, b = 0.861, 1
      for _ in range(13):
        u = (a + b) * 0.5
        if pod(s, z, u)[1] > h:
          a = u
        else:
          b = u
      x, y, z0 = pod(s, z, u)
      return x + s * d, y, z0

    for i, (v0, v1, mat) in enumerate(
      ((0, 1, 'ink'), (1, 1.094, 'flame'), (1.1, 1.38, 'mint'), (1.388, 1.469, 'ice'))
    ):
      skin(
        'LowerSweep' + k + str(i),
        [
          [
            flank(z, base(z) + 0.2 + (158 + 42 * ease(608, 1117, z)) * v, 2.2)
            for v in run(v0, v1, 8)
          ]
          for z in run(597, 1114, 26)
        ],
        m[mat],
        parent,
        both=True,
      )
    seam('CrossSeam' + k, [pod(s, 894, u, 1) for u in run(0, 1, 52)], 1.43, m['mint'], parent)
    return
  # A black fence runs obliquely behind the driver's headlight cover.
  end = grid[-1]
  skin(
    'Furl' + k,
    [end, [(s * 912, 119 + (y - 119) * 0.91, z - 23) for _, y, z in end]],
    m['tray'],
    parent,
    both=True,
  )
  pts = [pod(s, z, 0.0) for z in tail]
  skin('InnerFence' + k, [[p, (p[0], base(p[2]), p[2])] for p in pts], m['tray'], parent, both=True)
  skin(
    'LowerFence' + k,
    [[pod(s, z, 1), (s * curve(BOW, z)[3], base(z) - 1, z)] for z in tail],
    m['tray'],
    parent,
    both=True,
  )


def housings(front, rear, m):
  for s, k in pair():
    band(s, k, front, m)
    arch('Bow', s, k, *RIMS[0], front, m)
    arch('Stern', s, k, *RIMS[1], rear, m)
