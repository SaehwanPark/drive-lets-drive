"""Three padded rim joints, a pressed spoke web and a tapered horn pad."""

from math import cos, pi, sin, tau

from kit import block, lathe, material, mount, rail, sheet

from .sections import loop, outline, softened, steps


def column(cabin, spec, m):
  angle = -0.302
  axis = mount('Rake', (0, -spec['drop'], -0.405), cabin)
  axis.rotation_euler[0] = angle
  pad = mount('Handwheel', parent=axis)
  radius = spec['rim']
  leather = material('Wheel hide', 0x211F20, 0.509, 0.026, 0x131113)
  thread = material('Thread', 0x5C4638, 0.771, 0.037)
  # Integral inner bead with a stitched seam and two slight grip swells.
  rows = []
  for a in steps(144, 0, tau):
    swell = (0.5 + 0.5 * cos(6 * a - 1.52)) ** 9
    row = []
    for v in steps(16, 0, tau)[:-1]:
      r = radius + (0.0147 + 0.0016 * swell) * cos(v)
      row.append((r * cos(a), r * sin(a), (0.016 + 0.0017 * swell) * sin(v)))
    rows.append(row)
  sheet('Hide', rows, leather, pad, wrap=True, flip=True)
  line = [((radius - 0.013) * cos(t), (radius - 0.013) * sin(t), 0.008) for t in steps(137, 0, tau)]
  rail('Piping', line, 0.00116, thread, pad, steps=6)
  for i in range(108):
    a = tau * i / 108
    u = radius - 0.0125
    block(
      'Stitch' + str(i),
      (u * cos(a), u * sin(a), 0.009),
      (0.0011, 0.0045, 0.0012),
      m['raw'],
      pad,
      0,
      (0, 0, a - 0.39),
    )
  for i, a in enumerate((0.117, pi - 0.117, -pi / 2)):
    web = mount('Spoke' + str(i), parent=pad)
    web.rotation_euler[1] = -a
    outline(
      'Silver' + str(i),
      [
        (x, y, -0.021 + x * 0.101)
        for x, y in [
          (0.023, -0.024),
          (0.096, -0.016),
          (0.124, -0.019),
          (0.124, 0.019),
          (0.095, 0.017),
          (0.023, 0.026),
        ]
      ],
      (0, 0, 0.01),
      m['raw'],
      web,
      0.002,
    )
    outline(
      'Knuckle' + str(i),
      [
        (x, y, -0.018)
        for x, y in [
          (0.107, -0.017),
          (0.153, -0.021),
          (0.175, -0.032),
          (0.177, 0.034),
          (0.151, 0.022),
          (0.108, 0.018),
        ]
      ],
      (0, 0, 0.029),
      leather,
      web,
      0.006,
    )
    rail(
      'Welting' + str(i),
      [(0.124, -0.017, 0.011), (0.148, -0.02, 0.011), (0.161, -0.027, 0.011)],
      0.0009,
      thread,
      web,
      steps=6,
    )
  root = [
    (-0.07, 0.011),
    (-0.043, 0.03),
    (0, 0.043),
    (0.043, 0.03),
    (0.07, 0.011),
    (0.066, -0.016),
    (0.024, -0.068),
    (-0.023, -0.068),
    (-0.065, -0.016),
  ]
  rim = softened(root, 0.012)
  outline('CentreHorn', [(x, y, -0.031) for x, y in root], (0, 0, 0.052), m['seat'], pad, 0.009)
  loop('HornLip', [(x * 0.994, y * 0.994, 0.0195) for x, y in rim], 0.0015, leather, pad)
  for i, x in enumerate([-0.013, 0, 0.013]):
    block(
      'Mark' + str(i),
      (x, -0.027, 0.022),
      (0.008, 0.003, 0.0016),
      m['raw'],
      pad,
      0.0005,
      (0, 0, -0.275),
    )
  lathe(
    'Hub',
    [(-0.102, 0.004), (-0.102, 0.041), (-0.029, 0.043), (-0.016, 0.044), (-0.016, 0.003)],
    m['seal'],
    pad,
    axis=2,
    steps=56,
  )
  block('ColumnBox', (0, -0.035, -0.139), (0.117, 0.117, 0.121), m['cover'], axis, 0.019)
  for i, s in enumerate([-1, 1]):
    rail(
      'Lever' + str(i),
      [(s * 0.043, 0.005, -0.119), (s * 0.087, 0.005, -0.114), (s * 0.136, 0.016, -0.094)],
      0.006,
      m['brow'],
      axis,
    )
    block(
      'Switch' + str(i),
      (s * 0.136, 0.017, -0.092),
      (0.055, 0.019, 0.023),
      m['trim'],
      axis,
      0.007,
      (0, -s * 0.31, s * 0.13),
    )
    for k in range(4):
      block(
        'DashMark' + str(i) + str(k),
        (s * (0.146 - k * 0.005), 0.015, -0.075 - k * 0.00155),
        (0.0018, 0.005, 0.002),
        m['raw'],
        axis,
        0,
        (0, -s * 0.31, 0),
      )
  return pad
