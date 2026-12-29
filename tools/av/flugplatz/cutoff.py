"""Cutoffs, dashboard and the HV trunk to the right of the seat."""

from math import pi, sin

from kit import lathe, mount
from meuspath.form import ease, run, seam, skin, xyz

from .canopy import lower
from .form import billet, pair, path, print_on


def shelf(x, t):
  s = 1 if x >= 0 else -1
  u, h, z = lower(s, abs(x) / 478)
  end = -629 + 139 * ease(159, 330, x) + 110 * ease(-263, -422, x)
  top = 581 - 26 * (x / 478) ** 4
  return u, h * (1 - t) + top * t + 11 * sin(pi * t), z + (end - z) * t


def dashboard(trim, m):
  dash = mount('Plenum', parent=trim)
  rows = []
  for x in run(-478, 478, 103):
    u, y, z = shelf(x, 1)
    rows.append(
      [shelf(x, t) for t in run(0, 1, 21)]
      + [
        (u, y - 5, z + 8),
        (u, y - 11, z + 13),
        (u, y - 32, z + 17),
        (u, 404, z + 32),
        (u, 395, z + 17),
        (u, 389, z - 81),
      ]
    )
  skin('Fascia', rows, m['carbon'], dash, both=True)
  skin(
    'GlareMat',
    [r[1:18] for r in [[(x, y + 2.4, z) for x, y, z in row] for row in rows[6:-6]]],
    m['flock'],
    dash,
    both=True,
  )
  seam('FrontFold', [r[23] for r in rows], 2.55, m['mg'], dash)
  seam('LowerFold', [r[-3] for r in rows], 4.5, m['floor'], dash)
  for s, k in pair():
    x = s * 269
    u, y, z = shelf(x, 0.53)
    seam(
      'Compass' + k, [(x, 536, z - 21), (x, y + 2, z - 9), (x, y + 8, z)], 9, m['sock'], dash, 14
    )
    billet('Acquisition' + k, (x, y + 12, z), (63, 17, 39), m['flock'], dash, 6)
    for j, a in enumerate([0.28, 0.91]):
      x, y, z = shelf(s * (156 + 134 * j), a)
      lathe(
        'Retainer' + k + str(j),
        [(-0.005, 0.0054), (0.004, 0.0054), (0.006, 0.0024)],
        m['mg'],
        dash,
        1,
        xyz((x, y, z)),
        steps=7,
      )
  tx, ty, tz = shelf(269, 0.53)
  seam(
    'TransponderWire',
    path(
      [
        (tx + 12, ty + 14, tz),
        (tx + 26, ty + 19, tz + 69),
        (311, 596, -598),
        (338, 582, -557),
        (349, 567, -511),
        (355, 526, -463),
        (345, 456, -493),
      ]
    ),
    2.68,
    m['rubber'],
    dash,
  )
  for j, (x, r) in enumerate([(-92, 7), (-40, 6), (9, 8)]):
    x, h, z = shelf(x, 0.47)
    lathe(
      'Witness' + str(j),
      [(-0.008, 0.017), (0.007, 0.016), (0.008, 0.011), (0.012, 0.007), (0.012, 0.001)],
      m['frit'],
      dash,
      1,
      xyz((x, h, z)),
      steps=18,
    )
    lathe(
      'Cap' + str(j),
      [(0.008, 0.004), (0.012, r * 0.001), (0.016, r * 0.001), (0.017, 0.002)],
      m['dial' if j == 2 else 'mg'],
      dash,
      1,
      xyz((x, h, z)),
      steps=10,
    )
  cell = mount('MasterPanel', xyz((284, 459, -455)), dash)
  cell.rotation_euler.z = -0.483
  cell.rotation_euler.x = -0.131
  billet('Backplate', (0, 0, -54), (207, 224, 107), m['floor'], cell, 15)
  billet('FusePanel', (0, 3, 4), (202, 209, 13), m['carbon'], cell, 6)
  billet('Breaker', (0, 48, 11), (169, 92, 16), m['sock'], cell, 6)
  billet('Guard', (0, 48, 19), (162, 85, 7), m['mg'], cell, 3)
  billet('Legend', (0, 48, 21), (159, 82, 8), m['flock'], cell, 3)
  for i, (x, y, r, key) in enumerate(
    [
      (-60, 51, 10, 'hot'),
      (-25, 44, 13, 'lemon'),
      (31, 43, 29, 'hot'),
      (-51, -38, 12, 'mg'),
      (0, -38, 12, 'rubber'),
      (51, -38, 12, 'mg'),
    ]
  ):
    label = str(i)
    z = 26 if i < 3 else 12
    grip = mount('Trip' + label, xyz((x, y, z)), cell)
    lathe(
      'Collar' + label,
      [(-0.01, 0.007), (-0.003, 0.001 * r + 0.004), (0.006, 0.001 * r + 0.004), (0.006, 0.003)],
      m['lemon' if i == 2 else 'graphite'],
      grip,
      2,
      steps=27,
    )
    lathe(
      'Switch' + label,
      [
        (0.004, 0.003),
        (0.009, 0.00069 * r),
        (0.013, 0.001 * r),
        (0.020, 0.001 * r),
        (0.023, 0.00083 * r),
        (0.023, 0.001),
      ],
      m[key],
      grip,
      2,
      steps=22,
    )
    if i > 2:
      billet('Rocker' + label, (0, 0, 25), (4, 13, 7), m['dial'], grip, 1.65, (0.22, 0, 0))
    if i == 1:
      billet('Toggle', (-3, 3, 34), (10, 49, 16), m['hot'], grip, 4, (0.062, 0.135, 0.22))
    if i == 2:
      print_on('StopID', 'STOP', lambda u, v: (u, v, 23.8), 8, m['dial'], grip)
  for i, t in enumerate(['HV', 'PUMP', 'FAN']):
    print_on(
      'ToggleID' + str(i), t, lambda u, v, i=i: (u + 51 * (i - 1), v - 13, 12), 8, m['dial'], cell
    )
  for i, (x, y) in enumerate([(-89, 92), (89, 92), (-89, -87), (89, -87)]):
    lathe(
      'BoltID' + str(i),
      [(0.007, 0.006), (0.014, 0.007), (0.017, 0.003), (0.018, 0.001)],
      m['mg'],
      cell,
      2,
      xyz((x, y, 0)),
      steps=6,
    )
  billet('Catch', (88, 106, -9), (20, 74, 20), m['floor'], cell, 5)
  billet('Release', (88, 107, 3), (14, 53, 5), m['lemon'], cell, 2)
  seam(
    'PullArrow',
    [(88, 93, 6), (88, 122, 6), (84, 114, 6), (92, 114, 6), (88, 122, 6)],
    1.34,
    m['void'],
    cell,
  )
  voltage(trim, m)


def voltage(trim, m):
  bus = mount('Bus', parent=trim)
  billet('Store', (306, 243, 28), (205, 281, 715), m['mg'], bus, 16)
  billet('Isolator', (308, 387, 28), (213, 26, 727), m['hub'], bus, 7)
  billet('LidHV', (307, 399, 34), (204, 14, 716), m['floor'], bus, 6)
  billet('Charger', (286, 443, 152), (110, 87, 158), m['sock'], bus, 8)
  billet('Fuse', (314, 451, -143), (148, 102, 93), m['rubber'], bus, 9)
  billet('Tab', (326, 499, -146), (94, 34, 72), m['hv'], bus, 6)
  seam(
    'IsolationLoop',
    path([(310, 516, -153), (308, 541, -143), (348, 541, -143), (351, 513, -151)]),
    5.56,
    m['rubber'],
    bus,
  )
  print_on('HighVoltage', 'HV', lambda x, y: (x + 327, y + 499, -109), 17, m['void'], bus)
  for j, z in enumerate([-295, -67, 267, 347]):
    for i, x in enumerate([223, 388]):
      lathe(
        'LidPin' + str(j) + str(i),
        [(0.403, 0.008), (0.410, 0.008), (0.413, 0.006), (0.413, 0.002)],
        m['mg'],
        bus,
        1,
        (x * 0.001, 0, z * 0.001),
        steps=6,
      )
  for j, dx in enumerate([-17, 17]):
    p = [(282 + dx, 441, 133), (282 + dx, 441, 63), (307 + dx, 447, -25), (302 + dx, 447, -105)]
    seam('BatteryCable' + str(j), path(p), 10.7, m['hv'], bus, 18)
    seam('Clamp' + str(j), [(282 + dx, 441, 94), (282 + dx, 441, 44)], 14.8, m['seal'], bus, 16)
    seam(
      'ReturnHV' + str(j),
      path(
        [(283 + dx, 454, 207), (308 + dx, 481, 256), (335 + dx, 503, 323), (319 + dx, 490, 462)]
      ),
      11,
      m['hv'],
      bus,
      18,
    )
    for n in range(4):
      z = 35 + 5 * n
      lathe(
        'Braid' + str(j) + str(n),
        [(0, 0.013), (0.002, 0.016), (0.004, 0.013)],
        m['hub'],
        bus,
        2,
        xyz((286 + dx, 442, z)),
        steps=15,
      )
  for i in (0, 1):
    x = 205 - i * 1.5
    seam(
      'Caution' + str(i),
      [(x, 343, 6), (x, 237, -57), (x, 237, 69), (x, 343, 6)],
      6 - 2 * i,
      m['lemon' if i else 'rubber'],
      bus,
    )
  seam('Flash', [(201, 311, 16), (201, 285, -4), (201, 285, 15), (201, 255, 2)], 4, m['lemon'], bus)
