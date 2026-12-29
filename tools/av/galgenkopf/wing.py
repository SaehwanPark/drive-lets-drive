"""Track wing. The wide supporting element stays up in Race Plus.

Only the narrower top plane, yokes and journal rotate. Keep the aero state
in the existing drivetrain and use the signed angles already sent to the rig.
"""

from flugplatz.form import billet, pair, ribs
from kit import lathe, mount
from meuspath.form import boxpath, curve, ease, molded, run, seam, skin, xyz

HUB = (0, 906, 2184)
LOWER = [
  (0, -15),
  (0.032, -7),
  (0.077, -3),
  (0.145, -0.4),
  (0.284, 0),
  (0.483, -2),
  (0.678, -1),
  (0.813, 3),
  (0.935, 11),
  (1, 17),
  (0.993, 11),
  (0.871, -2),
  (0.763, -13),
  (0.512, -31),
  (0.355, -39),
  (0.217, -41),
  (0.101, -37),
  (0.036, -29),
  (0.012, -23),
]
UPPER = [
  (-45, 33),
  (-42, 38),
  (-35, 41),
  (-21, 42),
  (1, 41),
  (46, 36),
  (78, 34),
  (116, 35),
  (162, 38),
  (184, 42),
  (189, 42),
  (190, 39),
  (165, 34),
  (128, 26),
  (78, 20),
  (43, 18),
  (11, 18),
  (-13, 20),
  (-30, 23),
  (-41, 27),
]


def band(s, x, tip=False):
  lead, y, chord, sweep = curve(
    [
      (0, 2001, 870, 243, 0),
      (287, 1994, 868, 246, 1),
      (462, 1988, 865, 252, 1),
      (510, 1985, 864, 264, 0),
      (636, 1983, 861, 287, -4),
      (731, 1982, 854, 275, -12),
      (815, 1986, 842, 244, -23),
      (856, 1998, 833, 201, -41),
      (867, 2006, 829, 179, -52),
    ],
    x,
  )
  if tip:
    chord += 59 * ease(852, 537, x)
  return [
    (s * (x + sweep * u * u), y + d + 17 * u**2 * ease(473, 512, x), lead + chord * u)
    for u, d in LOWER
  ]


def base(par, m):
  mid = sorted({*run(-503, 503, 25), 0, -495, 495})
  rows = [band(-1 if x < 0 else 1, abs(x)) for x in mid]
  molded('FixedPlane', rows, m['coat'], par)
  seam('LowerHem', [row[9] for row in rows], 2.6, m['tray'], par)
  for s, k in pair():
    edge = [
      band(s, x, True)
      for x in [509, 524, 548, 573, 606, 647, 692, 731, 767, 802, 828, 846, 856, 863, 867]
    ]
    molded('WingTip' + k, edge, m['coat'], par)
    seam('TipHem' + k, [row[9] for row in edge], 2.5, m['tray'], par)
    foot = edge[-1]
    # Retain a rolled, closed end when seen from below the bridge.
    molded(
      'WingTurn' + k,
      [
        [(x + s * d, y - h, z + shift) for x, y, z in foot]
        for d, h, shift in [(-1, 0, 0), (3, 4, 1), (2, 12, 2), (-8, 26, 5), (-21, 39, 9)]
      ],
      m['coat'],
      par,
    )
    molded('TipJoint' + k, [band(s, 499), band(s, 506), band(s, 513, True)], m['tray'], par)
    # The two low-profile gas struts stay extended in the track setting.
    for j, direction in enumerate([-1, 1]):
      tag = k + str(j)
      x = 321 + direction * 26
      z = 2126 + direction * 32
      billet('WingGate' + tag, (s * x, 724, z - 20), (65, 19, 109), m['wax'], par, 6)
      a = (s * x, 719, z - 36)
      b = (s * (x + 8), 792, z - 14)
      c = (s * (x + 12), 851, z + 5)
      seam('Jack' + tag, [a, b], 15.7, m['mg'], par, 14)
      seam('Piston' + tag, [b, c], 8.9, m['mach'], par, 14)
      seam(
        'JackHose' + tag,
        [(s * (x + 13), 728, z - 62), (s * (x + 18), 759, z - 58), (s * (x + 15), 804, z - 34), c],
        4,
        m['under'],
        par,
      )
      lathe(
        'Gland' + tag,
        [(-0.005, 0.008), (-0.005, 0.017), (0.004, 0.017), (0.005, 0.014), (0.005, 0.008)],
        m['wax'],
        par,
        axis=1,
        center=xyz(b),
        steps=24,
      )
    fairing = []
    for v in run(0, 1, 11):
      row = [
        (s * (320 + 13 * v + u), 719 + v * 138, 2107 + 53 * v + w)
        for u, w in boxpath(0, 0, 10, 67 - 27 * v, 8, 34)
      ]
      fairing.append(row)
    molded('JackFairing' + k, fairing, m['carbon'], par)
    seam(
      'ActuatorLine' + k,
      [(s * 347, 728, 2060), (s * 351, 813, 2111), (s * 345, 840, 2142)],
      5,
      m['accent'],
      par,
    )


def flap(pivot, m):
  rows = []
  for x in sorted({*run(-464, 464, 26), -469, 469, -470, 470}):
    row = []
    for z, y in UPPER:
      t = (z + 45) / 235
      width = x * (1 + t * 0.036)
      row.append((width, y - 8 * (x / 470) ** 2, z - 12 * (x / 470) ** 2 * t))
    rows.append(row)
  molded('MainPlane', rows, m['coat'], pivot)
  seam('DragEdge', [row[11] for row in rows], 2.1, m['wax'], pivot)
  for j in (0, -1):
    skin(
      'FlapEnd' + str(abs(j)),
      [[(x, y, z), (x * 0.988, y - 0.7, z)] for x, y, z in rows[j]],
      m['tray'],
      pivot,
      wrap=True,
      both=True,
    )


def supports(s, k, par, pivot, m):
  # Each rotating yoke straddles a fixed lug. Split the journal and
  # bearing concentrically to leave clearance through the entire arc.
  cx = 316
  point = (0, HUB[1] * 0.001, HUB[2] * 0.001)

  def bush(name, u, w, hole, radius, mat, stationary=False):
    lathe(
      name + k,
      [
        (s * 0.001 * (cx + x), r * 0.001)
        for x, r in [
          (u, hole),
          (u, radius - 1),
          (u + 1, radius),
          (w - 1, radius),
          (w, radius - 1),
          (w, hole),
        ]
      ],
      mat,
      par if stationary else pivot,
      center=point if stationary else (0, 0, 0),
      steps=26,
    )

  bush('Swivel', -8, 8, 6.2, 15, m['mg'], True)
  bush('WingShaft', -31, 31, 0.65, 5.2, m['mach'])
  for i, d in enumerate((-1, 1)):
    j = str(i)
    x = cx + 17 * d
    bush('Roller' + j, x - cx - 6, x - cx + 6, 4, 12, m['tray'])
    bush('Nut' + j, x - cx - 3 + 8 * d, x - cx + 3 + 8 * d, 0.5, 8, m['hub'])
    ribs(
      'Yoke' + k + j,
      s,
      [(-11, 2), (-16, 19), (-13, 23), (36, 20), (36, 16), (16, 6), (8, -5), (2, -9), (-5, -8)],
      (x - 5.4, x + 5.4),
      m['mg'],
      pivot,
      0.8,
    )
    billet(
      'Reinforcer' + k + j, (s * x, 19, 26), (20, 5, 69), m['tray'], pivot, 1.54, (-0.063, 0, 0)
    )
  ribs(
    'WingLug' + k,
    s,
    [(2143, 860), (2186, 860), (2195, 893), (2188, 899), (2176, 899), (2163, 891)],
    (cx - 7, cx + 7),
    m['mg'],
    par,
    1.24,
  )
  billet('Shoe' + k, (s * cx, 868, 2163), (47, 11, 81), m['carbon'], par, 2.44)
  for j, z in enumerate((2134, 2195)):
    billet('WingStop' + k + str(j), (s * (cx + 16), 874, z), (8, 4, 8), m['hub'], par, 1.58)


def aerofoil(par, m):
  base(par, m)
  pivot = mount('DragPivot', xyz(HUB), par)
  pivot.rotation_euler.x = -0.37
  pivot['closedRadians'] = -0.37
  pivot['releaseRadians'] = -0.035
  pivot['openRadians'] = 0.335
  flap(pivot, m)
  for s, k in pair():
    supports(s, k, par, pivot, m)
