"""Five overlapping housings of the metric 991.2, S2176 and B191.

All drawings below are in millimetres in the tilted plane of the cluster.
The PDK window and road speed sit in the central dial. The right screen
uses the game's rpm channel instead of inventing a telemetry feed.
"""

from math import cos, radians, sin

from kit import block, lathe, material, mesh, mount
from lettering import printline

from .form import boxpath, molded, run, seam, skin, xyz


def dial(key, parent, x, y, z, r, m, face):
  base = mount(key, xyz((x, y, z)), parent)
  lathe(
    key + 'Cup',
    [
      xyz((a, b))
      for a, b in (
        (-28, 1),
        (-28, r + 2),
        (7, r + 3),
        (12, r + 1),
        (12, r - 1),
        (8, r - 2),
        (0, r - 3),
        (-1, 1),
      )
    ],
    m['channel'],
    base,
    axis=2,
    steps=88,
  )
  lathe(
    key + 'Lip',
    [xyz((a, b)) for a, b in ((9, r + 2), (11, r + 2), (12, r + 1), (11, r + 0.33), (10, r + 0.2))],
    m['piping'],
    base,
    axis=2,
    steps=88,
  )
  molded(
    key + 'Field',
    [
      [(q * cos(t), q * sin(t), d) for t in map(radians, run(0, 360, 92)[:-1])]
      for q, d in ((r - 2, -2), (r - 2, 0))
    ],
    face,
    base,
    smooth=False,
  )
  return base


def ticks(parent, m, r, start, sweep, total, stride, labels, font, drop, major=5):
  key = parent.name
  rows = []
  faces = []
  for i in range(total + 1):
    t = radians(start - sweep * i / total)
    length, w = (major, 1.54) if i % stride == 0 else (major * 0.47, 0.73)
    n = len(rows)
    for x, y in ((r - length, -w / 2), (r, -w / 2), (r, w / 2), (r - length, w / 2)):
      rows.append(xyz((x * cos(t) - y * sin(t), x * sin(t) + y * cos(t), 0.58)))
    faces.append((n, n + 1, n + 2, n + 3))
    if i % stride == 0:
      c = labels[i // stride]
      if c:
        printline(
          key + 'Scale' + str(i),
          c,
          (r - drop) * cos(t),
          (r - drop) * sin(t),
          0.56,
          font,
          m['chalk'],
          parent,
        )
  mesh(key + 'Increments', rows, faces, m['orange'], parent, smooth=False)


def hand(key, parent, m, r, start, sweep, window):
  node = mount(key, (0, 0, 0.004), parent)
  node['start'] = radians(start)
  node['sweep'] = radians(sweep)
  node['windowX'], node['windowY'] = window
  node.rotation_euler.y = -radians(start)
  molded(
    key + 'Pointer',
    [
      [(x, y, z) for x, y in ((-6, -1.42), (r, -1.06), (r + 1, 0.3), (r - 1, 1.04), (-6, 1.62))]
      for z in (-0.6, 0.62)
    ],
    m['orange'],
    node,
    smooth=False,
  )
  seam(key + 'Core', [(3, 0, 0.62), (r - 2, 0, 0.62)], 0.41, m['gold'], node, 5)
  lathe(
    key + 'Cap',
    [(0.001, 0.0004), (0.002, 0.008), (0.006, 0.008), (0.008, 0.007), (0.009, 0.0004)],
    m['apex'],
    parent,
    axis=2,
    steps=36,
  )


def window(key, x, y, w, h, m, parent):
  block(key, xyz((x, y, -1.65)), xyz((w + 4, h + 3.2, 2.7)), m['field'], parent, 0.0011)
  border = [(u, v, -1.17) for u, v in boxpath(x, y, w / 2 + 2, h / 2 + 1.55, 1.62)]
  seam(key + 'Edge', border + [border[0]], 0.69, m['seal'], parent, 5)


def instruments(cabin, m):
  m.update(
    chalk=material('ScaleInk', 0xEAE7DB, 0.67, glow=0xBCD1D4),
    orange=material('AmberPointer', 0xFF9A22, 0.43, glow=0xFF8E13),
    gold=material('NeedleCore', 0xFFDC88, 0.56, glow=0xFFB93C),
    blackout=material('LCDBlack', 0x050709, 0.51),
    field=material('Card', 0x11121A, 0.88),
    hot=material('StopSector', 0xEC2510, 0.46, glow=0xDB1606),
    titan=material('TitaniumGrey', 0x514F54, 0.61, 0.17),
  )
  frame = mount('DialMount', (0, -0.298, -0.625), cabin)
  frame.rotation_euler.x = -0.19
  tach = dial('Revcounter', frame, 0, 21, -12, 62, m, m['titan'])
  ticks(tach, m, 55, 225, 270, 40, 5, '012345678', 8.1, 11)
  skin(
    'RedBand',
    [[(r * cos(t), r * sin(t), 0.91) for r in (49, 54)] for t in map(radians, run(-45, -12, 15))],
    m['hot'],
    tach,
  )
  printline('Inscription', 'GT2-R', 0, 19, 1, 5.7, m['chalk'], tach, 0.33)
  printline('PdkIndex', 'PRND', 23, -18, 1, 3.93, m['chalk'], tach)
  hand('EngineSpeed', tach, m, 52, 225, 270 * 7400 / 8000, (101, 6))
  window('GearWindow', 0, -1, 14, 23, m, frame)
  window('DisplayRoadSpeed', 0, -23, 39.6, 16.4, m, frame)
  window('DisplayEngineSpeed', 101, 6, 43.7, 16, m, frame)
  speed = dial('RoadMeter', frame, -101, 5, -29, 54, m, m['field'])
  ticks(
    speed,
    m,
    48,
    225,
    166,
    40,
    5,
    ['0', '50', '100', '150', '200', '250', '300', '350', '400'],
    4.35,
    8.1,
    4.4,
  )
  printline('RoadUnit', 'KM/H', 0, 28, 0.7, 3.63, m['chalk'], speed)
  hand('RoadSpeed', speed, m, 44, 225, 166, (0, -23))
  right = dial('Display', frame, 101, 5, -29, 54, m, m['blackout'])
  printline('RpmUnit', 'RPM', 0, 19, 0.6, 5.1, m['chalk'], right)
  printline('Six', 'FLAT 6', 0, -28, 0.6, 4.23, m['chalk'], right)
  for j, y in enumerate((14, -20)):
    seam('RedRule' + str(j), [(-27, y, 1), (27, y, 1)], 0.47, m['hot'], right, 5)
  for s, k in ((-1, 'Oil'), (1, 'Tank')):
    side = dial(k, frame, 181 * s, -14, -46, 44, m, m['field'])
    # The small gauges have fixed pointers and no simulated fluid readings.
    for j in (0, 1):
      o = mount(k + str(j), xyz((s * 7, 14 - 28 * j, 2)), side)
      ticks(
        o,
        m,
        22,
        137 + 180 * j,
        94,
        12,
        6,
        ('50', '100', '150') if not j else ('0', '3', '6') if s < 0 else ('0', '1/2', '1'),
        3.67,
        6.8,
        3,
      )
      angle = radians(104 + 167 * j)
      seam(
        o.name + 'Reference',
        [(0, 0, 3), (19 * cos(angle), 19 * sin(angle), 3)],
        0.96,
        m['orange'],
        o,
      )
      lathe(
        o.name + 'Centre',
        [(0.001, 0.0004), (0.002, 0.004), (0.005, 0.004), (0.006, 0.0004)],
        m['seal'],
        o,
        axis=2,
        steps=18,
      )
