"""Centre spine and bridge trim between the seats of the two-seat hybrid."""

from math import cos, sin, tau

from flugplatz.form import billet, pair, path, print_on
from kit import material, mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .drive import can


def arch(par, m):
  # The support gets narrower and lower towards the belt latches. It
  # hides the insulated cables and allows the right calf to clear it.
  keys = [
    (-837, 152, 373),
    (-675, 143, 378),
    (-459, 124, 363),
    (-224, 104, 294),
    (-116, 101, 262),
    (60, 112, 285),
    (218, 141, 392),
    (380, 193, 569),
    (463, 206, 801),
  ]
  for s, k in pair():
    rows = []
    for z in run(-837, 463, 81):
      w, h = curve(keys, z)
      rows.append(
        [
          (s * x, y, z)
          for x, y in [
            (w + 13, 119),
            (w + 7, 162),
            (w + 5, 208),
            (w + 4, h - 34),
            (w, h - 19),
            (w - 5, h - 11),
            (w - 14, h - 4),
            (w - 28, h - 0.87),
            (w - 59, h),
            (0, h),
          ]
        ]
      )
    skin('SpineBridge' + k, rows[:44], m['carbon'], par, both=True)
    skin('SpineTrim' + k, rows[43:], m['hide'], par, both=True)
    seam('TunnelStitch' + k, [row[6] for row in rows[43:]], 1.21, m['cord'], par)
    seam('TunnelEdge' + k, [row[4] for row in rows[:44]], 1.67, m['under'], par)
    for i, z in enumerate((-467, -206)):
      w, y = curve(keys, z)
      can(
        'QuarterTurn' + k + str(i),
        (s * (w + 4), y - 42, z),
        [(s * a, r) for a, r in [(-3, 1), (-3, 8), (2, 8), (3, 6), (3, 1)]],
        m['mg'],
        par,
        0,
      )
  billet('CenterBag', (0, 420, 352), (221, 217, 143), m['tray'], par, 36, (-0.32, 0, 0))


def controls(par, m):
  plate = mount('CommandBridge', xyz((0, 326, -289)), par)
  plate.rotation_euler.x = -1.293
  outline = path(
    [
      (0, -135),
      (40, -134),
      (64, -127),
      (71, -111),
      (70, -21),
      (64, 19),
      (42, 56),
      (26, 76),
      (18, 103),
      (16, 185),
      (0, 198),
    ],
    4,
  )
  shape = [*outline, *[(-x, y) for x, y in reversed(outline[1:-1])]]

  def loop(t, z):
    return [
      (x * t, y * t, z + max(-y - 91, 0) ** 2 * 0.0015 + max(y - 56, 0) ** 2 * 0.00027)
      for x, y in shape
    ]

  molded(
    'ControlArch', [loop(1.03, -48), loop(1.02, -7), loop(1, 1), loop(0.99, 4)], m['wax'], plate
  )
  skin(
    'BrightEdge',
    [loop(1, -5), loop(1.017, 1), loop(1, 5), loop(0.973, 7), loop(0.913, 7), loop(0.893, 3)],
    m['mach'],
    plate,
    wrap=True,
    both=True,
  )
  for i, (d, r, h, c) in enumerate(
    [
      (5, 24, 7, 'mach'),
      (12, 21, 3, 'accent'),
      (15, 18, 1, 'ringLight'),
      (14, 16, 3, 'wax'),
      (17, 14, 2, 'accent'),
    ]
  ):
    can(
      'Ignition' + str(i),
      (0, 38, d),
      [(0, 0.1), (0, r), (h - 0.6, r), (h, r - 0.8), (h, 0.1)],
      m[c],
      plate,
    )
  print_on('Start', 'START', lambda u, v: (u, v + 38, 19.4), 3.95, m['frost'], plate)
  seam(
    'StartArrow',
    [(12 * cos(a), 38 + 12 * sin(a), 19.5) for a in run(0.45, tau - 0.94, 28)],
    0.43,
    m['frost'],
    plate,
  )
  for j, (x, y, w, h) in enumerate([(0, -23, 103, 35), (0, -90, 94, 55)]):
    billet('Keyboard' + str(j), (x, y, 6), (w, h, 10), m['tray'], plate, 4)
  for i, label in enumerate(('R', 'N', 'D')):
    y = -88
    x = (i - 1) * 30
    billet('Selector' + label, (x, y, 14), (25, 34, 8), m['mg'], plate, 3)
    print_on('Cap' + label, label, lambda u, v, x=x: (x + u, v - 88, 18.6), 9, m['frost'], plate)
  for j, label in enumerate(('ESP', 'A', 'LIFT')):
    x = (j - 1) * 33
    billet('Key' + str(j), (x, -22, 13), (29, 26, 8), m['wax'], plate, 3)
    print_on(
      'KeyTitle' + str(j),
      label,
      lambda u, v, x=x: (x + u, v - 22, 17.4),
      5,
      m['accent' if j == 1 else 'frost'],
      plate,
    )
  seam(
    'HazardSwitch',
    [(-9, -29, 17.9), (0, -14, 17.9), (9, -29, 17.9), (-9, -29, 17.9)],
    0.87,
    m['ringLight'],
    plate,
  )
  for s, k in pair():
    seam(
      'StrakeEdge' + k,
      [(s * 8, 87, 5.9), (s * 8, 114, 6.4), (s * 8, 179, 10)],
      2.4,
      m['tray'],
      plate,
    )


def tunnel(trim, m):
  m['ringLight'] = material('ButtonFire', 0xFF3623, 0.385, 0.168, 0xEF2418)
  p = mount('BetweenSeats', parent=trim)
  arch(p, m)
  controls(p, m)
