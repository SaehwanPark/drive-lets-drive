"""Visual packaging, not a second drivetrain.

The separate front drives, spur-coupled crank starter and shaft-mounted
turbo machine follow the published layout. Bracket stations, casing sizes,
tube runs and the parts hidden by the two heat shields are inferred.
"""

from math import cos, pi, sin, tau

from flugplatz.form import billet, pair, path
from kit import lathe, mount
from meuspath.form import boxpath, molded, run, seam, xyz


def can(name, c, profile, mat, par, axis=2):
  lathe(name, [(q * 0.001, r * 0.001) for q, r in profile], mat, par, axis, xyz(c), 40)


def mountings(front, par, m):
  tag = 'F' if front else 'R'
  z = -1310 if front else 1410
  for s, k in pair():
    side = tag + k
    billet('UnderRail' + side, (s * 331, 140, z - 11), (48, 64, 588), m['mg'], par, 10)
    billet('UpperRail' + side, (s * 369, 365, z), (58, 62, 485), m['mg'], par, 12)
    billet('ToeRack' + side, (s * 356, 275, z + 189), (131, 36, 42), m['mg'], par, 13)
    for j, d in enumerate((-1, 1)):
      seam(
        'CrossMember' + side + str(j),
        [(0, 145, z + 242 * d), (s * 327, 145, z + 242 * d), (s * 374, 349, z + 217 * d)],
        27,
        m['tray'],
        par,
      )
      seam(
        'Brace' + side + str(j),
        [
          (s * 369, 365, z + 193 * d),
          (s * 403, 388 if front else 525, z + (136 if front else -59)),
        ],
        16,
        m['mg'],
        par,
      )


def battery(par, m):
  # A closed cover in the spine. Leave the foot boxes either side of it.
  billet('StorageSpine', (0, 164, -82), (196, 138, 1186), m['tray'], par, 20)
  billet('StorageEnd', (0, 218, 583), (732, 248, 146), m['mg'], par, 16)
  for s, k in pair():
    seam('PowerRail' + k, [(s * 45, 194, 604), (s * 45, 194, -768)], 13.5, m['hi'], par)
    for i in range(3):
      billet(
        'Protection' + k + str(i), (s * (149 + 72 * i), 347, 585), (50, 34, 74), m['under'], par, 9
      )


def motors(par, m):
  for s, k in pair():
    # Independent transverse machines. The reduction case carries the
    # halfshaft higher, on the existing axle line.
    a = (s * 146, 253, -1382)
    can(
      'FrontMotor' + k,
      a,
      [
        (s * x, r)
        for x, r in [
          (-126, 9),
          (-126, 76),
          (-103, 99),
          (96, 99),
          (104, 112),
          (124, 104),
          (129, 24),
          (103, 9),
        ]
      ],
      m['mg'],
      par,
      0,
    )
    for j, x in enumerate([-98, -87, -23, 42, 56, 75]):
      can(
        'CoolingBand' + k + str(j),
        a,
        [(s * (x + d), r) for d, r in [(0, 96), (2, 103), (7, 103), (10, 96)]],
        m['mach'],
        par,
        0,
      )
    rows = []
    for x in (258, 264, 281, 312, 326):
      rows.append(
        [(s * x, 281 + h, -1345 + t) for t, h in boxpath(0, 0, 133, 139 if x < 312 else 127, 82)]
      )
    molded('Reduction' + k, rows, m['mg'], par)
    can(
      'OutputCover' + k,
      (0, 348, -1310),
      [(s * x, r) for x, r in [(314, 19), (322, 80), (336, 72), (339, 19)]],
      m['pipe'],
      par,
      0,
    )
    billet('PowerStage' + k, (s * 162, 286, -1081), (281, 136, 154), m['wax'], par, 18)
    for j in range(7):
      billet(
        'InverterSink' + k + str(j), (s * 162, 354, -1141 + 20 * j), (224, 11, 8), m['mg'], par, 3
      )
    for i, d in enumerate([-25, 25]):
      seam(
        'Phase' + k + str(i),
        path(
          [
            (s * (117 + d), 287, -1289),
            (s * (110 + d), 303, -1236),
            (s * (188 + d), 322, -1194),
            (s * (176 + d), 313, -1140),
          ]
        ),
        9.1,
        m['hi'],
        par,
      )
    seam(
      'FrontLink' + k,
      path([(s * 177, 246, -1048), (s * 128, 192, -965), (s * 46, 184, -855), (s * 45, 194, -725)]),
      13,
      m['hi'],
      par,
    )


def bank(s, k, par, m):
  rows = []
  for z in [696, 717, 781, 1188, 1215]:
    row = [(s * x, y, z) for x, y in [(46, 239), (291, 421), (291, 473), (175, 565), (4, 356)]]
    rows.append(row)
  molded('Bank' + k, rows, m['mg'], par, 6)
  billet(
    'CamChest' + k, (s * 245, 505, 943), (158, 85, 545), m['tray'], par, 21, (0, 0, -s * pi / 4)
  )
  for j, z in enumerate((778, 940, 1102)):
    billet(
      'Igniter' + k + str(j), (s * 278, 542, z), (57, 45, 38), m['wax'], par, 7, (0, 0, -s * 0.785)
    )
    seam(
      'Conduit' + k + str(j),
      [(s * 278, 542, z), (s * 324, 571, z - 9), (s * 323, 589, z - 41)],
      6.2,
      m['core'],
      par,
    )
    seam(
      'Primary' + k + str(j),
      path(
        [
          (s * 262, 413, z),
          (s * (314 + 25 * j), 381, z + 38),
          (s * (319 + 12 * j), 448, z + 87),
          (s * (289 - 12 * j), 453 + 17 * j, 1150),
          (s * 137, 485, 1221),
          (s * 61, 465, 1238),
        ]
      ),
      22.6,
      m['hot'],
      par,
    )
    seam(
      'Runner' + k + str(j),
      path([(s * 164, 528, z), (s * 156, 594, z), (s * 107, 624, z)]),
      32,
      m['tray'],
      par,
    )
  seam('BankBus' + k, [(s * 323, 589, 698), (s * 325, 589, 1114)], 8, m['under'], par)
  billet(
    'AirCassette' + k, (s * 339, 644, 845), (148, 98, 286), m['carbon'], par, 22, (0, 0, -s * 0.287)
  )
  seam(
    'CompressorFeed' + k,
    path([(s * 338, 614, 735), (s * 261, 584, 667), (s * 137, 552, 669), (s * 33, 484, 675)]),
    38,
    m['under'],
    par,
  )


def turbo(par, m):
  c = (0, 477, 0)
  can('ThroughShaft', c, [(662, 1), (662, 17), (1252, 17), (1252, 1)], m['pipe'], par)
  can(
    'TurboMachine',
    c,
    [(773, 16), (784, 54), (812, 64), (1051, 64), (1077, 53), (1077, 16)],
    m['mg'],
    par,
  )
  for j, z in enumerate((825, 853, 1047)):
    can('Stator' + str(j), c, [(z, 62), (z, 68), (z + 9, 68), (z + 11, 62)], m['core'], par)
  for label, z, d, mat in [('Compressor', 717, -1, 'mach'), ('Turbine', 1219, 1, 'hot')]:
    can(
      label,
      c,
      [
        (z + d * x, r)
        for x, r in [(-64, 13), (-56, 51), (-31, 89), (12, 87), (36, 67), (47, 42), (47, 15)]
      ],
      m[mat],
      par,
    )
    seam(
      'Scroll' + label,
      [(r * cos(d * t), 477 + r * sin(d * t), z) for t in run(0, tau, 43) for r in [83 + 4 * t]],
      26,
      m[mat],
      par,
    )
  billet('Plenum', (0, 648, 952), (309, 116, 423), m['carbon'], par, 38)
  seam('ChargePipe', [(0, 555, 717), (0, 640, 716), (0, 648, 785)], 37, m['wax'], par)


def hybrid(par, m):
  group = mount('Machines', parent=par)
  for front in (True, False):
    mountings(front, group, m)
  battery(group, m)
  motors(group, m)
  billet('Sump', (0, 201, 926), (273, 201, 514), m['mg'], group, 22)
  billet('Crankcase', (0, 306, 925), (267, 124, 534), m['pipe'], group, 16)
  can(
    'CrankMachine',
    (238, 265, 0),
    [(703, 9), (703, 83), (729, 94), (973, 94), (1004, 72), (1004, 9)],
    m['mg'],
    group,
  )
  can(
    'SpurHousing',
    (238, 265, 0),
    [(975, 5), (976, 106), (1008, 106), (1024, 85), (1024, 5)],
    m['mach'],
    group,
  )
  for s, k in pair():
    bank(s, k, group, m)
  turbo(group, m)
  can(
    'Gearcase',
    (0, 309, 0),
    [(1120, 1), (1120, 153), (1237, 182), (1396, 169), (1680, 132), (1821, 89), (1821, 1)],
    m['mg'],
    group,
  )
  for j, z in enumerate((1219, 1241, 1389, 1519, 1582, 1644)):
    h = 181 if j < 3 else 151
    can(
      'GearRib' + str(j),
      (0, 309, 0),
      [(z, h - 21), (z, h + 5), (z + 6, h + 6), (z + 13, h - 20)],
      m['mach'],
      group,
    )
