"""B194, B196 and B198. A rising console and the short gated PDK lever."""

from math import atan, pi

from kit import block, lathe, mount

from .form import boxpath, curve, ease, molded, run, seam, xyz
from .instruments import printline


def media(parent, m):
  p = mount('HeadUnit', (0, 0.615, -0.354), parent)
  p.rotation_euler.x = -0.112
  block('Stack', (0, -0.044, -0.091), (0.239, 0.26, 0.153), m['seat'], p, 0.016)
  block('DisplayTrim', (0, 0, -0.006), (0.216, 0.149, 0.022), m['seal'], p, 0.007)
  block('TouchGlass', (0, 0.009, 0.005), (0.196, 0.112, 0.005), m['gloss'], p, 0.002)
  block('DiscSlot', (0, -0.059, 0.006), (0.131, 0.003, 0.003), m['throat'], p)
  for s, k in ((-1, 'L'), (1, 'R')):
    ribs = []
    for z, y in ((-6, 89), (-6, -2), (-3, -62), (7, -99), (31, -129), (72, -146), (112, -163)):
      ribs.append([(s * x, y, w) for x, w in boxpath(111, z, 10, 13, 9)])
    molded('Riser' + k, ribs, m['trim'], p)
    seam('ConsoleThread' + k, [r[3] for r in ribs], 1.1, m['yarn'], p)
    lathe(
      'Dial' + k,
      [
        xyz((z, r))
        for z, r in ((-25, 1), (-22, 17), (2, 17), (6, 15), (9, 16), (22, 16), (23, 12), (22, 1))
      ],
      m['piping'],
      p,
      2,
      xyz((s * 85, -84, 0)),
      steps=36,
    )
    lathe(
      'Knurl' + k,
      [xyz((z, r)) for z, r in ((14, 15), (16, 17), (19, 17), (20, 15))],
      m['forged'],
      p,
      2,
      xyz((s * 85, -84, 0)),
      steps=36,
    )
  for j, word in enumerate(('FM', 'AM', 'MAP', 'CAR', 'CD', 'P', 'RPM', 'A/C')):
    x = (j % 4 - 1.5) * 32
    y = -75 - 16 * (j // 4)
    key = str(j)
    block('MediaKey' + key, xyz((x, y, -4)), (0.031, 0.015, 0.023), m['scuff'], p, 0.002)
    printline('Abbr' + key, word, x, y, 8.2, 4.8, m['chalk'], p)
  v = mount('Climate', (0, -0.132, 0.028), p)
  v.rotation_euler.x = -0.785
  block('Heater', (0, 0, -0.013), (0.213, 0.065, 0.029), m['seal'], v, 0.006)
  block('HeaterLCD', (0, 0.012, 0.003), (0.073, 0.019, 0.005), m['gloss'], v, 0.001)
  for i in range(8):
    x = (i - 3.5) * 25
    key = str(i)
    block('HeaterKey' + key, xyz((x, -14, 3)), (0.024, 0.018, 0.008), m['trim'], v, 0.002)
    block('HeaterMark' + key, xyz((x, -16, 7)), (0.011, 0.003, 0.002), m['forged'], v)
  for j, x in enumerate((-86, -49, 49, 86)):
    block('Adjust' + str(j), xyz((x, 14, 4)), (0.022, 0.007, 0.014), m['forged'], v, 0.002)


def pdk(plate, m):
  # The front of the gate descends into its own returned metal bezel.
  for name, d, r, w, mat in (
    ('Gate', 13.25, 91, 70, 'gasket'),
    ('PDKBezel', 15.1, 82, 59, 'forged'),
    ('Well', 16.32, 71, 52, 'channel'),
    ('Track', 17.57, 66, 45, 'rim'),
  ):
    molded(
      name,
      [[(x, y, z) for x, z in boxpath(0, -151, w, r, 13)] for y in (5, d)],
      m[mat],
      plate,
      smooth=False,
    )
  for j, x in enumerate((-6, 6)):
    block('TrackMark' + str(j), xyz((x, 19, -152)), (0.006, 0.002, 0.128), m['pull'], plate)
  top = mount('Legend', (0, 0.018, 0), plate)
  top.rotation_euler.x = -pi / 2
  for i, a in enumerate('PRND'):
    printline('Gate' + a, a, -59, 198 - 28 * i, 0, 7, m['chalk'], top)
  for i, a in enumerate('+-'):
    printline('GateManual' + str(i), a, 59, 178 - 50 * i, 0, 7, m['chalk'], top)
  block('Selected', (-0.048, 0.019, -0.114), (0.009, 0.003, 0.005), m['hot'], plate, 0.0009)
  lever = mount('Selector', xyz((0, 19, -127)), plate)
  rows = []
  for y in run(0, 142, 47):
    r, w, z = curve(
      (
        (0, 19, 19, 0),
        (27, 16, 17, -3),
        (64, 19, 25, -7),
        (96, 25, 39, -16),
        (118, 24, 39, -19),
        (136, 17, 27, -22),
        (142, 8, 14, -25),
      ),
      y,
    )
    rows.append([(x, y, p) for x, p in boxpath(0, z, r, w, 25, 33, 7)])
  molded('Knob', rows, m['forged'], lever)
  for j, s in enumerate((-1, 1)):
    rows = []
    for y in run(42, 126, 26):
      u = (y - 42) / 84
      x = 17 + 6 * ease(0, 0.56, u)
      rows.append([(s * a, y, z) for a, z in boxpath(x, -9 - 5 * u, 4, 11 + 16 * u, 3, 8)])
    molded('FingerSlot' + str(j), rows, m['gasket'], lever)
  top = []
  for z in run(-54, 16, 27):
    v = (z + 19) / 35
    top.append(
      [(x, y, z) for x, y in boxpath(0, 123 - 7 * v * v, 26 - 9 * v * v, 21 - 9 * v * v, 14)]
    )
  molded('GripCap', top, m['ultra'], lever)
  seam(
    'GripBar',
    [(0, 121, -55), (0, 142, -43), (0, 144, -22), (0, 144, -7), (0, 131, 17)],
    6,
    m['piping'],
    lever,
  )
  block('Trigger', (0, 0.092, -0.055), (0.026, 0.034, 0.011), m['trim'], lever, 0.004)


def tunnel(trim, m):
  parent = mount('CentreTunnel', parent=trim)
  # The arm pad ends just short of the rear shelf. Keep the shoulders
  # inside the 230 mm space between the racing seats.
  rows = []
  for z in run(-482, 606, 67):
    h = 410 - z * 0.17 + 52 * ease(-323, -451, z) + 95 * ease(88, 349, z)
    r = 112 + 12 * ease(-221, -481, z) - 16 * ease(4, 316, z)
    rows.append([(x, y, z) for x, y in boxpath(0, (h + 161) / 2, r, (h - 161) / 2, 17, 22)])
  molded('Transmission', rows, m['seat'], parent)
  media(parent, m)
  plate = mount('Bed', (0, 0.410, 0), parent)
  plate.rotation_euler.x = atan(0.17)
  molded(
    'CarbonRails',
    [[(x, y, z) for x, z in boxpath(0, -63, 109, 261, 22)] for y in (-11, 7, 10)],
    m['weave'],
    plate,
  )
  molded(
    'CentrePanel',
    [[(x, y, z) for x, z in boxpath(0, -63, 85, 239, 17)] for y in (7, 12)],
    m['scuff'],
    plate,
  )
  pdk(plate, m)
  for s, k in ((-1, 'L'), (1, 'R')):
    for j in range(6):
      name = k + str(j)
      x = s * (54 - j * 3)
      z = -34 + j * 25
      block(
        'Function' + name,
        xyz((x, 16, z)),
        (0.039, 0.012, 0.024),
        m['trim'],
        plate,
        0.003,
        (0, -s * 0.119, 0),
      )
      if (s < 0 and j in (0, 1, 4, 5)) or (s > 0 and j in (0, 1)):
        block('Indicator' + name, xyz((x, 22, z + 7)), (0.029, 0.003, 0.002), m['forged'], plate)
        block('Legend' + name, xyz((x, 22, z - 3)), (0.012, 0.002, 0.003), m['chalk'], plate)
  block('CoverPanel', (0, 0.017, 0.139), (0.097, 0.013, 0.061), m['seal'], plate, 0.006)
  block('Catch', (0, 0.024, 0.159), (0.059, 0.005, 0.006), m['forged'], plate, 0.002)
  block('Armrest', (0, 0.411, 0.361), (0.201, 0.098, 0.383), m['basket'], parent, 0.027)
  for s in (-1, 1):
    seam(
      'ArmrestSeam' + str(s), [(s * 85, 456, z) for z in run(194, 524, 20)], 1.1, m['yarn'], parent
    )


def pedals(trim, m):
  parent = mount('Feet', (-0.342, 0, 0), trim)
  for x, y, z, w, h, name, angle, count in [
    (-189, 261, -508, 78, 168, 'Footrest', -0.472, 4),
    (121, 251, -609, 63, 148, 'AcceleratorPedal', -0.385, 3),
    (-8, 287, -574, 116, 77, 'ServicePedal', -0.284, 6),
  ]:
    p = mount(name, xyz((x, y, z)), parent)
    p.rotation_euler.x = angle
    block(name + 'Pad', (0, 0, 0), xyz((w, h, 14)), m['forged'], p, 0.006)
    for j in range(count):
      block(
        name + 'Strip' + str(j),
        xyz(((j - (count - 1) * 0.5) * 17, 0, 7)),
        xyz((7, h - 16, 5)),
        m['seal'],
        p,
        0.001,
      )
    if name == 'ServicePedal':
      seam('BrakeArm', [(0, 0, -7), (0, 167, -66), (0, 228, -97)], 12, m['rim'], p)
    else:
      block(name + 'Pedestal', (0, 0, -0.039), xyz((w - 9, h - 12, 74)), m['gasket'], p, 0.012)
