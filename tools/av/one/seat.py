"""Two inboard seats with a removable rectangular wheel and two separate screens."""

from kit import block, mount, lathe, rail, material
from arches import HANDS, fin
from math import sin, pi


def install(spec, body, m, style, window):
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  trim = mount('InnerTrim', parent=cabin)
  c = -eye[0]
  leds = material('Pilot', 0x97BDD3, 0.25, 0.24, 0x608496)
  block('RoofPad', (c, 0.197, -0.061), (1.163, 0.041, 0.643), m['liner'], trim, 0.02)
  block('CrashPad', (c, -0.393, -0.716), (1.569, 0.241, 0.5), m['liner'], trim, 0.078)
  block('Firewall', (c, -0.697, -0.89), (1.801, 0.642, 0.16), m['liner'], trim, 0.049)
  block('Floor', (c, -0.798, -0.426), (1.629, 0.079, 1.32), m['carbon'], trim, 0.036)
  block('Topper', (c, -0.277, -0.763), (1.435, 0.09, 0.364), m['seat'], trim, 0.041)
  block('Display', (0, -0.224, -0.644), (0.389, 0.16, 0.049), m['gasket'], trim, 0.022)
  block('Gauge', (0, -0.224, -0.614), (0.363, 0.141, 0.013), m['gloss'], trim, 0.006)
  proper = window in ('halo', 'visor', 'saddle', 'podium')
  if proper:
    from .bridge import panel

    panel(trim, m, window, c)
  elif style:
    from .repair import fascia

    fascia(trim, m, leds, c, style)
  if window and not proper:
    from .repair import console

    console(trim, m, leds, window)
  mount(
    'DialMount',
    (0, -0.17, -0.556)
    if window == 'podium'
    else (0, -0.207, -0.556)
    if style == 'lip'
    else (0, -0.185, -0.59)
    if style
    else (0, -0.224, -0.605),
    trim,
  )
  if not proper:
    block(
      'CoPilot', (0.417, -0.261, -0.625), (0.281, 0.161, 0.034), m['gasket'], trim, 0.015, (0, -0.235, 0)
    )
  if not proper:
    block('Centre', (0.411, -0.261, -0.604), (0.266, 0.139, 0.012), m['black'], trim, 0.004, (0, -0.235, 0))
  for i in range(0 if window else 7):
    block(
      'Band' + str(i),
      (0.31 + i * 0.033, -0.257, -0.607 + i * 0.008)
      if style
      else (0.31 + i * 0.033, -0.28, -0.621 + i * 0.008),
      (0.016, 0.023 + 0.047 * sin(pi * i / 6), 0.005),
      leds if i < 4 else m['rim'],
      trim,
      0.002,
      (0, -0.235, 0),
    )
  for s, k in HANDS:
    x = c + s * 0.308
    block(
      'Seat' + k,
      (x, -0.327, 0.247 if style else 0.211),
      (0.445, 0.634, 0.11),
      m['fabric'],
      cabin,
      0.05,
      (-0.125, 0, 0),
    )
    block('Pad' + k, (x, -0.036, 0.266), (0.292, 0.254, 0.093), m['seat'], cabin, 0.043)
    for t, key in HANDS:
      block(
        'Support' + k + key,
        (x + t * 0.203, -0.456, 0.067),
        (0.087, 0.324, 0.274),
        m['seat'],
        cabin,
        0.042,
        (-0.39, 0, 0),
      )
    rail(
      'Post' + k,
      [
        (c + s * w, y, z)
        for w, y, z in [
          (0.555, 0.175, -0.149),
          (0.58, 0.117, -0.275),
          (0.641, 0.006, -0.493),
          (0.699, -0.156, -0.816),
          (0.754, -0.29, -1.072),
        ]
      ],
      0.031,
      m['liner'],
      trim,
    )
    rail(
      'GutterIn' + k,
      [
        (c + s * w, y, z)
        for w, y, z in [
          (0.532, 0.158, -0.175),
          (0.554, 0.1, -0.296),
          (0.617, -0.013, -0.514),
          (0.687, -0.172, -0.83),
        ]
      ],
      0.007,
      m['dark'],
      trim,
    )
    fin(
      'Door' + k,
      c + s * 0.741,
      0.107,
      [(-0.23, -1.039), (-0.203, -0.468), (-0.17, 0.118), (-0.749, 0.206), (-0.736, -1.026)],
      m['fabric'],
      trim,
      0.044,
    )
    rail(
      'InnerEdge' + k,
      [
        (c + s * 0.686, -0.226, -0.866),
        (c + s * 0.68, -0.215, -0.62),
        (c + s * 0.685, -0.195, -0.22),
        (c + s * 0.685, -0.19, 0.105),
      ],
      0.011,
      m['carbon'],
      trim,
    )
    rail(
      'Stitch' + k,
      [(c + s * 0.676, -0.242, -0.866), (c + s * 0.666, -0.229, -0.62), (c + s * 0.67, -0.21, -0.22)],
      0.002,
      m['copper'],
      trim,
    )
  column = mount('Column', (0, -spec['drop'] + 0.008, -0.398), cabin)
  column.rotation_euler.x = -0.216
  wheel = mount('Handwheel', parent=column)
  lathe(
    'Coupling',
    [(-0.183, 0.01), (-0.172, 0.036), (-0.109, 0.043), (-0.031, 0.036), (-0.032, 0.006)],
    m['dark'],
    wheel,
    axis=2,
  )
  block('Boss', (0, -0.011, -0.006), (0.243, 0.132, 0.044), m['carbon'], wheel, 0.021)
  block('Plate', (0, 0.002, 0.016), (0.109, 0.067, 0.012), m['seat'], wheel, 0.004)
  for j in range(11):
    block(
      'Led' + str(j),
      ((j - 5) * 0.009, 0.044, 0.018),
      (0.007, 0.004, 0.003),
      [leds, m['pin'], m['run']][min(j // 4, 2)],
      wheel,
      0.001,
    )
  for s, k in HANDS:
    path = [
      (s * u, y, 0.007)
      for u, y in [
        (0.073, -0.055),
        (0.119, -0.089),
        (0.141, -0.079),
        (0.148, -0.05),
        (0.142, 0.008),
        (0.148, 0.056),
        (0.134, 0.087),
        (0.112, 0.091),
        (0.079, 0.06),
      ]
    ]
    if proper:
      from .bridge import grip

      grip(wheel, m, s, k, path, window)
    else:
      rail('Grip' + k, path, 0.018, m['fabric'], wheel, steps=16)
    rail(
      'Bar' + k,
      [(0, 0.074, 0), (s * 0.084, 0.074, 0), (s * 0.119, 0.086, 0.004)],
      0.011,
      m['carbon'],
      wheel,
    )
    block(
      'Shift' + k,
      (s * 0.112, 0.006, -0.047),
      (0.054, 0.138, 0.011),
      m['alloy'],
      wheel,
      0.005,
      (0, -s * 0.2, 0),
    )
    for j in range(3):
      lathe(
        'Key' + k + str(j),
        [(0.012, 0.002), (0.013, 0.011), (0.023, 0.012), (0.025, 0.008), (0.024, 0.002)],
        m[['run', 'pin', 'rim'][j]],
        wheel,
        2,
        (s * (0.104 - 0.016 * j), 0.031 - 0.021 * j, 0),
        20,
      )
    lathe(
      'Adjust' + k,
      [(0.014, 0.003), (0.014, 0.023), (0.034, 0.024), (0.036, 0.003)],
      m['dark'],
      wheel,
      2,
      (s * 0.083, -0.044, 0),
      24,
    )
    block('Tick' + k, (s * 0.083, -0.031, 0.036), (0.004, 0.013, 0.004), m['copper'], wheel, 0.001)
