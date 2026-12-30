"""Thin central spine and the blanked-off lamp towers of the record car."""

from math import cos, sin, sqrt, tau

from flugplatz.form import billet, pair, print_on
from kit import lathe, mount
from meuspath.form import boxpath, centre, curve, ease, molded, run, seam, skin, xyz

from .arches import BOW, U, front_edge, pod, shell
from .number import nineteen


def deck(x, z, h=0):
  u = abs(x) / 435
  y = curve(BOW, z)[0]
  camber = curve([(-2450, -5), (-2320, -24), (-2120, -1), (-1550, 17), (-1160, 22), (-900, 1)], z)[
    0
  ]
  return x, y + camber * (1 - u * u) + h, z


def top(parent, m):
  # The V meets the pod flash at the same station at each edge.
  def curve_z(i, x):
    return front_edge(i, 0) - 36 * (1 - (x / 435) ** 2) * ease(0, 1, i) * ease(5, 4, i)

  ts = run(0, 1, 17)[:-1] + run(1, 2, 4)[:-1] + run(2, 3, 3)[:-1] + [3, 4] + run(4.1, 5, 19)
  xs = run(-435, 435, 38)
  shell(
    'Peak',
    1,
    [[deck(x, curve_z(i, x)) for x in xs] for i in ts],
    [m['carbon'], m['ice'], m['flame'], m['coat']],
    lambda i, j: (0, 1, 1, 2, 3)[int(ts[i])],
    parent,
    True,
  )
  # Leave two actual openings in the top surface, behind the start number.
  for i, (a, b) in enumerate(((-1838.08, -1570), (-1570, -1519), (-1519, -1438), (-1438, -1118))):
    rows = run(a, b, max(5, round((b - a) / 19)))
    parts = ((-435, -238), (-45, 45), (238, 435)) if i == 1 else ((-435, 435),)
    for j, (left, right) in enumerate(parts):
      skin(
        f'Cover{i}_{j}',
        [[deck(x, z) for x in run(left, right, 32)] for z in rows],
        m['coat'],
        parent,
        flip=True,
      )
  for s, k in pair():
    # A forward-facing duct and transverse slats behind the lip.
    points = [(s * x, z) for x, z in ((45, -1570), (238, -1570), (238, -1519), (45, -1519))]
    skin(
      'Pit' + k,
      [[deck(x, z, h) for x, z in points] for h in (0, -6, -39)],
      m['mg'],
      parent,
      both=True,
      wrap=True,
    )
    skin(
      'Core' + k,
      [[deck(s * x, z, -39) for x in run(44, 239, 10)] for z in (-1571, -1518)],
      m['void'],
      parent,
      both=True,
    )
    for j in range(8):
      x = s * (55 + j * 24)
      seam(
        'Fret' + k + str(j),
        [deck(x, z, h) for z, h in ((-1569, -23), (-1521, -17))],
        2.5,
        m['lip'],
        parent,
        6,
      )
    seam(
      'PanelBoundary' + k,
      [deck(435 * s, z, 1) for z in run(-2447, -1120, 67)],
      1.38,
      m['gasket'],
      parent,
    )
    # Metering screws and the lock flush with the access panel.
    for j, (x, z) in enumerate(((347, -1645), (318, -1240), (325, -2160))):
      c = deck(s * x, z, 1.6)
      for i, (d, r, mat) in enumerate(((0, 12, 'tray'), (2.3, 8, 'lip'), (4, 3, 'dark'))):
        lathe(
          'Lock' + k + str(j) + str(i),
          [(-0.004, 0.0004), (-0.004, 0.001 * r), (0.001, 0.00091 * r), (0.001, 0.0004)],
          m[mat],
          parent,
          1,
          xyz((c[0], c[1] + d, c[2])),
          20,
        )
  seam('ServiceJoint', [deck(x, -1438, 0.61) for x in xs], 1.12, m['tray'], parent, 6)
  # Hand-drawn livery follows the crown. Increasing local U reads right
  # when seen from ahead of the car, looking in +Z.
  skin(
    'FrontPlate',
    [[deck(x, z, 2.4) for x in run(-213, 213, 24)] for z in run(-2160, -1715, 27)],
    m['ice'],
    parent,
    both=True,
  )
  skin(
    'PlateHeader',
    [[deck(x, z, 3.14) for x in run(-213, 213, 24)] for z in (-1783, -1715)],
    m['ink'],
    parent,
    both=True,
  )
  nineteen(
    'RaceNumber',
    lambda u, v: deck(-u, -1973 + v * 1.24, 4.1),
    192,
    m['ink'],
    parent,
    0.137,
    0.164,
  )
  print_on(
    'Series',
    'EVOLUTION',
    lambda u, v: deck(-u, -1748 + v, 4.2),
    33,
    m['ice'],
    parent,
    0.14,
    0.16,
    0.935,
  )
  print_on(
    'Team', 'PROTO', lambda u, v: deck(-u, -1362 + v, 2.2), 65, m['ink'], parent, 0.11, 0.169, 1.186
  )


def screens(parent, m):
  # Main opening stays transparent between two bowed fences.
  top = [deck(x, -2450) for x in run(-435, 435, 32)]
  rows = [
    [
      p,
      (p[0], p[1] - 8, -2454),
      (p[0], p[1] - 17, -2451),
      (p[0], p[1] - 26, -2443),
      (p[0], 208, -2280),
      (p[0], 269, -2013),
      (p[0], 307, -1861),
    ]
    for p in top
  ]
  skin('Chin', rows, m['carbon'], parent, both=True)
  billet('OilBlank', (0, 176, -2450), (259, 47, 27), m['tray'], parent, 9)
  billet('OilScreen', (0, 176, -2463), (225, 34, 4), m['void'], parent, 1.48)
  for j in range(22):
    x = -107 + j * 10.2
    seam('OilCore' + str(j), [(x, 161, -2466), (x, 193, -2466)], 0.92, m['lip'], parent, 5)
  for j in range(4):
    seam(
      'OilCross' + str(j),
      [(-111, 165 + j * 8, -2466), (111, 165 + j * 8, -2466)],
      0.82,
      m['lip'],
      parent,
      5,
    )
  for s, k in pair():
    # The pod rolls directly into the inside corner of this lip.
    boundary = [pod(s, -2450, u) for u in U]
    rows = [[p, (p[0], 88, p[2] + 3), (p[0], 76, p[2] + 12)] for p in boundary]
    # Move the lower outside end away from the upper return.
    skin('PortBase' + k, rows, m['carbon'], parent, both=True)
    skin(
      'BelowBlank' + k,
      [[pod(s, z, 1), (s * 442, 88, z)] for z in run(-2449, -1845, 27)],
      m['tray'],
      parent,
      both=True,
    )
    skin(
      'BowTunnel' + k,
      [[pod(s, z, 0), (s * 433, 100, z)] for z in run(-2450, -1839, 26)],
      m['tray'],
      parent,
      both=True,
    )
    for j, x in enumerate((186, 311)):
      molded(
        'Guide' + k + str(j),
        [
          [
            (s * (x + u), y, z)
            for z, u in (
              (-2423, 0),
              (-2411, 4),
              (-2345, 6),
              (-2008, 18),
              (-2014, 13),
              (-2343, -6),
              (-2411, -4),
            )
          ]
          for y in (122, 190)
        ],
        m['carbon'],
        parent,
      )
  billet('Throat', (0, 225, -1885), (869, 278, 29), m['void'], parent, 12)
  for j, x in enumerate(run(-385, 385, 23)):
    seam('ThroatFin' + str(j), [(x, 119, -1906), (x, 323, -1906)], 2.31, m['tray'], parent, 5)


def optics(s, k, parent, m):
  # Brake intake, gauze and fasteners in a black cover. The lower white
  # bar and the amber corner behind a short visor retain the game lights.
  x = s * 542
  y = 149
  z = -2454
  p = mount('BlankInlet' + k, xyz((x, y, z)), parent)
  for i, (points, mat) in enumerate(
    (
      (((-21, 53), (-17, 59), (-2, 61), (13, 67), (18, 54), (-13, 49)), 'tray'),
      (((-21.4, 49), (-23, 51), (-23, 53), (-19, 55.5), (-18, 52)), 'lip'),
      (((-17, 0.1), (-17, 50), (-8, 50), (-8, 0.1)), 'void'),
    )
  ):
    lathe('Mouth' + k + str(i), [xyz((a, r)) for a, r in points], m[mat], p, 2, steps=60)
  for i, a in enumerate(run(-44, 44, 11)):
    h = sqrt(48.5**2 - a * a)
    for j, row in enumerate(([(a, u, -19) for u in (-h, h)], [(u, a, -18) for u in (-h, h)])):
      seam(f'Gauze{k}{i}_{j}', row, 1.27, m['lip'], p, 5)
  for i, t in enumerate(run(0.42, tau + 0.42, 7)[:-1]):
    billet(
      'Rivet' + k + str(i), (57.25 * cos(t), 57.25 * sin(t), -20), (5.4, 5.4, 4.7), m['nut'], p, 2
    )

  def light(u, v, d=0):
    a = 641 + u
    return s * a, 129 + v - 0.085 * u, -2454 + u * 0.42 + d

  molded(
    'LightBezel' + k,
    [[light(u, v, d) for u, v in boxpath(52, 0, 72, 15, 9)] for d in (-7, 8)],
    m['mg'],
    parent,
    1,
  )
  centre(
    molded(
      'Head_' + k,
      [[light(u, v, d) for u, v in boxpath(44, 0, 55, 7.3, 4)] for d in (-9, -6)],
      m['head'],
      parent,
      0.7,
    )
  )
  centre(
    molded(
      'Signal_F' + k,
      [[light(u, v, d) for u, v in boxpath(111, 0, 7.7, 7.1, 4)] for d in (-8, -6)],
      m['signal'],
      parent,
      0.5,
    )
  )
  for j in range(5):
    a = 2 + j * 21.5
    seam(
      'Split' + k + str(j), [light(a, v, -9.48) for v in (-7.4, 7.4)], 0.87, m['gasket'], parent, 6
    )
  skin(
    'Shroud' + k,
    [[light(u, 13, d) for u in (-22, 128)] for d in (-14, 9)],
    m['tray'],
    parent,
    both=True,
  )


def nose(front, m):
  par = mount('Forebody', parent=front)
  top(par, m)
  screens(par, m)
  for s, k in pair():
    optics(s, k, par, m)
