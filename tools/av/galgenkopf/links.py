"""Static five-link and transverse pushrod assemblies, in millimetres.

Sweep the tyre against the inboard links in fit.py. The uproad/downroad
link angles are a packaging estimate, not values for the simulation.
"""

from math import cos, sin, tau

from flugplatz.form import billet, pair, path
from kit import lathe, mount
from meuspath.form import boxpath, ease, molded, run, seam, xyz


def coilover(s, k, y, z, m, rail):
  def turn(name, profile, mat, offset=0):
    lathe(
      name + k,
      [(s * x * 0.001, r * 0.001) for x, r in profile],
      m[mat],
      rail,
      center=xyz((0, y, z + offset)),
      steps=26,
    )

  # Plated telescopic damper and separately visible heave spring.
  turn(
    'Shock',
    [(32, 18), (37, 27), (154, 27), (160, 31), (177, 31), (181, 23), (262, 23), (264, 8), (32, 8)],
    'gold',
  )
  turn('Collet', [(165, 18), (165, 31), (172, 32), (180, 31), (186, 22), (184, 18)], 'mach')
  turn('Receiver', [(252, 17), (252, 27), (268, 28), (281, 24), (294, 21), (294, 11)], 'line')
  turn('DamperStem', [(263, 1), (263, 11), (384, 11), (384, 1)], 'mach')
  turn('Elastomer', [(342, 9), (343, 19), (358, 23), (373, 21), (385, 13), (385, 8)], 'under')
  for j, u in enumerate((48, 251)):
    turn(
      'SeatSpring' + str(j),
      [(u, 13), (u, 29), (u + 5, 36), (u + 11, 36), (u + 13, 31), (u + 13, 9)],
      'mach',
      75,
    )
  turn('SpringCore', [(39, 6), (41, 15), (381, 15), (381, 6)], 'mg', 75)
  seam(
    'Helix' + k,
    [
      (s * (65 + 183 * t), y + 27 * sin(t * tau * 8.5), z + 75 + 27 * cos(t * tau * 8.5))
      for t in run(0, 1, 145)
    ],
    5,
    m['clamp'],
    rail,
  )
  billet('CrossShoe' + k, (s * 24, y - 5, z + 39), (46, 78, 141), m['tray'], rail, 7)
  billet('Clevis' + k, (s * 381, y, z + 36), (33, 41, 127), m['line'], rail, 7)
  for j, t in enumerate((0, 75)):
    lathe(
      'Trunnion' + k + str(j),
      [(d * 0.001, r * 0.001) for d, r in [(-26, 3), (-26, 13), (26, 13), (26, 3)]],
      m['mach'],
      rail,
      axis=2,
      center=xyz((s * 382, y, z + t)),
      steps=24,
    )
  seam(
    'Pressure' + k,
    path(
      [
        (s * 132, y - 12, z - 21),
        (s * 178, y - 3, z - 53),
        (s * 386, y - 7, z - 74),
        (s * 431, y - 14, z - 41),
        (s * 465, y - 69, z + 15),
      ]
    ),
    4.61,
    m['line'],
    rail,
  )


def wishbones(s, k, front, m, rail):
  z = -1310 if front else 1410
  hub = 348 if front else 341
  x = 728 if front else 697
  # Two upper links, two faired lowers and a toe link.
  for i, (a, b, d, c, h, w) in enumerate(
    [
      (362, 367, -212, x, 458, -36),
      (381, 365, 215, x, 458, 32),
      (338, 145, -265, x, 221, -41),
      (326, 151, 237, x, 218, 38),
      (392, 275, 189, x, 316, 75 if front else 95),
    ]
  ):
    # At full lock the inner shoulder sweeps well inboard of the barrel.
    # Complete the forward dogleg before entering that swept volume.
    ts = run(0, 1, 18)
    rows_z = [z + w + (d - w) * (ease(0.653, 0, t) if front else 1 - t) for t in ts]
    if i in (2, 3):
      rows = []
      for t, q in zip(ts, rows_z):
        rows.append(
          [
            (s * (a + (c - a) * t), b + (h - b) * (ease(0, 0.766, t) if front else t) + v, q + u)
            for u, v in boxpath(0, 0, 41 - 26 * (ease(0, 0.56, t) if front else t), 10, 21, 9)
          ]
        )
      molded('LowerArm' + k + str(i), rows, m['mg'], rail)
    else:
      seam(
        'ControlLink' + k + str(i),
        [(s * (a + (c - a) * t), b + (h - b) * t, q) for t, q in zip(ts, rows_z)],
        13 if i < 4 else 9,
        m['mg'],
        rail,
      )
    billet('RodEnd' + k + str(i), (s * c, h, z + w), (31, 32, 32), m['tray'], rail, 7)
  billet('Upright' + k, (s * x, hub - 9, z), (22, 249, 83), m['mg'], rail, 10)
  seam('Halfshaft' + k, [(s * 94, hub, z), (s * 825, hub, z)], 18, m['pipe'], rail)
  for i, centre in enumerate([x - 96, 392 if front else 185]):
    profile = [(-54, 19), (-51, 32), (-42, 36)]
    for q in range(6):
      profile += [(-34 + q * 13, 28), (-28 + q * 13, 39)]
    profile.extend([(46, 37), (59, 24), (59, 18), (-51, 18)])
    lathe(
      'Boot' + k + str(i),
      [(s * (centre + dx) * 0.001, h * 0.001) for dx, h in profile],
      m['rubber'],
      rail,
      center=xyz((0, hub, z)),
      steps=24,
    )

  y = 446 if front else 632
  loc = -1218 if front else 1318
  coilover(s, k, y, loc, m, rail)
  seam(
    'PushRod' + k,
    [(s * (x - 18), 256, z + 13), (s * 461, y - 22, loc + 48)],
    12.33,
    m['core'],
    rail,
  )
  for j, u in enumerate((13, 65)):
    contour = [
      (360, 3),
      (382, 22),
      (405, 19),
      (457, -5),
      (485, -16),
      (478, -39),
      (451, -39),
      (402, -12),
      (413, -62),
      (395, -74),
      (377, -67),
    ]
    molded(
      'BellCrank' + k + str(j),
      [[(s * a, y + b, loc + u + d) for a, b in contour] for d in (-6, 6)],
      m['mach'],
      rail,
      2,
    )
  lathe(
    'RockerPin' + k,
    [(-0.061, 0.005), (-0.061, 0.013), (0.056, 0.013), (0.056, 0.005)],
    m['line'],
    rail,
    axis=2,
    center=xyz((s * 399, y - 59, loc + 39)),
    steps=28,
  )
  billet('RockerStand' + k, (s * 401, y - 105, loc + 39), (43, 116, 36), m['tray'], rail, 7)


def corners(par, m):
  for f in [True, False]:
    ax = 'F' if f else 'R'
    rail = mount('Links' + ax, parent=par)
    for s, k in pair():
      wishbones(s, ax + k, f, m, rail)
