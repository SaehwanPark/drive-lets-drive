"""Load-bearing V4, one front machine and separate exhaust energy recovery.

From the open cover photos only the top of the turbine, shoulders of the
radiator packs, heat foil and pushrod hardware are known. The closed castings
and the paths through the monocoque are an inferred installation.
"""

from math import cos, pi, sin

from flugplatz.form import billet, pair, path
from galgenkopf.drive import can
from kit import mount
from meuspath.form import boxpath, molded, run, seam


def driveline(p, m):
  # One front transverse MGU with its reduction gear on the axle line.
  can(
    'FrontMGU',
    (0, 293, -1525),
    [(-198, 8), (-198, 88), (-182, 113), (-149, 123), (136, 123), (177, 105), (189, 91), (191, 8)],
    m['mg'],
    p,
    0,
  )
  billet('Inverter', (34, 273, -1728), (399, 148, 139), m['tray'], p, 24)
  can(
    'Reduction',
    (184, 315, -1440),
    [(-16, 5), (-15, 134), (31, 112), (109, 86), (111, 9)],
    m['clamp'],
    p,
    0,
  )
  for j, x in enumerate(run(-139, 117, 12)):
    can(
      'Stator' + str(j), (x, 293, -1525), [(-6, 112), (-6, 127), (5, 127), (5, 113)], m['lip'], p, 0
    )
  for j, x in enumerate((-77, 0, 77)):
    seam(
      'Phase' + str(j),
      path(
        [(x - 130, 342, -1616), (x - 148, 382, -1654), (x - 74, 389, -1722), (x - 65, 331, -1748)]
      ),
      10,
      m['hv'],
      p,
    )
  for s, k in pair():
    seam(
      'Supply' + k,
      path(
        [
          (s * 241, 301, -1688),
          (s * 259, 151, -1604),
          (s * 282, 123, -1263),
          (-271 + s * 24, 121, -1015),
          (-281 + s * 21, 144, -134),
        ]
      ),
      10.5,
      m['hv'],
      p,
    )
    billet('InboardBox' + k, (s * 282, 229, -1440), (87, 144, 342), m['carbon'], p, 14)
  # The seven-speed cassette narrows into the tail, above the tunnel.
  molded(
    'Cassette',
    [
      [(x, y, z) for x, y in boxpath(0, h, w, d, 22)]
      for z, h, w, d in (
        (1157, 305, 183, 142),
        (1315, 308, 162, 124),
        (1510, 310, 137, 113),
        (1712, 313, 112, 87),
        (1911, 304, 75, 60),
        (2040, 297, 62, 45),
      )
    ],
    m['mg'],
    p,
  )
  can(
    'DiffCase',
    (0, 315, 1500),
    [(-261, 5), (-261, 51), (-139, 108), (-77, 112), (109, 111), (243, 60), (243, 5)],
    m['clamp'],
    p,
    0,
  )
  for i in range(7):
    billet(
      'WebGear' + str(i),
      (0, 370 - i * 3, 1370 + i * 84),
      (258 - 18 * i, 91 - i * 5, 9),
      m['dark'],
      p,
      3,
    )


def banks(p, m):
  billet('Crankcase', (0, 238, 919), (307, 249, 532), m['clamp'], p, 24)
  can(
    'Flywheel',
    (0, 279, 1191),
    [(-89, 4), (-86, 139), (-24, 148), (42, 153), (63, 131), (67, 5)],
    m['mg'],
    p,
  )
  for s, k in pair():
    # The two cylinders in each bank share a pair of cam covers.
    billet('Bank' + k, (s * 181, 351, 917), (156, 228, 456), m['clamp'], p, 21, (0, 0, -s * pi / 4))
    billet(
      'CamCover' + k, (s * 244, 421, 917), (179, 64, 465), m['carbon'], p, 22, (0, 0, -s * pi / 4)
    )
    for j, dx in enumerate((-1, 1)):
      x = s * (244 + dx * 40)
      can(
        'Cam' + k + str(j),
        (x, 421 - dx * 40, 917),
        [(-247, 3), (-242, 31), (231, 29), (243, 3)],
        m['mg'],
        p,
      )
      z = 916 + dx * 108
      seam(
        'ExhaustRunner' + k + str(j),
        path(
          [
            (s * 221, 462, z),
            (s * 178, 515, z),
            (s * 116, 557, z + 43),
            (s * 83, 551, 998 + dx * 43),
          ]
        ),
        29,
        m['straw'],
        p,
        14,
      )
      seam(
        'ColdRunner' + k + str(j),
        path([(s * 185, 255, z), (s * 300, 273, z), (s * 345, 353, z), (s * 343, 432, 878)]),
        31,
        m['tray'],
        p,
        13,
      )
    for j in range(6):
      billet(
        'CoverBolt' + k + str(j),
        (s * 277, 442, 713 + j * 78),
        (14, 17, 15),
        m['nut'],
        p,
        4,
        (0, 0, -s * pi / 4),
      )
    # Independent coolers on the side of the tub. The two sides are
    # angled differently on the open car in the workshop.
    q = 402 if s < 0 else 464
    h = 333 if s < 0 else 355
    centre = s * 628
    tilt = -s * (0.418 if s < 0 else 0.331)
    rack = mount('Coolers' + k, (centre * 0.001, h * 0.001, q * 0.001), p)
    rack.rotation_euler.z = tilt
    billet('CoreCase' + k, (0, 0, 0), (322, 253, 97), m['mg'], rack, 15)
    billet('CoreFins' + k, (0, 0, -52), (298, 233, 7), m['well'], rack, 2)
    for j, x in enumerate(run(-143, 143, 26)):
      seam('Radiator' + k + str(j), [(x, -113, -58), (x, 114, -58)], 2.25, m['lip'], rack, 6)
    for j in range(3):
      billet('Strap' + k + str(j), (0, j * 84 - 84, -62), (310, 8, 7), m['mg'], rack, 2)
    seam(
      'Coolant' + k,
      path([(centre, h + 101, q), (s * 462, 426, 576), (s * 363, 384, 725), (s * 302, 333, 928)]),
      15,
      m['blue'],
      p,
    )
  billet('Firewall', (0, 418, 618), (875, 649, 27), m['carbon'], p, 10)
  billet('FoilPack', (0, 446, 639), (803, 524, 18), m['gold'], p, 7)
  for i, x in enumerate(run(-366, 366, 17)):
    seam(
      'FoilCrease' + str(i),
      [(x + 13 * sin(j * 1.62 + i * 4), 490 + j * 22, 648 + 2.7 * cos(j + i)) for j in range(10)],
      1.56,
      m['clamp'],
      p,
      6,
    )


def turbo(p, m):
  # The compressor and power turbine have separate shafts. There is no
  # electric machine attached to the crankshaft on this prototype.
  for x, y, z, key, r in ((-48, 553, 1012, 'Turbo', 89), (84, 529, 1170, 'Generator', 74)):
    c = (x, y, z)
    can(
      'Rotor' + key,
      c,
      [(-142, 4), (-141, 44), (-91, 61), (-49, 39), (43, 39), (71, 68), (131, 54), (132, 5)],
      m['lip'],
      p,
    )
    seam(
      'Volute' + key,
      [(x + r * cos(t), y + r * sin(t), z + 7 * t) for t in run(-pi * 0.4, pi * 1.58, 46)],
      28,
      m['exhaust'],
      p,
      16,
    )
    for i in (-1, 1):
      can(
        'Clamp' + key + str(i),
        c,
        [(i * a, b) for a, b in ((61, 38), (61, 78), (78, 76), (79, 36))],
        m['straw'],
        p,
      )
  for s, k in pair():
    seam(
      'Manifold' + k,
      path(
        [
          (s * 43, 523, 1136),
          (s * 112, 525, 1224),
          (s * 227, 462, 1324),
          (s * 286, 377, 1408),
          (s * 318, 369, 1496),
        ]
      ),
      46,
      m['exhaust'],
      p,
      18,
    )
    seam(
      'Sheath' + k,
      path([(s * 196, 519, 779), (s * 208, 511, 950), (s * 270, 463, 1133), (s * 293, 416, 1274)]),
      6,
      m['tray'],
      p,
    )
  seam(
    'ErsCable',
    path([(123, 550, 1161), (169, 601, 1105), (255, 563, 959), (354, 537, 773), (359, 579, 619)]),
    11,
    m['hv'],
    p,
  )


def mechanics(waist, m):
  p = mount('TurboHybrid', parent=waist)
  driveline(p, m)
  banks(p, m)
  turbo(p, m)
