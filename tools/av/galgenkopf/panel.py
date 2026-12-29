"""Two fixed, independently recessed 10-inch displays with live channels.

The face represented in millimetres measures 232 by 104. Only the three
numeric fields come from CabinDials. Keep the torque and recovery paths
separate: an exhaust generator can run at the same time as the front axle.
"""

from math import cos, sin, tau

from flugplatz.form import billet, pair, print_on
from kit import material, mount
from meuspath.form import boxpath, molded, run, seam, skin, xyz


def flat(key, p, m):
  def rim(w, h, r, z):
    return [(x, y, z) for x, y in boxpath(0, 0, w, h, r, steps=7)]

  molded(
    key + 'Case',
    [rim(96, 45, 19, -36), rim(117, 52, 12, -26), rim(125, 60, 14, -13), rim(125, 60, 13, -6)],
    m['tray'],
    p,
  )
  skin(
    key + 'Edge',
    [
      rim(125, 60, 13, -9),
      rim(126, 61, 12, -6),
      rim(126, 61, 12, -3),
      rim(124.5, 59.5, 11, -0.56),
      rim(121, 56, 10, -0.56),
      rim(120, 55, 9, -3),
    ],
    m['mach'],
    p,
    wrap=True,
    both=True,
  )
  molded(
    key + 'Glass',
    [rim(124.1, 59, 11, -3.8), rim(124, 58.6, 11, -1.7), rim(122.8, 57.7, 11, -1.09)],
    m['wax'],
    p,
  )
  molded(
    key + 'Face', [rim(116.1, 52.1, 6.64, -1), rim(116, 52, 6.6, -0.12)], m['oled'], p, smooth=False
  )


def mark(key, label, x, y, h, m, p):
  print_on(key, label, lambda a, b: (x + a, y + b, 0.46), h, m, p, w=0.127, spacing=0.864)


def bar(key, x, y, w, h, ink, p, m):
  billet('Scale' + key, (x + w / 2, y, 0.248), (w, h, 0.46), m['graph'], p)
  g = mount(key, xyz((x, y, 0.55)), p)
  billet('Level' + key, (w / 2, 0, 0), (w, h, 0.34), ink, g)
  return g


def cluster(p, m):
  flat('Instrument', p, m)
  mark('GearLabel', 'GEAR', -85, -31, 7, m['cool'], p)
  mark('SpeedLabel', 'KM/H', -15, -31, 8, m['legend'], p)
  mark('RPMLabel', 'RPM', 71, -24, 7, m['legend'], p)
  # Three independent fields. Place a thin open frame around the gear.
  shape = list(boxpath(-85, -4, 20, 20, 6))
  seam('GearBox', [(x, y, 0.38) for x, y in shape + [shape[0]]], 0.879, m['cool'], p)
  seam('WideDivider', [(31, y, 0.42) for y in (-28, 14)], 0.524, m['graph'], p)
  for i in range(12):
    x = -104.5 + 19 * i
    ink = m['hotLCD' if i > 9 else 'legend']
    for j, c in enumerate(str(i)):
      px = x + 5.36 * (j - 0.5 * (len(str(i)) - 1))
      key = 'RPMMark' + str(i) + 'Place' + str(j)
      if c == '1':
        seam(
          key, [(px - 1.81, 31.3, 0.46), (px + 0.1, 33, 0.46), (px + 0.1, 27, 0.46)], 0.444, ink, p
        )
      else:
        mark(key, c, px, 30, 6.2, ink, p)
    billet('RpmTick' + str(i), (x, 36, 0.42), (1.2, 3, 0.57), ink, p)
  bar('RPMRamp', -104.5, 41.5, 209, 6.3, m['cool'], p, m)
  billet('LimitZone', (98.79, 46.72, 0.46), (11.422, 1.37, 0.5), m['hotLCD'], p)
  bar('StateOfCharge', -73, -41, 105, 5.1, m['recover'], p, m)
  mark('EnergyTitle', 'SOC', -90, -41, 7, m['recover'], p)
  bar('FlapTravel', 77, -41, 29, 5.1, m['boostBlue'], p, m)
  for label, c in [('DRSOn', 'boostBlue'), ('DRSOff', 'graph')]:
    mark(label, 'DRS', 58, -41, 7.3, m[c], p)
  # Separate support and wiring at the shelf under the tablet.
  for s, k in pair():
    billet('MonitorFoot' + k, (s * 84, -90, -22), (23, 105, 29), m['tray'], p, 8)
    billet('FootTrim' + k, (s * 84, -65, -9), (17, 14, 5), m['mg'], p, 2)
  seam(
    'HarnessScreen',
    [(0, -145, -65), (0, -101, -61), (0, -46, -42), (0, -35, -18)],
    10,
    m['tray'],
    p,
  )


def terminal(p, m):
  flat('Power', p, m)
  mark('PowerTitle', 'HYBRID', -66, 38, 9.4, m['legend'], p)
  mark('EnergyScale', 'DRIVE', 30, 38, 7.5, m['cool'], p)
  mark('BackScale', 'REGEN', 85, 38, 7.5, m['recover'], p)
  seam('Keyline', [(-105, 29, 0.48), (105, 29, 0.48)], 0.76, m['graph'], p)
  # Transparent conceptual plan of the layout, nose above the driver.
  for s, k in pair():
    seam(
      'FrameDiagram' + k,
      [
        (s * x - 66, y, 0.43)
        for x, y in [
          (0, 23),
          (14, 22),
          (18, 16),
          (19, 7),
          (15, -1),
          (15, -12),
          (20, -22),
          (19, -36),
          (0, -39),
        ]
      ],
      0.853,
      m['legend'],
      p,
    )
    for j, y in enumerate((12, -26)):
      billet('TireDiagram' + k + str(j), (s * 18 - 66, y, 0.64), (6.2, 12, 0.65), m['mg'], p)
      billet('AxleDiagram' + k + str(j), (s * 7.5 - 66, y, 0.43), (15, 1.74, 0.47), m['graph'], p)
    billet('FrontDriveDiagram' + k, (s * 6 - 66, 12, 0.85), (9, 6, 0.71), m['cool'], p)
    seam('VBank' + k, [(-66, -25, 1.12), (-66 + s * 7, -20, 1.12)], 2, m['warm'], p)
  for j, y in enumerate((3, -3, -9)):
    billet('Storage' + str(j), (-66, y, 0.48), (11, 4, 0.52), m['recover'], p)
  for i, (y, label, k, c) in enumerate(
    [
      (18, 'V6', 'Combustion', 'warm'),
      (4, 'K', 'CrankDrive', 'cool'),
      (-10, 'F', 'AxlePower', 'cool'),
      (-24, 'H', 'CompressorDraw', 'cool'),
      (-38, 'B', 'BrakeRecovery', 'recover'),
    ]
  ):
    mark('Source' + str(i), label, -24, y, 8.51, m['legend'], p)
    bar(k, -8, y, 54 if i == 3 else 111, 6.37, m[c], p, m)
  # Split the H trace into two channels, allowing it to show the electrical
  # power at either end of the shaft without double-counting output.
  bar('ExhaustRecovery', 49, -24, 54, 6.37, m['recover'], p, m)
  billet('ShaftDivider', (47.5, -24, 0.44), (1.12, 8, 0.41), m['legend'], p)
  for x, c in [(6, 'cool'), (61, 'recover')]:
    seam(
      'KeyLamp' + c,
      [(x + 2.55 * cos(a), 38 + 2.55 * sin(a), 0.69) for a in run(0, tau, 14)],
      1.13,
      m[c],
      p,
    )


def monitors(spec, cabin, console, m):
  m.update(
    oled=material('ActiveScreen', 0x050D16, 0.752, 0.279),
    graph=material('MeterBacking', 0x1E3039, 0.8, 0.182, 0x162127),
    legend=material('TrackText', 0x90B4C2, 0.572, 0.14, 0xB4D1E8),
    hotLCD=material('Exclusion', 0xF43629, 0.5, 0.091, 0xE2331D),
    cool=material('Actuation', 0x12CBD7, 0.559, 0.17, 0x07DDEA),
    recover=material('EnergyIn', 0x57DD81, 0.552, 0.17, 0x48E78A),
    boostBlue=material('AeroStatus', 0x418BE8, 0.56, 0.144, 0x417FE5),
    warm=material('FirePower', 0xF4A245, 0.54, 0.174, 0xF18219),
  )
  eye = spec['cameras']['Eye']
  dial = mount('DialMount', (0, 0.724 - spec['ride'] - eye[1], -0.572 - eye[2]), cabin)
  dial.rotation_euler.x = -0.19
  dial['fixedLCD'] = True
  cluster(dial, m)
  terminal(console, m)
