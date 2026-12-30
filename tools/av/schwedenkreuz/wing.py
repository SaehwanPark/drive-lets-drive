"""Two aerofoils. All bearing dimensions in the fixed and moving frames
share one axis so the flap keeps its air gap at both ends of the travel.
"""

from flugplatz.form import billet, pair, print_on, ribs
from kit import lathe, mount
from meuspath.form import linear, molded, run, seam, xyz

from .number import nineteen

AXIS = (0, 846, 2266)
UPPER = [
  (-49, 0),
  (-47, 5),
  (-39, 9),
  (-19, 13),
  (16, 14),
  (52, 12),
  (110, 9),
  (162, 8),
  (208, 10),
  (239, 13),
  (257, 17),
  (257, 11),
  (241, 7),
  (190, -2),
  (105, -12),
  (42, -19),
  (9, -21),
  (-13, -19),
  (-31, -14),
  (-46, -5),
]
LOWER = [
  (1921, 775),
  (1923, 782),
  (1934, 788),
  (1968, 792),
  (2020, 790),
  (2070, 785),
  (2122, 783),
  (2185, 787),
  (2239, 798),
  (2288, 812),
  (2288, 806),
  (2243, 787),
  (2199, 771),
  (2156, 760),
  (2106, 752),
  (2048, 746),
  (2009, 745),
  (1967, 748),
  (1935, 755),
  (1926, 762),
]


def wings(par, m):
  molded(
    'LowerPlane',
    [[(x, y, z) for z, y in LOWER] for x in (-937, -911, -532, -43, 0, 43, 532, 911, 937)],
    m['carbon'],
    par,
  )
  seam('StoneEdge', [(-934, 776, 1921), (934, 776, 1921)], 1.84, m['lip'], par)
  pivot = mount('DragPivot', xyz(AXIS), par)
  pivot.rotation_euler.x = -0.37
  pivot['closedRadians'] = -0.37
  pivot['releaseRadians'] = -0.035
  pivot['openRadians'] = 0.335
  molded(
    'MainPlane',
    [[(x, y, z) for z, y in UPPER] for x in (-916, -858, -300, 0, 300, 858, 916)],
    m['carbon'],
    pivot,
  )
  seam('GurneyFoot', [(-914, 15, 256), (914, 15, 256)], 2.7, m['mg'], pivot)
  billet('Gurney', (0, 20, 255), (1824, 9, 3), m['tray'], pivot, 0.75)

  def label(u, v):
    z = 101 - v
    return u, linear(UPPER[:11], z)[0] + 1.69, z

  print_on('WingWord', 'PROTO', label, 162, m['ice'], pivot, 0.187, 0.191, 1.573)
  for s, k in pair():
    for j in range(3):
      x = 660 + 74 * j
      seam(
        'Speedbar' + k + str(j),
        [label(s * x + z * 0.18, z) for z in run(-91, 94, 12)],
        1.76,
        m['flame'],
        pivot,
        5,
      )
    for j, x in enumerate((308, 728)):
      # Spar between the fixed surface and moving trunnion.
      ribs(
        'Neck' + k + str(j),
        s,
        [(2139, 767), (2188, 765), (2237, 800), (2213, 802), (2171, 788)],
        (x - 4, x + 4),
        m['mg'],
        par,
        1.75,
      )
      billet('Plate' + k + str(j), (s * x, -1, 8), (9, 36, 54), m['tray'], pivot, 3)
      seam(
        'CapPin' + k + str(j), [(s * (x - 7), 0, 0), (s * (x + 7), 0, 0)], 8.54, m['lip'], pivot, 10
      )
    for i, (a, b, r, mat) in enumerate(
      ((908, 924, 11, 'mg'), (920, 928, 17, 'lip'), (928, 931, 11, 'mg'))
    ):
      lathe(
        'Bushing' + k + str(i),
        [(s * z * 0.001, l * 0.001) for z, l in ((a, 1), (a, r), (b, r), (b, 1))],
        m[mat],
        pivot,
        0,
        steps=21,
      )
    tower(s, k, par, m)


def tower(s, k, par, m):
  # A two-step cut at the bottom of the end plate. The forward upright
  # runs to the lower crossbar and leaves the outer tyre face open.
  outline = [
    (1980, 527),
    (1980, 752),
    (1991, 810),
    (2047, 944),
    (2094, 1035),
    (2124, 1049),
    (2539, 1049),
    (2539, 703),
    (2506, 630),
    (2412, 464),
    (2110, 464),
    (2078, 519),
  ]
  ribs('EndPlate' + k, s, outline, (932, 946), m['carbon'], par, 2.24)
  ribs(
    'EndFoot' + k,
    s,
    [(1930, 229), (1930, 607), (2010, 617), (2147, 579), (2147, 185), (2097, 148), (2015, 144)],
    (931, 944),
    m['carbon'],
    par,
    2.6,
  )
  seam(
    'RimFire' + k,
    [(s * 946, y, z) for z, y in ((2036, 914), (2098, 1031), (2122, 1038), (2514, 1038))],
    2.5,
    m['flame'],
    par,
  )
  # Link cover and outboard adjuster.
  for j, (z, y) in enumerate(((2193, 796), (2266, 846), (2330, 818), (2292, 787))):
    seam('HingePin' + k + str(j), [(s * 940, y, z), (s * 949, y, z)], 6.75, m['nut'], par, 9)
  for j, (a, b) in enumerate(
    (((2193, 796), (2266, 846)), ((2266, 846), (2330, 818)), ((2330, 818), (2292, 787)))
  ):
    seam('DogBone' + k + str(j), [(s * 941, q[1], q[0]) for q in (a, b)], 8, m['tray'], par, 8)
  print_on(
    'WingLogo' + k,
    'EVO',
    lambda u, v: (s * 947.9, 949 + v, 2311 - s * u),
    89,
    m['ice'],
    par,
    0.161,
    0.18,
    1.127,
  )
  print_on(
    'WingMotors' + k,
    'PROTOTYPE',
    lambda u, v: (s * 947.9, 602 + v, 2309 - s * u),
    29,
    m['ice'],
    par,
    0.161,
    0.151,
    1.044,
  )
  nineteen(
    'Wing19' + k,
    lambda u, v: (s * 947.9, 699 + v, 2316 - s * u),
    84,
    m['flame'],
    par,
    0.18,
    0.185,
  )
  print_on(
    'WingFlag' + k,
    'V4',
    lambda u, v: (s * 948.2, 389 + v, 2051 - s * u),
    61,
    m['ice'],
    par,
    0.172,
    0.163,
    0.985,
  )
