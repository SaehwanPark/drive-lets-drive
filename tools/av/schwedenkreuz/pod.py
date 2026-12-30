"""Straight rocker, diagonal number fence and two levels of cooling channels."""

from functools import lru_cache

from flugplatz.form import billet, pair, print_on
from kit import mount
from meuspath.form import curve, ease, molded, run, seam, skin

from .arches import U, pod
from .number import nineteen

# The exposed channel is deliberately pinched far inboard of the numbers.
# z, x at door bottom, y, maximum width, crest, lowest point of return
SIDE = [
  (-1118, 411, 571, 427, 580, 113),
  (-997, 438, 550, 462, 556, 136),
  (-742, 473, 493, 506, 501, 138),
  (-540, 482, 479, 562, 491, 181),
  (-396, 480, 476, 624, 497, 208),
  (-310, 477, 478, 672, 534, 211),
  (-165, 470, 497, 756, 576, 214),
  (-24, 466, 525, 819, 596, 210),
  (147, 480, 540, 859, 605, 214),
  (352, 492, 538, 879, 602, 216),
  (495, 527, 477, 897, 579, 207),
  (595, 544, 408, 911, 554, 197),
  (819, 547, 392, 925, 510, 185),
  (1020, 550, 416, 930, 475, 172),
  (1112, 547, 419, 930, 446, 158),
]

PANEL = sorted(
  set(run(0, 1, 26) + [0.086, 0.212, 0.315, 0.383, 0.449, 0.578, 0.636, 0.723, 0.806, 0.904, 0.966])
)


@lru_cache(maxsize=320)
def section(z):
  xi, y, w, h, b = curve(SIDE, z)

  def step(f):
    return xi + f * (w - xi)

  deep = ease(-555, -301, z) * ease(810, 404, z)
  return [
    (0, xi, y),
    (0.086, step(0.117), y + (h - y) * 0.13),
    (0.212, step(0.244), h - (h - y) * 0.24),
    (0.315, step(0.485), h - 4),
    (0.383, step(0.706), h),
    (0.449, step(0.913), h - 8),
    (0.578, step(0.993), h - 36),
    (0.636, w, h - 74),
    (0.723, step(0.954), h * 0.54 + b * 0.46),
    (0.806, step(0.833), h * 0.28 + b * 0.72),
    (0.904, step(0.51) - 106 * deep, h * 0.104 + b * 0.896),
    (0.966, step(0.216) - 90 * deep, b + 12),
    (1, xi - 27, b),
  ]


def flank(s, z, t, d=0):
  x, y = curve(section(z), t)
  return (
    s * (x + d * ease(0.34, 0.61, t)),
    y + d * (1 - ease(0.39, 0.63, t) - ease(0.723, 0.94, t)),
    z,
  )


def scoop(s, k, par, m):
  # A dropped inner channel, the outer rolled lip and the throat form one
  # continuous cut in the mould. Do not paint the hole onto the surface.
  for i, (a, b) in enumerate(((-1118, -294), (-294, 25), (25, 1112))):
    zs = run(a, b, round((b - a) / 18))
    if i != 1:
      skin(
        f'Flank{i}{k}',
        [[flank(s, z, t) for t in PANEL] for z in zs],
        m['coat'],
        par,
        flip=s > 0,
      )
    else:
      for j, ts in enumerate(([t for t in PANEL if t <= 0.315], [t for t in PANEL if t >= 0.578])):
        skin(
          f'Inlet{j}{k}',
          [[flank(s, z, t) for t in ts] for z in zs],
          m['coat'],
          par,
          flip=s > 0,
        )
  path = (
    [(z, 0.315) for z in run(-294, 25, 25)[:-1]]
    + [(25, t) for t in run(0.315, 0.578, 18)[:-1]]
    + [(z, 0.578) for z in run(25, -294, 25)[:-1]]
    + [(-294, t) for t in run(0.578, 0.315, 18)[:-1]]
  )
  throat = [[flank(s, z, t) for z, t in path]]
  for d, l in ((-6, 4), (-19, 33), (-72, 108)):
    throat.append([(p[0] + s * d, p[1] + d, p[2] + l) for p in throat[0]])
  skin('DuctTurn' + k, throat, m['tray'], par, wrap=True, both=True)
  seam('IntakeRoll' + k, [*throat[0], throat[0][0]], 3.19, m['mint'], par)
  for j, z in enumerate(run(-260, 16, 11)):
    pts = [flank(s, z, t) for t in run(0.32, 0.577, 14)]
    seam(
      'ChannelFin' + k + str(j),
      [(x - s * 21, y - 22, z0 + 19) for x, y, z0 in pts],
      2.15,
      m['lip'],
      par,
    )
  skin(
    'InletShadow' + k,
    [
      [
        (s * (abs(x) - 67), y - 66, q + 102)
        for x, y, q in [flank(s, z, t) for t in run(0.315, 0.578, 19)]
      ]
      for z in run(-295, 26, 22)
    ],
    m['void'],
    par,
    both=True,
  )
  # Two inset tonal lanes follow the ribs in the lower section of the door.
  for j, (a, b, mat) in enumerate(
    ((0.743, 0.756, 'ice'), (0.758, 0.799, 'mint'), (0.8, 0.814, 'flame'), (0.82, 0.94, 'ink'))
  ):
    skin(
      'Vein' + k + str(j),
      [[flank(s, z, t, 2.16) for t in run(a, b, 7)] for z in run(-388, 610, 57)],
      m[mat],
      par,
      both=True,
    )
  print_on(
    'SideName' + k,
    'PROTO',
    lambda u, v: flank(s, 302 - s * u, 0.675 - v / 1210, 3.7),
    71,
    m['ink'],
    par,
    0.182,
    0.147,
    1.084,
  )
  print_on(
    'SideType' + k,
    'V4   +   ERS',
    lambda u, v: flank(s, 291 - s * u, 0.723 - v / 1556, 3.21),
    27,
    m['ice'],
    par,
    0.132,
    0.128,
    1.11,
  )
  for j, z in enumerate((68, 537)):
    seam(
      'HullJoint' + k + str(j),
      [flank(s, z, t, 1) for t in run(0, 0.93, 55)],
      1.12,
      m['gasket'],
      par,
      6,
    )
    for i, t in enumerate((0.141, 0.519, 0.711)):
      seam(
        f'HullScrew{k}{j}_{i}',
        [flank(s, z + 12, t, o) for o in (0, 3.3)],
        3.8,
        m['mg'],
        par,
      )


def sill(s, k, par, m):
  # A fixed return under the narrow waist leaves the air an exit behind
  # the side number. The strip stays above the ground and behind the tyre.
  spans = [
    (-1031, 880, 89),
    (-966, 942, 88),
    (-392, 948, 84),
    (30, 949, 83),
    (534, 948, 86),
    (970, 937, 92),
    (1097, 863, 101),
  ]
  grid = []
  for z in run(-1031, 1097, 64):
    w, h = curve(spans, z)
    w = min(948, w)
    section = [
      (311, 101),
      (438, 113),
      (w - 89, h + 18),
      (w - 13, h + 8),
      (w, h + 3),
      (w, 46),
      (w - 4, 29),
      (w - 12, 28),
      (w - 18, 53),
      (w - 72, 63),
      (312, 61),
    ]
    grid.append([(s * x, y, z) for x, y in section])
  molded('FixedSkirt' + k, grid, m['carbon'], par)
  seam('Runner' + k, [(r[4][0], r[4][1] - 5, r[4][2]) for r in grid], 2, m['lip'], par)
  for i, z in enumerate((-911, -694, -384, 126, 605, 935)):
    x, y = curve(spans, z)
    x = min(948, x)
    billet('Skid' + k + str(i), (s * (x - 3), y - 20, z), (6, 11, 29), m['tray'], par, 1.2)
  # Close the centre tub under the opening without spanning the air gap.
  zs = run(-1040, 1108, 74)
  skin(
    'BellyTape' + k,
    [[flank(s, z, 0.81), (s * 633, 140, z), (s * 633, 90, z)] for z in run(-417, 966, 61)],
    m['tray'],
    par,
    both=True,
  )
  skin(
    'Spill' + k,
    [[flank(s, z, 1), (s * 411, 128, z), (s * 413, 92, z)] for z in zs],
    m['tray'],
    par,
    both=True,
  )
  inner = []
  for z in zs:
    x, y, _ = flank(s, z, 0)
    inner.append([(x, y, z), (s * 418, 324, z), (s * 416, 93, z)])
  skin('CellWall' + k, inner, m['well'], par, both=True)
  skin(
    'Downwash' + k,
    [[pod(s, z, 0), flank(s, z, 0)] for z in run(-1101, -944, 14)],
    m['tray'],
    par,
    both=True,
  )


def number(s, k, par, m):
  # The lower 350 mm of the panel are almost vertical. Placing the text
  # in world Y avoids stretching it through the highlight on the shoulder.
  def at(z, y, d=0):
    a, b = 0.89, 1
    for _ in range(15):
      t = (a + b) / 2
      if pod(s, z, t)[1] > y:
        a = t
      else:
        b = t
    x, _, z = pod(s, z, b)
    return x + s * d, y, z

  for i, (y, y1, z, z1, mat) in enumerate(
    (
      (134, 431, -885, -428, 'ice'),
      (433, 508, -885, -428, 'ink'),
      (133, 143, -1001, -890, 'flame'),
      (135, 144, -420, -343, 'flame'),
    )
  ):
    skin(
      'NumberSkin' + k + str(i),
      [[at(z0, v, 2.24) for v in run(y, y1, 18)] for z0 in run(z, z1, 20)],
      m[mat],
      par,
      both=True,
    )
  nineteen(
    'Start' + k,
    lambda u, v: at(-646 - s * u, 281 + v, 3.75),
    210,
    m['ink'],
    par,
    0.156,
    0.18,
  )
  print_on(
    'PanelText' + k,
    'EVOLUTION',
    lambda u, v: at(-656 - s * u, 473 + v, 3.82),
    32,
    m['ice'],
    par,
    0.132,
    0.141,
    1.18,
  )
  seam('PanelGap' + k, [pod(s, -912, t, 1.9) for t in run(0.055, 1, 46)], 1.41, m['dark'], par, 7)
  for i, z in enumerate((-982, -389)):
    for j, y in enumerate((159, 392)):
      seam(f'FenceScrew{k}{i}_{j}', [at(z, y, d) for d in (0, 3.1)], 4, m['dark'], par, 7)


def duct(s, k, par, m):
  # Front face of the rear wheel house. The scoop is set high above the
  # side body, cut into the casting ahead of the aft tyre.
  edge = [pod(s, 595, u) for u in U if 0.15 <= u <= 0.95]
  top = [(x, y - 5, z + 11) for x, y, z in edge]
  bottom = [(x, 483 + (y - 623) * 0.33, z + 26) for x, y, z in edge]
  skin('BrakePipe' + k, [[p, q] for p, q in zip(top, bottom)], m['void'], par, both=True)
  skin('BrakeInlet' + k, [edge, top], m['mint'], par, both=True)
  for j, p in enumerate(top[::3]):
    x, y, z = p
    if y > 559:
      seam('Guard' + k + str(j), [(x, 537, z - 2), (x, y, z - 2)], 1.56, m['mg'], par, 6)
  seam('ShoulderRim' + k, [pod(s, 595, u) for u in U], 2.53, m['mint'], par)
  # Complete the inboard lip past the radiator.
  skin(
    'SealDuct' + k,
    [[pod(s, z, 0), flank(s, z, 0)] for z in run(595, 1107, 27)],
    m['tray'],
    par,
    both=True,
  )
  # Access cover behind the front wheel crown.
  for i, (z, z1) in enumerate(((-1112, -1077), (-731, -700))):
    skin(
      'VentCut' + k + str(i),
      [[pod(s, t, u, 2.64) for u in run(0.294, 0.8, 28)] for t in run(z, z1, 5)],
      m['tray'],
      par,
      both=True,
    )
    seam(
      'SlotLip' + k + str(i),
      [pod(s, z1, u, 3) for u in run(0.294, 0.8, 23)],
      1.63,
      m['lip'],
      par,
      6,
    )
  for j, t in enumerate((0.304, 0.76)):
    seam(
      'Inspection' + k + str(j),
      [pod(s, z, t, 1) for z in run(-1082, -727, 24)],
      1.28,
      m['tray'],
      par,
      6,
    )


def side(waist, m):
  parent = mount('SideChannels', parent=waist)
  for s, k in pair():
    scoop(s, k, parent, m)
    sill(s, k, parent, m)
    number(s, k, parent, m)
    duct(s, k, parent, m)
