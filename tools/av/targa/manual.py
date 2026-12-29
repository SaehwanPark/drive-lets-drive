"""Gaiter, engraved seven-speed cap, clutch, brake and long floor-hinged pedal."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval
from stencil import Ink


def stick(p, m):
  base = mount('ShifterBase', (0.012, 0.469, -0.143), p)
  block('BootEdge', (0, 0.005, 0), (0.167, 0.016, 0.192), m['black'], base, 0.007)
  shape = oval(56, 0.379)
  rows = []
  for t, (y, w, h, d) in enumerate(
    [
      (0.007, 0.079, 0.09, 0.001),
      (0.014, 0.078, 0.088, 0),
      (0.025, 0.069, 0.068, -0.001),
      (0.03, 0.061, 0.052, -0.002),
      (0.042, 0.055, 0.046, 0),
      (0.045, 0.05, 0.044, -0.002),
      (0.056, 0.04, 0.034, 0),
      (0.068, 0.036, 0.033, 0.004),
      (0.071, 0.027, 0.026, 0),
    ]
  ):
    row = []
    for j, (a, b) in enumerate(shape):
      f = 1 + (0.076 * sin(tau * j / 7.13 + 0.17 * t) + 0.031 * cos(3 * j)) * sin(pi * t / 8)
      row.append((a * w * f, y - 0.057 * h * b, b * h * f + d))
    rows.append(row)
  sheet('Bunched', rows, m['hide'], base, wrap=True, flip=True)
  closed(
    'Gather',
    [[(a * 0.031, y, b * 0.029) for a, b in shape] for y in [0.061, 0.069]],
    m['hide'],
    base,
  )
  rail('GaiterStitch', [row[14] for row in rows], 0.00116, m['seat'], base, steps=6)
  rail('GaiterSeam', [row[15] for row in rows], 0.00086, m['trim'], base, steps=5)
  lever = mount('Selector', (0, 0.007, 0), base)
  lathe(
    'Neck',
    [(0.008, 0.021), (0.039, 0.024), (0.078, 0.016), (0.103, 0.016), (0.104, 0.001), (0.01, 0.001)],
    m['gasket'],
    lever,
    axis=1,
    steps=32,
  )
  lathe(
    'Collar',
    [(0.072, 0.017), (0.076, 0.02), (0.083, 0.02), (0.085, 0.018), (0.085, 0.014), (0.072, 0.014)],
    m['alloy'],
    lever,
    axis=1,
    steps=36,
  )
  hand = mount('Knob', (0, 0.134, -0.003), lever)
  closed(
    'BallGrip',
    [
      [(u * r, y, 0.001 + w * v) for u, v in oval(32, 0.798)]
      for y, r, w in [
        (-0.053, 0.018, 0.02),
        (-0.03, 0.02, 0.022),
        (-0.016, 0.027, 0.029),
        (0.004, 0.036, 0.035),
        (0.019, 0.034, 0.034),
        (0.03, 0.028, 0.029),
      ]
    ],
    m['hide'],
    hand,
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'ChromeGrip' + k,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.012, -0.05, 0.016),
          (0.012, -0.022, 0.023),
          (0.014, 0.006, 0.031),
          (0.019, 0.027, 0.022),
        ]
      ],
      0.006,
      m['blade'],
      hand,
    )
  closed(
    'PatternPlate',
    [
      [(w * u, y - 0.18 * v * w, w * v) for u, v in oval(40, 0.812)]
      for y, w in [(0.011, 0.033), (0.028, 0.033), (0.035, 0.028), (0.036, 0.025)]
    ],
    m['mill'],
    hand,
  )
  crown = mount('ShiftKey', (0, 0.0365, 0), hand)
  crown.rotation_euler = (-1.395, 0, 0)
  ink = Ink(0.0005)
  for j, char in enumerate('R1357'):
    x = 0.008 * (j - 2)
    ink.text(char, x, 0.011, 0.0053, weight=0.137)
    ink.line((x, 0.0065), (x, -0.0065 if 0 < j < 4 else 0), 0.00083)
    if 0 < j < 4:
      ink.text(str(2 * j), x, -0.011, 0.0053, weight=0.137)
  ink.line((-0.016, 0), (0.016, 0), 0.00083)
  ink.apply('GatePlan', m['gasket'], crown)


def pedals(p, m):
  for x, tag in [(-0.436, 'ClutchPedal'), (-0.322, 'ServicePedal')]:
    pedal = mount(tag, (x, 0.418, -0.659), p)
    rail(
      'Rod' + tag,
      [(-0.03, 0.179, -0.105), (-0.011, 0.084, -0.047), (0, 0, 0)],
      0.0116,
      m['rim'],
      pedal,
    )
    pedal.rotation_euler = (-0.226, 0, 0)
    for name, d, mat in [('Heel', -0.014, 'seat'), ('Inlay', 0.001, 'alloy')]:
      closed(
        name + tag,
        [
          [((0.037 + 0.005 * b) * a, 0.039 * b, z) for a, b in oval(32, 0.492)]
          for z in [d, d + 0.011]
        ],
        m[mat],
        pedal,
      )
    for j, y in enumerate([-0.024, 0, 0.024]):
      block(
        'Rubber' + tag + str(j),
        (0, y, 0.012),
        (0.047 + (0.004 * j), 0.012, 0.007),
        m['seal'],
        pedal,
        0.0031,
      )
  for x, tag, w in [(-0.566, 'Footrest', 0.089), (-0.23, 'AcceleratorPedal', 0.052)]:
    gas = mount(tag, (x, 0.299, -0.628), p)
    gas.rotation_euler = (-0.309, 0, 0)
    block('Plate' + tag, (0, 0.088, 0), (w, 0.175, 0.019), m['blade'], gas, 0.009)
    for j, a in enumerate([-0.317, 0, 0.317]):
      block(
        f'Stripe{j}' + tag, (a * w, 0.088, 0.012), (w * 0.161, 0.157, 0.009), m['seal'], gas, 0.003
      )
