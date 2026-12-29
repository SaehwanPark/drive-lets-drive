"""The Nordschleife low-drag wing. The simulation writes absolute X angles."""

from kit import lathe, mount
from meuspath.form import linear, molded, run, seam, xyz

from .form import billet, pair, path, print_on, ribs


def main(root, m):
  lower = [
    (2015, 751),
    (2021, 758),
    (2036, 763),
    (2066, 765),
    (2123, 761),
    (2186, 766),
    (2244, 778),
    (2289, 791),
    (2288, 785),
    (2212, 758),
    (2177, 746),
    (2110, 734),
    (2066, 732),
    (2038, 734),
    (2021, 742),
  ]
  molded(
    'FixedPlane',
    [[(x, y, z) for z, y in lower] for x in [-1134, -1071, 0, 1071, 1134]],
    m['carbon'],
    root,
  )
  seam('NoseTape', [(-1135, 750, 2015), (1135, 750, 2015)], 3.6, m['graphite'], root)
  pivot = mount('DragPivot', xyz((0, 843, 2330)), root)
  # The master is displayed in high-load trim. Sweep the signed travel
  # from that actual pose, independent of how many frame times it takes.
  pivot.rotation_euler.x = -0.37
  pivot['openRadians'] = 0.335
  pivot['closedRadians'] = -0.37
  pivot['releaseRadians'] = -0.035
  upper = [
    (-61, 1),
    (-56, 8),
    (-45, 11),
    (-14, 12),
    (26, 10),
    (84, 6),
    (134, 4),
    (193, 6),
    (233, 11),
    (259, 16),
    (260, 12),
    (230, 5),
    (172, -5),
    (100, -13),
    (34, -20),
    (-3, -21),
    (-32, -17),
    (-53, -10),
    (-60, -4),
  ]
  molded(
    'MainPlane',
    [[(x, y, z) for z, y in upper] for x in [-1124, -1109, -689, 0, 689, 1109, 1124]],
    m['carbon'],
    pivot,
  )
  seam('TrailingTape', [(-1122, 14, 259), (1122, 14, 259)], 2, m['graphite'], pivot)

  def mark(x, y):
    z = 110 - y
    return x, linear(upper[:10], z)[0] + 1.67, z

  print_on('Flight', 'VOLT ELECTRIC', mark, 151, m['stripe'], pivot, 0.096, 0.20, 0.865)
  for s, k in pair():
    pylon(s, k, root, m)
    end(s, k, root, m)
    # Journal sits in an annular seat just inboard of each closed endplate.
    lathe(
      'Journal' + k,
      [
        (s * x * 0.001, r * 0.001)
        for x, r in [(1117, 8), (1128, 8), (1130, 7), (1130, 1), (1117, 1)]
      ],
      m['mg'],
      pivot,
      steps=20,
    )
    lathe(
      'Bearing' + k,
      [
        (s * x * 0.001, r * 0.001)
        for x, r in [(1126, 11), (1126, 15), (1130, 19), (1136, 19), (1136, 9.7), (1128, 9.7)]
      ],
      m['hub'],
      root,
      center=(0, 0.843, 2.33),
      steps=24,
    )
  housing(root, m)


def pylon(s, k, root, m):
  outline = [
    (1341, 587),
    (1474, 631),
    (1946, 947),
    (1983, 967),
    (2028, 974),
    (2187, 974),
    (2206, 968),
    (2218, 950),
    (2210, 800),
    (2189, 759),
    (2135, 751),
    (2106, 835),
    (2013, 836),
    (1966, 816),
    (1642, 509),
    (1558, 495),
    (1398, 562),
  ]
  ribs('Hanger' + k, s, outline, [121, 144], m['carbon'], root, 3.9)
  seam('Ply' + k, [(s * 143, y, z) for z, y in path(outline[:7], 6)], 2, m['hub'], root)
  for i, (z, h) in enumerate(
    [(1528, 613), (1687, 709), (1802, 791), (1954, 889), (2036, 933), (2161, 927), (2178, 813)]
  ):
    lathe(
      'Clevis' + k + str(i),
      [
        (s * x * 0.001, r * 0.001)
        for x, r in [(140, 7), (147, 7), (149, 5), (149, 2.5), (141, 2.5)]
      ],
      m['mg'],
      root,
      center=xyz((0, h, z)),
      steps=8,
    )
  seam(
    'Loom' + k,
    [
      (s * x, y, z)
      for x, y, z in [
        (144, 588, 1594),
        (148, 665, 1698),
        (148, 724, 1772),
        (149, 813, 1904),
        (149, 847, 1970),
        (149, 849, 2088),
        (72, 849, 2171),
      ]
    ],
    4.7,
    m['gloss'],
    root,
  )


def housing(root, m):
  for j, (z, y) in enumerate([(1604, 614), (1923, 845), (2028, 884)]):
    seam('Member' + str(j), [(-128, y, z), (128, y, z)], 12, m['hub'], root)
  seam('CrossA', [(-127, 634, 1610), (127, 841, 1923)], 6, m['mg'], root)
  seam('CrossB', [(127, 629, 1610), (-127, 824, 1923)], 6, m['mg'], root)
  billet('ControlBox', (0, 905, 2144), (246, 131, 128), m['carbon'], root, 12)
  billet('HousingLid', (0, 909, 2210), (222, 107, 13), m['floor'], root, 3.7)
  for s, k in pair():
    for j, y in enumerate([872, 947]):
      lathe(
        'Adjust' + k + str(j),
        [(2.213, 0.007), (2.222, 0.007), (2.222, 0.003), (2.213, 0.003)],
        m['mg'],
        root,
        2,
        xyz((s * 87, y, 0)),
        steps=6,
      )
    seam(
      'Braid' + k,
      [(s * 56, 844, 2167), (s * 66, 807, 2186), (s * 122, 782, 2194), (s * 126, 762, 2180)],
      5,
      m['floor'],
      root,
    )


def end(s, k, root, m):
  # The tail rises out to each plate as a curved, load-bearing tie.
  foot = []
  for x, h, z, chord in [
    (784, 547, 2025, 114),
    (876, 552, 2027, 124),
    (1001, 558, 2066, 193),
    (1081, 565, 2088, 323),
    (1121, 579, 2099, 440),
    (1131, 595, 2100, 466),
    (1136, 622, 2100, 469),
  ]:
    foot.append(
      [
        (s * (x + dx), h + dy, z + t * chord)
        for t, dy, dx in [
          (0, 0, 2),
          (0.15, -6, 4),
          (0.8, 16, 4),
          (1, 27, 1),
          (1, 37, -4),
          (0.8, 29, -6),
          (0.15, 6, -8),
          (0, 9, -7),
        ]
      ]
    )
  molded('Outrigger' + k, foot, m['carbon'], root)
  panel = [
    (2100, 582),
    (2100, 869),
    (2258, 966),
    (2598, 966),
    (2609.5, 958),
    (2609.5, 681),
    (2594, 658),
    (2560, 639),
    (2187, 583),
  ]
  ribs('WingEnd' + k, s, panel, [1132, 1143], m['carbon'], root, 2.2)
  for i, d in enumerate([0, 1]):
    # Twin exterior strips are fixed to the vane, clear of the rotary span.
    edges = []
    for t in run(0, 1, 18):
      y = 717 + 127 * d + (60 + 35 * d) * t**2
      z = 2154 + 446 * t
      u = 1140 + 24 * (1 - t**8)
      edges.append(
        [(s * x, h, z) for x, h in [(1139, y), (u + 3, y), (u + 3, y + 4), (1139, y + 7)]]
      )
    molded('Gurney' + k + str(i), edges, m['graphite'], root)
  for i, (z, y) in enumerate([(2199, 816), (2330, 843), (2464, 878), (2547, 727)]):
    lathe(
      'WingBolt' + k + str(i),
      [
        (s * x * 0.001, r * 0.001)
        for x, r in [(1140, 8), (1148, 8), (1151, 5), (1151, 2), (1140, 2)]
      ],
      m['mg'],
      root,
      center=xyz((0, y, z)),
      steps=10,
    )
  for j, (z, h, size, word) in enumerate([(2354, 681, 37, 'VOLT'), (2379, 798, 45, 'NORD')]):
    print_on(
      'EndMark' + k + str(j),
      word,
      lambda u, v, h=h, z=z: (s * 1145, h + v, z - s * u),
      size,
      m['stripe'],
      root,
      0.15,
      0.191,
    )
