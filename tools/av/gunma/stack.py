"""Raked stack with two high vents, 7-inch media and the three climate dials."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples
from stencil import Ink

from .dash import vents


def stack(trim, m):
  p = mount('BridgeConsole', parent=trim)
  closed(
    'UpperStack',
    [
      [(u * w, y, z + r * v) for u, v in oval(28, 0.33)]
      for y, w, z, r in [
        (0.543, 0.117, -0.413, 0.094),
        (0.697, 0.13, -0.409, 0.096),
        (0.858, 0.139, -0.434, 0.103),
        (0.93, 0.142, -0.444, 0.101),
        (0.961, 0.141, -0.447, 0.099),
        (0.997, 0.139, -0.451, 0.091),
        (1.023, 0.133, -0.464, 0.069),
        (1.037, 0.119, -0.509, 0.064),
      ]
    ],
    m['dash'],
    p,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    vents(p, m, 'Main' + key, (s * 0.078, 0.952, -0.349), 0.092, 0.068, -0.254)
    block(
      'VentWheel' + key,
      (s * 0.024, 0.953, -0.335),
      (0.007, 0.041, 0.011),
      m['gasket'],
      p,
      0.003,
      (-0.254, 0, 0),
    )
  warn = mount('HazardCase', (0, 0.975, -0.338), p)
  warn.rotation_euler.x = -0.254
  block('HazardKey', (0, 0, 0), (0.03, 0.027, 0.016), m['lacquer'], warn, 0.006)
  rail(
    'TriangleWarn',
    [(-0.009, -0.006, 0.009), (0, 0.008, 0.009), (0.009, -0.006, 0.009), (-0.009, -0.006, 0.009)],
    0.001,
    m['mark'],
    warn,
    steps=6,
  )
  block('EnterKey', (0, -0.038, 0.002), (0.029, 0.023, 0.014), m['seal'], warn, 0.005)
  enter = Ink(0.0094)
  enter.text('ENTER', 0, -0.038, 0.0044)
  enter.apply('Set', m['pale'], warn)
  glass = mount('Controls', (0, 0.833, -0.321), p)
  glass.rotation_euler.x = -0.15
  block('Faceplate', (0, -0.049, -0.009), (0.249, 0.251, 0.031), m['gloss'], glass, 0.014)
  block('PanelLip', (0, -0.065, 0.007), (0.238, 0.004, 0.009), m['rim'], glass, 0.001)
  block('Media', (0, -0.004, 0.008), (0.155, 0.087, 0.005), m['glassBlue'], glass, 0.002)
  block('CDSlot', (0, 0.058, 0.007), (0.144, 0.007, 0.006), m['gasket'], glass, 0.002)
  keys = Ink(0.011)
  for s, key in [(-1, 'L'), (1, 'R')]:
    x = s * 0.101
    lathe(
      'Rotary' + key,
      [(0.004, 0.001), (0.005, 0.014), (0.014, 0.014), (0.016, 0.012), (0.016, 0.001)],
      m['dark'],
      glass,
      2,
      (x, 0.055, 0),
      steps=23,
    )
    lathe(
      'RotaryEdge' + key,
      [(0.011, 0.012), (0.011, 0.0146), (0.015, 0.0146), (0.015, 0.012)],
      m['edge'],
      glass,
      2,
      (x, 0.055, 0),
      steps=28,
    )
    labels = ['HOME', 'PHONE', 'APPS'] if s < 0 else ['RADIO', 'NEXT', 'BACK']
    for j, label in enumerate(labels):
      y = 0.015 - j * 0.023
      block('Button' + key + str(j), (x, y, 0.006), (0.036, 0.021, 0.008), m['black'], glass, 0.003)
      keys.text(label, x, y, 0.0046)
  keys.apply('PanelText', m['pale'], glass)
  # Reference has a highly reflective home screen. Only neutral tuner marks here.
  text = Ink(0.0111)
  text.text('RADIO', -0.044, 0.021, 0.0059)
  text.text('FM', 0.055, 0.021, 0.0058)
  text.text('STANDBY', 0, -0.007, 0.0076)
  for i in range(30):
    x = -0.058 + 0.004 * i
    text.line((x, -0.031), (x, -0.023 if i % 5 == 0 else -0.027), 0.00078)
  text.apply('StationLabel', m['pale'], glass)
  for i, label in enumerate(['AUTO', 'A/C', 'DUAL']):
    climate(glass, m, i, label)


def climate(p, m, i, label):
  q = mount('Climate' + str(i), ((i - 1) * 0.076, -0.119, 0.008), p)
  lathe(
    'RidgeClimate' + str(i),
    [(0, 0.021), (0.002, 0.031), (0.012, 0.032), (0.019, 0.03), (0.02, 0.027), (0.015, 0.021)],
    m['edge'],
    q,
    2,
    steps=48,
  )
  lathe(
    'FaceClimate' + str(i),
    [(0, 0.001), (0, 0.028), (0.019, 0.028), (0.022, 0.026), (0.022, 0.001)],
    m['seal'],
    q,
    2,
    steps=40,
  )
  ink = Ink(0.0226)
  ink.text(label, 0, 0.003, 0.0057)
  ink.text('OFF' if not i else 'AIR' if i == 1 else 'REAR', 0, -0.012, 0.0047)
  ink.line((-0.022, -0.004), (0.022, -0.004), 0.00083)
  ink.apply('ACMark' + str(i), m['pale'], q)
  for j, mat in enumerate(('pearl', 'redTick') if i != 1 else ('mark', 'mark')):
    rail(
      'Range' + str(i) + str(j),
      [
        (0.022 * cos(a), 0.022 * sin(a), 0.0225)
        for a in samples(pi * (0.928 - 0.454 * j), pi * (0.509 - 0.454 * j), 16)
      ],
      0.0009,
      m[mat],
      q,
      steps=6,
    )
