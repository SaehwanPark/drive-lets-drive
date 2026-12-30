"""Pilot's tub, lower switch bank, cooling nozzle and camera repeater."""

from math import cos

from flugplatz.form import billet, pair, path
from galgenkopf.drive import can
from kit import material, mount
from meuspath.form import curve, run, seam, skin, xyz

from .canopy import roof, screen
from .yoke import legend


def scuttle(par, m):
  # Cover the electric machine and cable duct. The top runs down to the side
  # coamings rather than intersecting the windscreen at its base.
  sections = [
    (-1191, 204, 586, 456),
    (-1120, 296, 601, 443),
    (-1002, 365, 597, 426),
    (-920, 406, 589, 431),
    (-772, 424, 566, 458),
    (-708, 425, 562, 475),
    (-690, 424, 558, 489),
    (-683, 419, 553, 502),
  ]
  rows = []
  for z in run(-1191, -683, 37):
    w, y, h = curve(sections, z)
    row = []
    for u in run(-1, 1, 39):
      row.append((u * w, y - 13 * u * u - 39 * u**8, z + 0.083 * w * u**4))
    rows.append(row)
  skin('DashPad', rows, m['velour'], par, flip=True)
  lip = rows[-1]
  skin(
    'ShelfFace',
    [
      [
        (x, y, z),
        (x, y - 6, z + 5),
        (x, y - 12, z + 8),
        (x, y - 22, z + 9),
        (x, y - 66, z - 21),
        (x, h, z - 36),
      ]
      for x, y, z in lip
    ],
    m['carbon'],
    par,
    both=True,
  )
  seam('BoundEdge', [(x, y - 8, z + 6) for x, y, z in lip], 2.25, m['trim'], par, 7)
  seam('DashJoin', [(x, y - 24, z + 8) for x, y, z in lip], 1.71, m['gasket'], par, 7)
  for s, k in pair():
    for i in range(2):

      def mark(u, i=i, s=s):
        z = -920 + 74 * u + i * 17
        w, y, _ = curve(sections, z)
        a = s * (0.426 + 0.359 * u)
        return (a * w, y - 13 * a * a - 39 * a**8, z + 0.083 * w * a**4)

      seam('FogNozzle' + k + str(i), [mark(a) for a in run(0, 1, 16)], 5.2, m['seal'], par)
  billet('PedalWall', (0, 309, -1129), (728, 459, 37), m['well'], par, 11)
  for s, k in pair():
    billet('TunnelClose' + k, (s * 363, 336, -938), (39, 415, 372), m['well'], par, 14)
  billet('KneeGuard', (76, 451, -769), (564, 107, 107), m['well'], par, 18)
  billet('RackBase', (91, 381, -709), (160, 137, 120), m['carbon'], par, 22)
  billet('HeelTray', (0, 141, -654), (726, 35, 962), m['tray'], par, 15)


def reveal(s, k, par, m):
  # A dark step inside the painted sill, with an exposed plait and latch.
  us = run(0.69, 2.72, 70)
  edge = [screen(s, u, -0.083, -20) for u in us]
  rows = []
  for x, y, z in edge:
    rows.append(
      [
        (x, y, z),
        (x - s * 12, y - 12, z),
        (s * 395, y - 29, z),
        (s * 382, y - 61, z),
        (s * 373, 260, z),
        (s * 328, 144, z),
      ]
    )
  skin('InnerSide' + k, rows, m['carbon'], par, both=True)
  seam(
    'Hose' + k,
    [(s * 379, 309 + 70 * cos(v), v * 744 - 842) for v in run(0, 1.727, 36)],
    12,
    m['tray'],
    par,
  )
  seam('SillBead' + k, [r[1] for r in rows], 3.6, m['seal'], par)
  for j, z in enumerate((-781, -737, -219, 144, 340)):
    y = 391 + z * 0.026
    billet('ReleaseStop' + k + str(j), (s * 375, y, z), (22, 43, 21), m['tray'], par, 4)
    can(
      'ReleaseBolt' + k + str(j),
      (s * 358, y, z),
      [(-4, 1), (-4, 7), (4, 7), (4, 1)],
      m['nut'],
      par,
      0,
    )
  billet('LatchHousing' + k, (s * 378, 439, -361), (42, 39, 220), m['tray'], par, 8)
  seam(
    'DoorPull' + k,
    [(s * 352, 454, -450), (s * 332, 479, -423), (s * 331, 478, -282), (s * 358, 434, -255)],
    11,
    m['mg'],
    par,
  )
  seam('LeverTip' + k, [(s * 339, 478, -349), (s * 303, 466, -354)], 6.9, m['web'], par, 8)
  # A stitched sleeve covers the lower mounting bar of each pillar.
  seam(
    'SailPull' + k, [screen(s, 1.012, v, -21) for v in run(0.071, 0.82, 22)], 13, m['velour'], par
  )
  for j, u in enumerate((0.949, 1.022)):
    seam(
      'SailTape' + k + str(j),
      [screen(s, u, v, -21) for v in run(0.013, 0.991, 34)],
      2.12,
      m['seal'],
      par,
      6,
    )
  for j, v in enumerate((0.097, 0.86)):
    seam(
      'SailFastener' + k + str(j), [screen(s, 0.971, v, d) for d in (-22, -29)], 5.43, m['lip'], par
    )


def switches(par, m):
  block = mount('PowerPanel', xyz((311, 418, -596)), par)
  block.rotation_euler.z = -0.367
  block.rotation_euler.x = -0.278
  billet('FuseBox', (0, 0, -28), (136, 304, 94), m['tray'], block, 11)
  billet('PanelOverlay', (0, 0, 21), (127, 292, 6), m['carbon'], block, 2)
  billet('Pad', (0, 29, 27), (104, 141, 5), m['mg'], block, 2)
  for i, word in enumerate(('N', 'R', 'PAGE', 'DIM', 'PIT', 'RAIN', 'FAN', 'DATA')):
    x = -23 + 46 * (i % 2)
    y = 81 - 34 * (i // 2)
    billet('LightKey' + str(i), (x, y, 32), (36, 27, 11), m['frost'], block, 4)
    legend('Push' + str(i), word, (x, y, 38.1), 6.25, m['ink'], block)
  for i, (name, hue, x) in enumerate((('MAIN', 'grass', -31), ('IGN', 'red', 31))):
    legend('Power' + str(i), name, (x, -53, 27), 8, m['paper'], block)
    can(
      'Contact' + name,
      (x, -79, 24),
      [(0, 0.2), (0, 19), (6, 19), (9, 15), (9, 0.2)],
      m['tray'],
      block,
    )
    can('LED' + name, (x, -79, 32), [(0, 0.2), (0, 14), (6, 12), (8, 9), (8, 0.2)], m[hue], block)
  for j in (-1, 1):
    for i in (-1, 1):
      can(
        'PowerFastener' + str(j) + str(i),
        (j * 53, i * 134, 23),
        [(0, 0.2), (0, 5), (4, 5), (4, 0.2)],
        m['lip'],
        block,
      )
  billet('GuardPlate', (0, 118, 27), (76, 32, 6), m['lemon'], block, 2)
  billet('Kill', (0, 118, 36), (36, 24, 18), m['web'], block, 4)
  legend('KillName', 'OFF', (0, 118, 45.98), 7, m['ice'], block)
  legend('FireLabel', 'FIRE', (0, -114, 25.81), 9, m['amber'], block)
  billet('FireButton', (0, -131, 31), (52, 18, 16), m['lock'], block, 5)
  for i in (-1, 1):
    seam(
      'SwitchLead' + str(i),
      path(
        [
          (304 + i * 24, 301, -561),
          (300 + i * 26, 254, -526),
          (297 + i * 25, 218, -339),
          (303 + i * 30, 201, -286),
        ]
      ),
      7,
      m['tray'],
      par,
    )


def monitor(par, m):
  # The actual rear view is rendered by the vehicle's existing camera
  # pass. Reserve the leftmost part of the upper strip for its video.
  p = mount('Repeater', xyz((-158, 902, -487)), par)
  p.rotation_euler.z = 0.389
  p.rotation_euler.x = 0.118
  billet('DisplayTray', (0, 0, -13), (212, 62, 29), m['carbon'], p, 8)
  billet('RubberRim', (0, 0, 1), (201, 53, 6), m['grasp'], p, 2)
  skin(
    'ReturnImage',
    [[(x, y, 4.2) for x in (-94.5, 94.5)] for y in (-23, 23)],
    material('RearVideo', 0x1C2C39, 0.273, 0.22),
    p,
  )
  for s, k in pair():
    billet('MountArm' + k, (s * 62, 38, -6), (12, 42, 13), m['tray'], p, 4)
    can('VideoBolt' + k, (s * 99, 0, 2), [(0, 0.23), (0, 2.94), (3, 2.94), (3, 0.23)], m['lip'], p)
  seam(
    'Coax',
    path([(-92, 12, -11), (-101, 23, -17), (-85, 51, -15), (-23, 54, -19)]),
    3,
    m['gasket'],
    p,
  )


def tub(trim, m):
  par = mount('Tub', parent=trim)
  m.update(
    velour=material('Flock', 0x25262C, 0.94),
    frost=material('FrostedKeys', 0xB6D5F3, 0.472, 0.15, 0x85B9E7),
  )
  scuttle(par, m)
  for s, k in pair():
    reveal(s, k, par, m)
  switches(par, m)
  monitor(par, m)
  # The inner shroud lies below the roof feed and telemetry hardware.
  rows = [[roof(1, z, t, -18) for t in run(-1, 1, 30)] for z in run(-534, 150, 45)]
  skin('OverheadTrim', rows, m['velour'], par, both=True)
  # Triangular backing pieces terminate the bright external roof return.
  for s, k in pair():
    seam('SealPipe' + k, [roof(s, z, 0.89, -22) for z in run(-463, 251, 34)], 4.71, m['seal'], par)
