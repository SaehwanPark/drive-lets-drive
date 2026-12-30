"""Truncated competition wheel with open lower grips.

The six rear fingers and front switch layout follow the 2017 control
description. The LCD graphics, LED progression and dimensions are ours.
"""

from math import cos, sin, tau

from flugplatz.form import billet, pair, print_on
from galgenkopf.drive import can
from kit import material, mount
from meuspath.form import boxpath, curve, molded, run, seam, xyz

PITCH = -0.422
HUB = -0.563
GRIP = 136
BUTTONS = (
  ('MI-', 'MI+', 'azure'),
  ('BR-', 'BR+', 'rose'),
  ('BOX', 'WIPE', 'lemon'),
  ('RAD', 'OK', 'grass'),
  ('DRK', 'SAIL', 'red'),
  ('PIT', 'FCY', 'amber'),
)


def legend(name, word, c, h, mat, parent):
  x, y, z = c
  print_on(name, word, lambda u, v: (x + u, y + v, z), h, mat, parent, w=0.146, spacing=0.882)


def controls(x, y, z, r, key, title, mat, par, m):
  can(
    'Guard' + key,
    (x, y, z),
    [
      (-4, 0.1),
      (-4, r + 2),
      (1, r + 2.5),
      (3.4, r + 1.6),
      (3.8, r + 0.52),
      (3, r - 0.54),
      (1, 0.1),
    ],
    m['seal'],
    par,
  )
  can(
    'Switch' + key,
    (x, y, z),
    [(1, 0.02), (1, r), (4, r), (5, r - 0.39), (5.3, r - 0.89), (5.3, 0.02)],
    mat,
    par,
  )
  if title:
    can(
      'Face' + key,
      (x, y, z),
      [(5, 0.04), (5, r * 0.801), (5.48, r * 0.796), (5.48, 0.04)],
      m['gloss'],
      par,
    )
    legend('Code' + key, title, (x, y, z + 5.82), min(3.92, 10.27 / len(title)), mat, par)


def rotary(name, title, x, y, hue, angle, par, m):
  can(
    'KnobBase' + name, (x, y, 15), [(-6, 1), (-6, 16), (0, 16.2), (2, 15), (2, 1)], m['tray'], par
  )
  can('KnobRing' + name, (x, y, 15), [(1, 10), (1, 15.13), (3, 14.7), (3.2, 11)], m[hue], par)
  can('Stem' + name, (x, y, 16), [(0, 0.2), (0, 10), (7, 11.4), (8, 10), (8, 0.2)], m['well'], par)
  billet('Key' + name, (x, y, 25), (8.84, 21, 11), m['grasp'], par, 3, (0, 0, -angle))
  billet(
    'Notch' + name,
    (x + 7.44 * sin(angle), y + 7.44 * cos(angle), 30.26),
    (2.34, 3, 1.1),
    m['chalk'],
    par,
    0.32,
    (0, 0, -angle),
  )
  for i in range(10):
    t = i * tau / 10
    x1, y1 = x + 12.3 * sin(t), y + 12.3 * cos(t)
    billet('Tick' + name + str(i), (x1, y1, 18.4), (1.28, 1.64, 1), m['well'], par, 0.3, (0, 0, -t))
  legend('Name' + name, title, (x, y + 17.6, 20.9), 3.06, m['paper'], par)


def roll(s, k, x, y, mat, txt, par, m):
  billet('Housing' + k, (s * x, y, 8), (19, 27, 28), m['carbon'], par, 5)
  can(
    'ThumbWheel' + k,
    (s * x, y, 20),
    [(-5, 1), (-5, 11), (-4.4, 12), (4, 12), (5, 11), (5, 1)],
    mat,
    par,
    0,
  )
  for i in range(15):
    a = i * tau / 15
    billet(
      'Knurl' + k + str(i),
      (s * x, y + 11.7 * cos(a), 20 + 11.7 * sin(a)),
      (9, 1.8, 2),
      m['grasp'],
      par,
      0.37,
      (a, 0, 0),
    )
  legend('Mode' + k, txt, (s * (x + 8), y, 22.9), 5, m['paper'], par)


def side(s, k, w, m):
  # Rounded end on the free tip. The palms sit in the broad rubber midsection.
  rows = [
    (-71, 130, 1, 2, 4),
    (-69, 130, 2, 13, 11),
    (-66, 131, 2, 15, 15),
    (-49, 133, 0, 16, 17),
    (-27, 135, -2, 17, 18),
    (0, GRIP, 0, 18.6, 20),
    (27, 135, 1, 17, 20),
    (43, 134, 1, 15, 18),
    (53, 133, 0, 13, 16),
    (57, 133, 0, 9, 14),
  ]

  def form(y, a, lift=0):
    x, z, r, d = curve(rows, y)
    return (s * (x + (r + lift) * cos(a)), y, z + (d + lift) * sin(a))

  molded(
    'GripRubber' + k,
    [[form(y, a) for a in run(0, tau, 32)[:-1]] for y in run(-71, 57, 47)],
    m['grasp'],
    w,
  )
  for i, y in enumerate((-62, -59, -55, 42)):
    seam(
      'GripBand' + k + str(i), [form(y, t, 0.23) for t in run(0, tau, 29)], 0.56, m['seal'], w, 6
    )
  seam('GripParting' + k, [form(y, 0.047, 0.08) for y in run(-65, 52, 25)], 0.58, m['well'], w, 6)
  billet('Knuckle' + k, (s * 112, 61, 1), (63, 28, 28), m['carbon'], w, 9)
  billet('Spoke' + k, (s * 105, 0, 0), (60, 32, 33), m['grasp'], w, 12)
  billet('Bridge' + k, (s * 105, -1, 2), (46, 23, 28), m['carbon'], w, 6)
  controls(s * 133, 38, 18, 6.8, 'Thumb' + k, '', m['azure' if s > 0 else 'red'], w, m)
  roll(s, 'Multi' + k, 96, 0, m['azure' if s > 0 else 'lemon'], 'S' if s > 0 else 'M', w, m)
  roll(s, 'Alpha' + k, 116, 62, m['pine' if s > 0 else 'red'], '1', w, m)
  for j, (left, right, hue) in enumerate(BUTTONS):
    x = (82, 72, 71, 71, 71, 68)[j]
    y = (59, 37, 14, -9, -31, -53)[j]
    controls(s * x, y, 18, 7.84, 'Key' + k + str(j), left if s < 0 else right, m[hue], w, m)


def paddles(s, k, w, m):
  for j, (name, y, x, h, mat) in enumerate(
    (
      ('Request', 43, 97, 28, 'tray'),
      ('Paddle', -6, 108, 61, 'carbon'),
      ('Clutch', -58, 92, 35, 'mg'),
    )
  ):
    p = mount(name + k, xyz((s * 56, y, -36)), w)
    billet('Pivot' + name + k, (0, 0, 0), (21, 16, 21), m['tray'], p, 4.3)
    can('Pin' + name + k, (0, 0, 0), [(-11, 0.1), (-11, 3), (11, 3), (11, 0.1)], m['nut'], p, 1)
    seam(
      'Crank' + name + k,
      [(0, 0, 0), (s * (x - 70), 0, -15), (s * (x - 55), 0, -11)],
      6,
      m['dark'],
      p,
      9,
    )
    molded(
      'Blade' + name + k,
      [
        [(s * (x - 56 + a), b, z + 7.3 * a / 17) for a, b in boxpath(0, 0, 15, h * 0.5, 9)]
        for z in (-12, -7)
      ],
      m[mat],
      p,
      0.77,
    )
    for r in range(2 + int(j == 1)):
      b = h * (r / (1 + int(j == 1)) - 0.5) * 0.544
      can(
        'Hollow' + name + k + str(r),
        (s * (x - 56), b, -12),
        [(-3, 0.1), (-3, 3.3), (4, 3.3), (4, 0.1)],
        m['well'],
        p,
      )
    seam('Edge' + name + k, [(s * (x - 42), b, -4) for b in (-h * 0.3, h * 0.3)], 1.83, m['lip'], p)
    if j == 1:
      legend('Step' + k, '+' if s > 0 else '-', (s * (x - 53), 19, 1), 6, m['paper'], p)


def shell(w, m):
  shape = [
    (0, -84),
    (42, -82),
    (66, -73),
    (79, -59),
    (83, -26),
    (84, 18),
    (85, 36),
    (92, 48),
    (102, 53),
    (109, 63),
    (104, 74),
    (89, 79),
    (66, 80),
    (0, 80),
  ]
  outline = shape + [(-x, y) for x, y in shape[-2:0:-1]]
  molded(
    'WheelBox',
    [
      [(x * sz, y * sz, z) for x, y in outline]
      for z, sz in ((-23, 0.9), (-20, 0.939), (-13, 0.968), (7, 1), (13, 1), (15, 0.992))
    ],
    m['carbon'],
    w,
  )
  for s, k in pair():
    side(s, k, w, m)
    paddles(s, k, w, m)
    for i, (x, y) in enumerate(((66, 68), (63, -68), (14, -77))):
      can(
        'Fix' + k + str(i), (s * x, y, 15), [(0, 0.1), (0, 3.72), (2, 3.72), (2, 0.1)], m['nut'], w
      )
      billet(
        'DriverSlot' + k + str(i),
        (s * x, y, 17.3),
        (1.25, 4.2, 0.84),
        m['tray'],
        w,
        0.24,
        (0, 0, 0.33),
      )
  for name, txt, x, y, hue, angle in (
    ('FrontTC', 'TC F', -38, -33, 'red', -0.45),
    ('Boost', 'BOOST', 0, -35, 'amber', 0.41),
    ('Recovery', 'RECUP', 38, -33, 'grass', 0.16),
    ('Coast', 'TC CON', -33, -67, 'lemon', -0.17),
    ('RearTC', 'TC R', 33, -67, 'azure', 0.03),
  ):
    rotary(name, txt, x, y, hue, angle, w, m)
  controls(0, -68, 16, 9.2, 'Start', 'RUN', m['paper'], w, m)
  legend('Off', 'KILL', (0, -55, 16), 3.58, m['paper'], w)


def display(w, m):
  # Shallow, independently lit channels. The live glyph quads are bound
  # to DialMount in the renderer and stay with the steering shaft.
  billet('DisplayBoot', (0, 24, 17), (123, 71, 11), m['gloss'], w, 4)
  billet('DisplayGlass', (0, 24, 22), (116, 66, 2), m['lcd'], w, 0.84)
  mount('DialMount', xyz((0, 24, 24.3)), w)['movingLCD'] = True
  for j, (x, y, width, h, mat) in enumerate(
    (
      (-28, 34, 53, 35, 'well'),
      (10, 34, 23, 35, 'shiftFace'),
      (-17, 5.5, 74, 22, 'well'),
      (40, 23, 32, 59, 'well'),
    )
  ):
    billet('DriveBox' + str(j), (x, y, 23.27), (width, h, 0.39), m[mat], w)
  for j, (word, x, y, size) in enumerate(
    (
      ('KM/H', -29, 20.2, 3.1),
      ('RPM', 13, 1, 3),
      ('E', 29, 46, 4),
      ('F', 40, 46, 4),
      ('G', 50, 46, 4),
    )
  ):
    legend('MeterLegend' + str(j), word, (x, y, 24.1), size, m['paper'], w)
  for j, (name, x, mat) in enumerate(
    (
      ('Reserve', 29, 'grass'),
      ('Traction', 40, 'amber'),
      ('Harvest', 40, 'sky'),
      ('Turbine', 51, 'lemon'),
    )
  ):
    if name != 'Harvest':
      billet('BarTrack' + name, (x, 23.5, 23.66), (7.51, 36.5, 0.32), m['void'], w)
    bar = mount('Level' + name, xyz((x, 5, 24.02)), w)
    billet('Lit' + name, (0, 18, 0), (6.47, 36, 0.33), m[mat], bar)
  for i in range(8):
    billet('Threshold' + str(i), (40, 9 + i * 4.5, 24.36), (31, 0.51, 0.22), m['well'], w)
  for name, mat in (('DRSOn', 'sky'), ('DRSOff', 'relief')):
    legend(name, 'DRS', (40, -0.91, 24.78 if name == 'DRSOn' else 24.16), 6.4, m[mat], w)
  for i in range(10):
    x = (i - 4.5) * 9.65
    can(
      'Slot' + str(i),
      (x, 68, 15),
      [(-1, 0.1), (-1, 4.49), (2.2, 4.14), (3.51, 3.52), (3.51, 0.1)],
      m['tray'],
      w,
    )
    hue = 'grass' if i < 4 else 'amber' if i < 7 else 'red'
    for j, mat in enumerate((hue, 'sky')):
      key = ('ShiftCell' if j == 0 else 'ShiftPulse') + str(i)
      can(
        key,
        (x, 68, 19 + j * 0.5),
        [(-0.47, 0.1), (-0.47, 3.61), (0.3, 3.5), (1, 2.93), (1, 0.1)],
        m[mat],
        w,
      )
  for s, k in pair():
    for i in range(3):
      x = s * (53 + i * 4.7)
      y = 71 - i * 6.3
      can(
        'Bank' + k + str(i),
        (x, y, 18),
        [(-4, 0.09), (-4, 3.41), (1.49, 3.3), (1.49, 0.1)],
        m['tray'],
        w,
      )
      can(
        'SideLED' + k + str(i),
        (x, y, 19),
        [(0, 0.08), (0, 2.95), (1.51, 2.58), (1.51, 0.08)],
        m['azure' if s < 0 else 'amber'],
        w,
      )


def steering(cabin, m):
  m.update(
    grasp=material('GripRubber', 0x32343A, 0.777),
    lcd=material('Matrix', 0x06101A, 0.799, 0.03),
    shiftFace=material('ShiftBackdrop', 0x092333, 0.858, 0.26, 0x08213E),
    paper=material('PanelInk', 0xD9E4DD, 0.36, 0.22, 0x829194),
  )
  for hue, col in (
    ('azure', 0x3371EA),
    ('rose', 0xEC477F),
    ('lemon', 0xE6D738),
    ('grass', 0x46DF88),
    ('red', 0xF43028),
    ('amber', 0xF99128),
    ('pine', 0x238361),
    ('sky', 0x38BAFF),
  ):
    m[hue] = material('Switch' + hue.title(), col, 0.329, 0.111, col)
  col = mount('Column', (0, -0.355, HUB), cabin)
  col.rotation_euler.x = PITCH
  can(
    'ColumnSleeve',
    (0, 0, 0),
    [(-262, 14), (-262, 38), (-169, 39), (-127, 51), (-112, 47), (-104, 25), (-66, 25), (-64, 13)],
    m['carbon'],
    col,
  )
  w = mount('Handwheel', parent=col)
  w['gripRadius'] = GRIP * 0.001
  can(
    'YokeHub',
    (0, 0, 0),
    [(-87, 6), (-87, 28), (-68, 27), (-53, 41), (-49, 41), (-38, 36), (-18, 51), (-15, 9)],
    m['mg'],
    w,
  )
  can(
    'QuickRelease', (0, 0, 0), [(-68, 17), (-68, 31), (-59, 36), (-53, 33), (-53, 17)], m['gold'], w
  )
  shell(w, m)
  display(w, m)
