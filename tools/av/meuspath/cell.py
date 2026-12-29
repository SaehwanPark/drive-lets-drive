"""Short rear shelf, tubular bracing and door cards specific to the record kit."""

from kit import block, lathe, material, mount

from .form import boxpath, ease, molded, run, seam, xyz
from .quarters import shape


def carpet(trim, m):
  m['pull'] = material('Webbing', 0xCC1C2B, 0.658, 0.052)
  m['yarn'] = material('Thread', 0xB5B1A4, 0.78)
  m['basket'] = material('WovenInsert', 0x3E3D47, 0.877)
  m['piping'] = material('Rohr', 0x3B3C44, 0.332, 0.425)
  m['scuff'] = material('DoorSole', 0x282934, 0.76)
  parent = mount('Cell', parent=trim)
  # Preserve the turning envelope under the pedals. The front of the
  # carpet rises with the foot board before it meets the front bulkhead.
  floor = (
    (-793, 306, 462),
    (-709, 198, 545),
    (-652, 171, 611),
    (-553, 164, 703),
    (167, 163, 698),
    (455, 171, 686),
    (582, 220, 676),
    (755, 308, 626),
    (937, 382, 546),
  )
  molded(
    'Pan',
    [[(x, h + y, z) for x, y in boxpath(0, -14, r, 18, 23, 14)] for z, h, r in floor],
    m['liner'],
    parent,
  )
  block('Firewall', (0, 0.542, -0.766), (0.966, 0.558, 0.048), m['liner'], parent, 0.022)
  for s, k in ((-1, 'L'), (1, 'R')):
    block('Mat' + k, (s * 0.342, 0.171, -0.273), (0.438, 0.012, 0.697), m['scuff'], parent, 0.005)
    seam(
      'Piping' + k,
      [(s * (342 + x), 178, z) for x, z in boxpath(0, -274, 215, 344, 34)],
      2.13,
      m['trim'],
      parent,
    )
    block(
      'DashPad' + k, (s * 0.591, 0.524, -0.636), (0.215, 0.527, 0.131), m['liner'], parent, 0.035
    )
    molded(
      'Threshold' + k,
      [[(s * x, y, z) for x, y in boxpath(696, 197, 83, 48, 21)] for z in (-724, -477, 121, 558)],
      m['trim'],
      parent,
    )
    block('Step' + k, xyz((s * 731, 241, -132)), (0.068, 0.013, 0.729), m['weave'], parent, 0.006)
    seam('StepGasket' + k, [(s * 702, 236, z) for z in run(-616, 312, 12)], 5, m['seal'], parent)
    rolls = []
    for z in run(477, 1534, 63):
      _, _, w, h, _ = shape(z)
      wave = ease(552, 857, z)
      low = 638 - 95 * wave
      rise = 187 + 209 * wave + 246 * ease(884, 1437, z)
      rail = max(570, low + 24)
      rolls.append(
        [
          (s * x, y, z)
          for x, y in (
            (low + 30, rise),
            (low - 21, rise),
            (low - 41, rise + 31),
            (low - 48, rise + 62),
            (low - 48, 747),
            (low - 56, 786),
            (low - 43, 806),
            (w - 55, h - 23),
            (w - 41, h - 6),
            (w, h + 2),
            (w + 1, h - 30),
            (rail, 763),
            (rail, rise + 52),
          )
        ]
      )
    molded('WheelTrim' + k, rolls, m['seat'], parent)
    seam('HaunchThread' + k, [r[7] for r in rolls], 1.2, m['yarn'], parent, 6)
    seam('ShelfSeal' + k, [r[6] for r in rolls], 5, m['gasket'], parent, 7)
    molded(
      'CarpetReturn' + k,
      [[(s * x, y, z) for x, y in boxpath(457, 544, 73, 229, 28)] for z in (902, 1133, 1442)],
      m['liner'],
      parent,
    )
  # No upholstered rear bench. Retain the steep carpeted step behind the
  # buckets, lateral pockets and the high rear parcel shelf (B174/179).
  contour = (
    (-503, 310),
    (-509, 369),
    (-513, 511),
    (-531, 636),
    (-537, 719),
    (-565, 796),
    (-560, 813),
    (-518, 819),
    (518, 819),
    (560, 813),
    (565, 796),
    (537, 719),
    (531, 636),
    (513, 511),
    (509, 369),
    (503, 310),
  )
  deck = [
    (856, 454),
    (898, 480),
    (934, 625),
    (956, 671),
    (996, 687),
    (1072, 687),
    (1106, 703),
    (1132, 802),
    (1160, 831),
    (1260, 839),
    (1498, 908),
    (1522, 927),
    (1554, 937),
  ]
  rows = []
  for z, h in deck:
    width = 510 - 41 * ease(1119, 1521, z)
    rows.append([(x * width / 540, h + (y - 819) * 0.517, z) for x, y in contour])
  molded('Shelf', rows, m['basket'], parent)
  for j, z in enumerate((1000, 1156)):
    seam(
      'ShelfReturn' + str(j),
      [(x, 681 + j * 140, z) for x in run(-521, 521, 18)],
      7.6,
      m['liner'],
      parent,
    )
  block('Spine', (0, 0.419, 0.776), (0.252, 0.318, 0.462), m['liner'], parent, 0.052)
  for s, k in ((-1, 'L'), (1, 'R')):
    block('Bin' + k, (s * 0.308, 0.342, 0.744), (0.413, 0.122, 0.426), m['scuff'], parent, 0.047)
    block(
      'ShelfSpeaker' + k,
      xyz((s * 303, 873, 1351)),
      (0.209, 0.013, 0.096),
      m['gasket'],
      parent,
      0.006,
      (-0.292, 0, 0),
    )


def cage(trim, m):
  # A diagonal crosses behind the head pads and a second one ties the
  # rear legs together. Anchor locations beyond the photos are estimates.
  parent = mount('Clubsport', parent=trim)

  def roll(path, name, r=21):
    seam(name, path, r, m['piping'], parent, 18)

  left = [
    (-592, 239, 603),
    (-594, 713, 608),
    (-592, 819, 614),
    (-564, 924, 618),
    (-506, 1104, 631),
    (-491, 1147, 638),
    (-466, 1166, 642),
    (-432, 1177, 645),
    (-345, 1184, 648),
    (-198, 1195, 651),
  ]
  roll(left + [(0, 1199, 652)] + [(-x, y, z) for x, y, z in left[::-1]], 'Hoop')
  roll([(-591, 774, 615), (591, 774, 615)], 'HarnessBar')
  for s, k in ((-1, 'L'), (1, 'R')):
    roll(
      [(s * 484, 1148, 641), (s * 496, 1127, 729), (s * 509, 910, 1051), (s * 509, 801, 1187)],
      'RearLeg' + k,
      20,
    )
    z = 627 if s < 0 else 667
    roll([(s * 488, 1150, z), (-s * 568, 367, z - 29)], 'Cross' + k, 19)
    roll([(s * 592, 284, 600), (s * 592, 362, 602)], 'Collar' + k, 27)
    roll([(s * 571, 896, 618), (s * 523, 1040, 626)], 'Padding' + k, 28)
    block('HoopShoe' + k, (s * 0.59, 0.249, 0.604), (0.097, 0.034, 0.145), m['fast'], parent, 0.013)
    for j in range(2):
      x = s * 592 + (j - 0.5) * 64
      lathe(
        'FootBolt' + k + str(j),
        [(-0.005, 0.001), (-0.005, 0.011), (0.004, 0.011), (0.005, 0.002)],
        m['forged'],
        parent,
        1,
        xyz((x, 267, 576)),
        steps=6,
      )


def visors(trim, m):
  for s, k in ((-1, 'L'), (1, 'R')):
    # Folded against the headliner, above the windscreen eye line.
    rows = []
    for x in run(131, 511, 16):
      h = 1248 - 35 * (x / 548) ** 2
      rows.append([(s * x, h + v, z) for v, z in boxpath(0, 68, 13, 67, 8, 13)])
    molded('Visor' + k, rows, m['seat'], trim)
    block(
      'Vanity' + k,
      xyz((s * 321, 1222, 61)),
      (0.207, 0.013, 0.087),
      m['seal'],
      trim,
      0.006,
      (0, 0, -s * 0.061),
    )
    block('Tab' + k, xyz((s * 318, 1215, 20)), (0.065, 0.016, 0.018), m['trim'], trim, 0.005)
    seam(
      'SunHinge' + k,
      [(s * 510, 1209, 23), (s * 515, 1199, 43), (s * 456, 1215, 51)],
      6,
      m['dry'],
      trim,
    )
  block('CabinUnit', (0, 1.238, 0.042), (0.193, 0.041, 0.187), m['trim'], trim, 0.019)
  for i in (-1, 1):
    block(
      'MapLens' + str(i), (i * 0.047, 1.218, 0.024), (0.064, 0.008, 0.062), m['lens'], trim, 0.003
    )
    block(
      'MapSwitch' + str(i),
      (i * 0.039, 1.215, 0.099),
      (0.043, 0.012, 0.023),
      m['gasket'],
      trim,
      0.004,
    )
