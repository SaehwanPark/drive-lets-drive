"""Roof inlet, telemetry pad, fairing and the single central wing leg."""

from flugplatz.form import billet, pair, print_on, ribs
from kit import mount
from meuspath.form import boxpath, curve, ease, molded, run, seam, skin

from .bonnet import cover
from .canopy import ROOF


def intake(p, m):
  # The leading hoop overhangs the upper edge of the windshield.
  def inlet(z, x, y, w, h, e):
    return [(u, v, z) for u, v in boxpath(x, y, w, h, e, min(h * 0.93, e), 11)]

  lines = [
    (-561, 1007, 68, 32, 29),
    (-553, 1006, 77, 40, 34),
    (-513, 1006, 83, 43, 39),
    (-390, 1005, 92, 45, 46),
    (-241, 1001, 91, 48, 49),
    (-50, 994, 85, 50, 46),
    (210, 985, 71, 47, 43),
    (433, 957, 57, 59, 42),
    (547, 921, 34, 72, 30),
  ]
  keys = [(a, b, c, b + d, e) for a, b, c, d, e in lines]
  rows = []
  for z in run(-561, 547, 56):
    y, w, h, e = curve(keys, z)
    h = min(1050, h)
    if -534 < z < 498:
      # Keep the lower wall in the roof laminate. A deep continuation
      # of the forward hoop would pierce the headliner above the eyes.
      _, crown, _ = curve(ROOF, z)
      y = max(y, (crown - 8 + h) * 0.5)
    rows.append(inlet(z, 0, y, w, h - y, e))
  skin('ScoopFeed', rows, m['coat'], p, flip=False, wrap=True)
  # Recessed throat, radial return and an internal splitter.
  throat = [
    rows[0],
    inlet(-562, 0, 1007, 65, 29, 29),
    inlet(-557, 0, 1008, 61, 26, 26),
    inlet(-518, 0, 1009, 59, 25, 24),
    inlet(-396, 0, 1011, 56, 24, 22),
  ]
  skin('ReturnRing', throat, m['tray'], p, both=True, wrap=True)
  molded('IntakeBlank', [throat[-1], inlet(-389, 0, 1011, 53, 24, 22)], m['void'], p)
  billet('ScoopRib', (0, 1006, -515), (3, 54, 82), m['tray'], p, 1)
  seam('InletCuff', [*rows[0], rows[0][0]], 1.45, m['lip'], p)
  for s, k in pair():
    print_on(
      'ScoopLabel' + k,
      'P19',
      lambda u, v, s=s: (s * (83 + 9 * ease(-508, -340, -440 - s * u)), 1008 + v, -440 - s * u),
      22,
      m['ink'],
      p,
      0.166,
      0.152,
    )
    seam(
      'CuffReturn' + k,
      [
        (s * x, y, z)
        for x, y, z in (
          (65, 983, -560),
          (82, 988, -395),
          (75, 994, -132),
          (61, 982, 181),
          (45, 948, 449),
        )
      ],
      2.2,
      m['mint'],
      p,
    )
    # Flush radio backplane. A full-size whip would exceed the game height.
    billet('RadioPad' + k, (s * 122, 993, 42), (38, 16, 278), m['tray'], p, 7)
    billet('Telemetry' + k, (s * 122, 1008, 61), (29, 23, 172), m['carbon'], p, 8)
    billet('Antenna' + k, (s * 122, 1031, 65 + s * 48), (10, 30, 33), m['mg'], p, 4)
    for j in (-1, 1):
      billet('RadioScrew' + k + str(j), (s * 122, 1002, 42 + j * 113), (6, 3, 6), m['lip'], p, 0.74)
  # Triangular de-misting inlets alongside the scoop.
  for s, k in pair():
    points = [(s * 133, 968, -454), (s * 144, 962, -440), (s * 176, 958, -371)]
    seam('Demist' + k, points, 7.51, m['tray'], p, 9)


def foot(p, m):
  # Arc at the centre of the open transom. The panel wraps the leading
  # edge of a composite leg, rather than meeting it at a hard T.
  for s, k in pair():
    zs = run(419, 2125, 71)
    rows = []
    for z in zs:
      _, y, _ = cover(s, 0, z)
      h = 56 + 47 * ease(1308, 2125, z)
      w = 41 + 51 * ease(1308, 2125, z)
      v = [
        (s * 11, y + h, z),
        (s * 17, y + 29, z),
        (s * 27, y + 11, z),
        (s * w * 0.8, y + 3, z),
        cover(s, w, z, 1),
      ]
      rows.append(v)
    skin('SpineReturn' + k, rows, m['mint'], p, flip=s > 0)
    seam('SpineSealer' + k, [q[-1] for q in rows], 1.78, m['tray'], p, 6)
  ribs(
    'Pillar',
    1,
    [(1801, 434), (1996, 375), (2125, 355), (2134, 800), (1902, 860)],
    (-21, 21),
    m['carbon'],
    p,
    7,
  )
  billet('BeamFoot', (0, 779, 2102), (83, 45, 148), m['carbon'], p, 11)


def fin(waist, m):
  p = mount('EngineFin', parent=waist)
  intake(p, m)
  foot(p, m)
  # A raked leading return at the base of the inlet and an angled cut-out
  # under the aft overhang. Keep the wing flap free at both extremes.
  contour = [
    (-52, 1001),
    (-21, 1021),
    (88, 1037),
    (334, 1046),
    (884, 1049),
    (1367, 1049),
    (1692, 1044),
    (1793, 1030),
    (1840, 1017),
    (1900, 993),
    (1989, 910),
    (2048, 821),
    (2028, 810),
    (2004, 791),
    (2018, 751),
    (2118, 776),
    (2118, 356),
    (1846, 377),
    (1518, 447),
    (1198, 522),
    (904, 638),
    (523, 774),
    (231, 910),
  ]
  ribs('Fin', 1, contour, (-14, 14), m['coat'], p, 4)
  seam('DorsalEdge', [(0, y - 3, z) for z, y in contour[:11]], 3.72, m['tray'], p)
  for s, k in pair():

    def stripe(a, b, mat, i, s=s, k=k):
      levels = [(15.4, 528, a - 52), (15.4, 597, b - 52), (15.4, 1042, b), (15.4, 1042, a)]
      skin(
        'FinBand' + k + str(i),
        [[(s * x, y, z) for x, y, z in levels[:2]], [(s * x, y, z) for x, y, z in levels[:1:-1]]],
        m[mat],
        p,
        both=True,
      )

    stripe(1360, 1442, 'ice', 0)
    stripe(1465, 1493, 'flame', 1)
    skin(
      'FinTip' + k,
      [
        [(s * 15.7, y, z) for y, z in row]
        for row in (
          [(1041, 1494), (1038, 1667), (1021, 1794), (981, 1894), (908, 1985)],
          [(762, 1461), (744, 1686), (733, 1793), (754, 1894), (804, 2015)],
          [(579, 1448), (510, 1687), (488, 1791), (473, 1897), (473, 2018)],
        )
      ],
      m['carbon'],
      p,
      both=True,
    )
    print_on(
      'Banner' + k,
      'EVOLUTION',
      lambda u, v, s=s: (s * 16.55, 966 + v, 946 - s * u),
      79,
      m['ink'],
      p,
      0.181,
      0.167,
      1.006,
    )
    print_on(
      'V4' + k,
      'P  1  9     /    V 4',
      lambda u, v, s=s: (s * 16.32, 846 + v, 1079 - s * u),
      28,
      m['ice'],
      p,
      0.12,
      0.16,
      1.013,
    )
    seam(
      'ActuatorEdge' + k,
      [
        (s * 16.8, y, z)
        for z, y in ((1681, 1039), (1680, 987), (1701, 903), (1797, 824), (1818, 790))
      ],
      2,
      m['mg'],
      p,
      6,
    )
    for i, z in enumerate((852, 1139, 1302)):
      billet('FinPin' + k + str(i), (s * 16, 1031, z), (4, 6, 6), m['lip'], p, 1.22)
