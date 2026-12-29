"""Wraparound fascia and centre air outlets.

Both monitors are mounted to the fascia rather than the wheel. Positions
and screen graphics are our own, the general layout follows the race-day
cabin and road-car detail photographs in the reference sheet.
"""

from flugplatz.form import billet, pair, path
from kit import mount
from meuspath.form import boxpath, curve, ease, molded, run, seam, skin, xyz

from .drive import can


def scuttle(p, m):
  # Broad padded top ahead of both seats. The forward edge meets the
  # scuttle trough deep under the base of the windshield. There is an
  # opening around the steering column with a separate lower shelf.
  section = [
    (0, 606, -890, 687),
    (1, 603, -879, 713),
    (2, 607, -836, 716),
    (3, 615, -764, 713),
    (4, 621, -666, 699),
    (5, 624, -602, 680),
    (6, 624, -576, 655),
    (7, 625, -570, 608),
    (8, 621, -597, 567),
    (9, 593, -631, 550),
    (10, 584, -692, 528),
    (11, 565, -792, 543),
  ]

  def face(x, t, d=0):
    w, z, y = curve(section, t)
    pod = ease(-0.838, -0.65, x) * ease(-0.096, -0.341, x)
    arch = ease(1.65, 6.4, t)
    a = 0.8 * x**2 + 0.2 * x**6
    return w * x, y + 10 * a - 46 * arch * pod + d, z + 21 * x**2 + 39 * x**4 - 87 * arch * pod

  row = run(-1, 1, 83)
  molded('Fascia', [[face(x, t) for t in run(0, 11, 47)] for x in row], m['hide'], p)
  for j, x in enumerate((0.428, 0.935, -0.953)):
    seam('FrenchSeam' + str(j), [face(x, t, 0.83) for t in run(2.3, 8.47, 33)], 0.96, m['frost'], p)
    seam(
      'Topstitch' + str(j),
      [face(x + 0.008, t, 0.77) for t in run(2.3, 8.47, 33)],
      0.94,
      m['cord'],
      p,
    )
  # Broad demister slot and two smaller ones for the foot of the A post.
  for s, k in pair():
    skin(
      'Demist' + k,
      [[face(s * x, t, 1.13) for x in run(0.065, 0.675, 39)] for t in run(2.321, 2.783, 7)],
      m['under'],
      p,
      both=True,
    )
    for j in range(3):
      seam(
        'FinDash' + k + str(j),
        [face(s * x, 2.4 + j * 0.157, 1.55) for x in run(0.067, 0.673, 35)],
        1.21,
        m['mg'],
        p,
      )
    for j in range(5):
      seam(
        'AirDash' + k + str(j),
        [face(s * x, 3.478 + 0.109 * j, 1.45) for x in run(0.835, 0.906, 12)],
        2.23,
        m['wax'],
        p,
      )
  skin(
    'KneeReturn',
    [[face(x, t, -1.73) for x in row] for t in run(8.55, 10.9, 15)],
    m['carbon'],
    p,
    both=True,
  )
  skin(
    'KneeBox',
    [
      [(x, y, z + 11 * (x / 486) ** 2) for x in run(36, 571, 15)]
      for z, y in path(
        [(-671, 577), (-648, 546), (-673, 485), (-711, 454), (-773, 444), (-806, 462)]
      )
    ],
    m['tray'],
    p,
    both=True,
  )


def lip(p, m):
  # Recessed shelf below the left display with the pair of turquoise
  # switches and a right-hand red reset. The centre accepts the column.
  rows = []
  for x in run(-552, -107, 55):
    f = ease(-532, -446, x) * ease(-110, -167, x)
    v = 53 * (1 - f) + 10 * ((x + 308) / 222) ** 2
    rows.append(
      [
        (x, y + v, z - 4 * (1 - f))
        for y, z in [
          (535, -721),
          (572, -665),
          (589, -637),
          (591, -558),
          (588, -535),
          (579, -531),
          (536, -553),
          (521, -581),
          (509, -637),
        ]
      ]
    )
  molded('InstrumentShelf', rows, m['carbon'], p)
  seam('EdgeShelf', [row[4] for row in rows], 2.4, m['mach'], p)
  billet('Keywell', (-505, 653, -573), (107, 57, 73), m['wax'], p, 18, (-0.223, 0.143, 0))
  for i, x in enumerate((-528, -488)):
    can(
      'Adjustment' + str(i),
      (x, 649, -541),
      [(-4, 1), (-4, 16), (4, 16), (6, 13), (6, 0.5)],
      m['mach'],
      p,
    )
    can(
      'MapSelect' + str(i),
      (x, 649, -535),
      [(1, 0.5), (1, 13), (11, 12), (13, 10), (13, 0.5)],
      m['core'],
      p,
    )
    seam('SwitchIndex' + str(i), [(x - 6, 642, -521), (x + 4, 658, -521)], 1.6, m['frost'], p)
  for i, x in enumerate((-439, -177)):
    z = -555
    can(
      'PushCollar' + str(i),
      (x, 596, z),
      [(-5, 1), (-5, 15), (3, 16), (5, 14), (5, 1)],
      m['mach'],
      p,
      1,
    )
    can(
      'PushContact' + str(i),
      (x, 601, z),
      [(-1, 0.5), (-1, 12), (3, 12), (4, 10), (4, 1)],
      m['ringLight'],
      p,
      1,
    )


def ducts(p, m):
  # Shared casting, independent gimbal and thumb tabs.
  skin(
    'CenterBridge',
    [
      [(x, y, z) for x, y in boxpath(0, -35, w, h, r, steps=6)]
      for z, w, h, r in [
        (-132, 146, 93, 36),
        (-71, 132, 86, 27),
        (-48, 120, 87, 23),
        (-29, 119, 84, 18),
        (-15, 115, 82, 15),
        (-11, 101, 79, 12),
      ]
    ],
    m['mg'],
    p,
    wrap=True,
    both=True,
  )
  for s, k in pair():

    def loop(w, h, r, z, s=s):
      return [(x, y, z) for x, y in boxpath(s * 51, -83, w, h, r, steps=6)]

    skin(
      'AirOutlet' + k,
      [
        loop(48, 26, 10, -69),
        loop(51, 29, 11, -14),
        loop(50, 27, 10, 6),
        loop(47, 25, 9, 8),
        loop(42, 21, 7, 8.21),
        loop(40, 20, 6, 6),
        loop(40, 20, 6, -33),
      ],
      m['silver'],
      p,
      wrap=True,
      both=True,
    )
    skin(
      'OutletSleeve' + k,
      [loop(40.4, 20.4, 6.3, 7.4), loop(38, 18, 5.6, 6.6), loop(37, 17.6, 5, -26)],
      m['wax'],
      p,
      wrap=True,
      both=True,
    )
    molded('OutletInner' + k, [loop(39, 19, 5, -29), loop(39, 19, 5, -22)], m['darken'], p)
    for n in range(5):
      billet(
        'SelectorFin' + k + str(n),
        (s * 51, -83 + 7.2 * (n - 2), -14),
        (74, 1.7, 14),
        m['tray'],
        p,
        0,
        (-0.185, 0, 0),
      )
    billet('OutletThumb' + k, (s * 51, -83, 1), (22, 9, 19), m['mg'], p, 2.4)
    billet('GripChrome' + k, (s * 51, -83, 11), (20, 3, 2.4), m['frost'], p, 0.94)
    for n in range(6):
      billet('Serration' + k + str(n), (s * 51 - 7.5 + 3 * n, -78, 7), (1, 1, 6), m['silver'], p)


def fascia(trim, m):
  p = mount('InstrumentPanel', parent=trim)
  scuttle(p, m)
  lip(p, m)
  console = mount('DataTerminal', xyz((0, 620, -491)), p)
  # Local X points across the dash towards the passenger. The terminal
  # faces the driver, pitched up towards the sightline.
  console.rotation_euler = (-0.246, 0, -0.368)
  ducts(console, m)
  return console
