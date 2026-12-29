"""Tub and trim in the sill coordinate system, including the moving cards."""

from kit import block, material, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin, xyz

from .surface import rail, sides


def pad(name, x, y, z, w, h, d, r, mat, p, angles=(0, 0, 0)):
  return block(name, xyz((x, y, z)), xyz((w, h, d)), mat, p, r / 1000, angles)


def floor(p, m):
  tray = [
    (-771, 504, 272, 619),
    (-677, 673, 222, 494),
    (-488, 695, 177, 232),
    (-157, 719, 163, 174),
    (264, 714, 163, 168),
    (478, 694, 165, 231),
    (614, 644, 216, 511),
    (733, 575, 359, 634),
    (863, 541, 520, 665),
    (1064, 527, 609, 710),
  ]
  rows = []
  for z in run(-741, 1041, 46):
    x, y, t = curve(tray, z)
    rows.append(
      [
        (u * x, y + d + (t - y) * v, z)
        for u, d, v in (
          (-1, 56, 1),
          (-0.96, 18, 1),
          (-0.8, 5, 0.53),
          (-0.6, 0, 0.14),
          (-0.32, 1, 0),
          (0.32, 1, 0),
          (0.6, 0, 0.14),
          (0.8, 5, 0.53),
          (0.96, 18, 1),
          (1, 56, 1),
          (1, -32, 0),
          (-1, -32, 0),
        )
      ]
    )
  molded('Carpet', rows, m['liner'], p)
  pad('DashFoot', 0, 546, -638, 1233, 626, 107, 42, m['liner'], p, (-0.218, 0, 0))
  pad('HushPanel', 0, 758, 808, 1222, 427, 62, 23, m['lining'], p, (0.429, 0, 0))
  pad('RearShelf', 0, 893, 995, 1164, 82, 392, 36, m['seat'], p, (0.127, 0, 0))
  for s, j in sides():
    pad('Mat' + j, s * 348, 185, -264, 421, 17, 430, 6, m['deep'], p, (0.056, 0, 0))
    seam(
      'Overlock' + j,
      [(s * (348 + x), 193 + 0.056 * (-264 - z), z) for x, z in boxpath(0, -264, 198, 203, 28)],
      2.25,
      m['seat'],
      p,
    )
    # The sill is the threshold when the pillarless door opens.
    path = []
    for z in run(-712, 476, 38):
      arch = (abs(z + 110) / 609) ** 8
      path.append(
        [
          (s * x, y + 68 * arch, z)
          for x, y in (
            (686, 140),
            (637, 157),
            (633, 209),
            (643, 229),
            (654, 241),
            (684, 249),
            (757, 248),
            (766, 229),
            (803, 214),
            (841, 209),
            (844, 157),
            (799, 144),
          )
        ]
      )
    molded('Threshold' + j, path, m['seal'], p)
    seam(
      'StepSeal' + j,
      [(694 * s, 253 + 68 * (abs(z + 110) / 609) ** 8, z) for z in run(-691, 431, 43)],
      9,
      m['rubber'],
      p,
    )
    pad('Scuff' + j, s * 723, 250, -124, 57, 6, 642, 2.6, m['resin'], p)
    for n in range(3):
      pad(
        'StepDash' + j + str(n),
        s * 725,
        253,
        -334 + n * 22,
        30,
        1.9,
        11,
        0.82,
        m['thread'],
        p,
        (0, 0.34 * s, 0),
      )
    # Tapered quarter lining behind each backrest and side skirt return.
    rows = []
    for z in run(421, 1249, 37):
      w, y = rail(z)
      r, h = curve(
        [(421, 674, 236), (512, 650, 238), (663, 634, 396), (814, 568, 518), (1249, 503, 807)], z
      )
      rows.append(
        [
          (s * x, v, z)
          for x, v in (
            (w - 4, y - 3),
            (w - 18, y - 2),
            (r + 16, y - 6),
            (r, y - 22),
            (r - 13, y - 99),
            (r - 21, (h + y) / 2),
            (r, h),
            (w - 19, h - 4),
            (w - 6, y - 61),
          )
        ]
      )
    molded('SideCarpet' + j, rows, m['seat'], p)
    for end, tag in ((1, 'Lock'), (-1, 'Foot')):
      frames = []
      for h in run(202, 920 if end == 1 else 868, 31):
        a, b, w = curve(
          [
            (201, -643, 272, 819),
            (232, -641, 296, 829),
            (336, -621, 377, 849),
            (546, -635, 437, 863),
            (738, -659, 448, 827),
            (924, -684, 457, 755),
          ],
          h,
        )
        z = b if end == 1 else a
        r = 653 if end == 1 else 648
        frames.append(
          [
            (s * x, h, z + end * d)
            for x, d in (
              (r, 7),
              (r + 3, 0),
              (w - 29, 0),
              (w - 13, 11),
              (w - 11, 32),
              (w - 31, 43),
              (r + 21, 89),
              (r - 5, 72),
            )
          ]
        )
      molded('Jamb' + tag + j, frames, m['coat'], p)
      seam('SillTube' + tag + j, [row[0] for row in frames], 12, m['rubber'], p)
    seam(
      'Latch' + j,
      [(s * 773, 608, 449), (s * 773, 608, 423), (s * 753, 608, 423), (s * 753, 608, 452)],
      4,
      m['cnc'],
      p,
    )
    pad('ScuttleEnd' + j, s * 641, 577, -680, 85, 574, 154, 34, m['liner'], p, (-0.044, 0, 0))
    for i, h in enumerate((344, 656)):
      pad('Hinge' + j + str(i), s * 742, h, -641, 73, 67, 43, 9, m['dark'], p)


def lining(s, k, path, door, m):
  p = mount('DoorLining' + k, parent=door)
  outside = [(x - s * 21, y, z) for x, y, z in path]
  lip = [(s * 736, 241 + (y - 222) * 0.972, z * 0.977) for x, y, z in path]
  skin('PaintReturn' + k, [outside, lip], m['coat'], p, both=False, flip=s < 0)
  seam('DoorSeal' + k, lip, 8, m['rubber'], p)
  mid = []
  for y in run(236, 882, 30):
    a, b = curve(
      [
        (236, -607, 255),
        (283, -594, 304),
        (341, -579, 345),
        (441, -583, 384),
        (622, -592, 418),
        (864, -629, 432),
      ],
      y,
    )
    mid.append([(s * x, y, z) for x, z in boxpath(716, (a + b) / 2, 29, (b - a) / 2, 16, 32, 6)])
  molded('CardShell' + k, mid, m['seat'], p)
  top = []
  for z in run(-663, 443, 36):
    w, h = rail(z)
    top.append(
      [
        (s * x, y, z)
        for x, y in (
          (w - 1, h - 2),
          (w - 9, h + 2),
          (696, h + 1),
          (673, h - 17),
          (671, h - 65),
          (683, h - 83),
          (751, h - 84),
        )
      ]
    )
  molded('CardRoll' + k, top, m['hide'], p)
  seam(
    'FramelessSeal' + k,
    [(s * (rail(z)[0] - 7), rail(z)[1] + 4, z) for z in run(-666, 445, 39)],
    7.5,
    m['gasket'],
    p,
  )
  for band in (0, 1):
    seam(
      'InnerCord' + k + str(band),
      [(s * 672, rail(z)[1] - 28 - 4 * band, z) for z in run(-644, 438, 32)],
      0.825,
      m['thread'],
      p,
    )
  pad('PullWeb' + k, s * 682, 813, 62, 21, 24, 631, 8, m['resin'], p, (-0.035, 0, 0))
  pad('ReleasePocket' + k, s * 676, 806, -314, 36, 57, 143, 18, m['black'], p)
  seam(
    'Loop' + k,
    [(s * 671, 812, -351), (s * 650, 812, -338), (s * 642, 810, -319), (s * 663, 805, -267)],
    9,
    m['cf'],
    p,
  )
  pillow = []
  for z in run(-321, 331, 36):
    lo, hi = curve(
      [
        (-321, 672, 694),
        (-214, 521, 721),
        (-138, 471, 723),
        (118, 458, 719),
        (286, 477, 698),
        (331, 574, 624),
      ],
      z,
    )
    pillow.append(
      [(s * u, h, z) for u, h in boxpath(690, (hi + lo) / 2, 16, (hi - lo) / 2, 11, 15)]
    )
  molded('Insert' + k, pillow, m['hound'], p)
  for i in range(2):
    path = [
      (-562, 526),
      (-437, 649),
      (-393, 696),
      (-371, 721),
      (-328, 739),
      (-232, 753),
      (79, 761),
      (257, 754),
      (318, 739),
      (346, 712),
      (352, 661),
      (293, 505),
      (241, 411),
    ]
    seam('Contour' + k + str(i), [(s * 685, y - 4 * i, z) for z, y in path], 1.16, m['thread'], p)
  pad('ArmPad' + k, s * 652, 472, 36, 111, 64, 527, 24, m['fabric'], p)
  for i in (0, 1):
    seam(
      'ArmCord' + k + str(i),
      [(s * 596, 464 + 4 * i, z) for z in run(-205, 262, 18)],
      1.01,
      m['thread'],
      p,
    )
  pad('SwitchPanel' + k, s * 635, 506, -132, 54, 8, 149, 3, m['black'], p)
  for i in (-1, 1):
    pad(
      'Switch' + k + str(i),
      s * (633 + i * 12),
      512,
      -161,
      17,
      9,
      52,
      3,
      m['trim'],
      p,
      (-0.134, 0, 0),
    )
  seam(
    'DoorPull' + k,
    [
      (s * x, h, z)
      for x, h, z in (
        (637, 468, -215),
        (628, 492, -228),
        (629, 524, -256),
        (650, 633, -336),
        (664, 682, -372),
        (681, 694, -383),
      )
    ],
    18.5,
    m['resin'],
    p,
    14,
  )
  pad('DoorBasket' + k, s * 661, 389, -384, 71, 95, 305, 28, m['gasket'], p)
  for n in range(11):
    z = -524 + n * 24
    for i in (-1, 1):
      seam(
        'Net' + k + str(n) + '_' + str(i),
        [(s * 625, 359, z), (s * 623, 418, z + i * 25)],
        1.9,
        m['trim'],
        p,
      )
  pad('Courtesy' + k, s * 683, 272, 177, 17, 29, 93, 8, m['lacquer'], p)


def interior(trim, m):
  m.update(
    hide=material('Nappa', 0x25272E, 0.602, 0.039),
    thread=material('SeamYellow', 0xD1A840, 0.697, 0.021),
    hound=material('Pepita', 0x7C7C80, 0.863, 0.019),
    belt=material('SafetyRed', 0xB32428, 0.652, 0.047),
    velvet=material('Flock', 0x353742, 0.91, 0.011),
  )
  floor(trim, m)
