"""Lower service covers and the 3.6 heat path. A pp 22/23/29, B60, 78, 223–235."""

from kit import block, lathe, rail, sheet
from profiles import closed, oval, samples


def shroud(c, m):
  # Flat pressings under the footwells and the front saddle.
  stations = [
    (-2.017, 0.489, 0.224),
    (-1.921, 0.597, 0.193),
    (-1.73, 0.596, 0.183),
    (-1.646, 0.484, 0.177),
    (-1.36, 0.477, 0.163),
    (-1.054, 0.477, 0.163),
    (-0.909, 0.512, 0.161),
    (-0.874, 0.651, 0.163),
    (-0.831, 0.769, 0.166),
    (0.778, 0.761, 0.166),
    (0.833, 0.669, 0.162),
    (0.856, 0.496, 0.165),
    (1.062, 0.48, 0.166),
    (1.468, 0.48, 0.166),
    (1.628, 0.482, 0.169),
    (1.695, 0.579, 0.182),
    (1.76, 0.646, 0.203),
  ]
  closed(
    'StoneGuard',
    [
      [
        (x * w, y + h, z)
        for x, h in [
          (-0.938, 0),
          (0.938, 0),
          (1, 0.008),
          (1, 0.043),
          (0.973, 0.054),
          (-0.973, 0.054),
          (-1, 0.043),
          (-1, 0.008),
        ]
      ]
      for z, w, y in stations
    ],
    m['port'],
    c,
  )
  for k, s in [('L', -1), ('R', 1)]:
    block(
      'FootwellCover' + k, (s * 0.411, 0.167, -0.01), (0.543, 0.015, 1.584), m['liner'], c, 0.006
    )
    rail('Rib' + k, [(s * 0.179, 0.158, z) for z in (-0.784, 0.791)], 0.005, m['seal'], c)
    for j, z in enumerate(samples(-0.75, 0.74, 6)):
      lathe(
        'Retainer' + k + str(j),
        [(-0.008, 0.003), (-0.007, 0.009), (0.001, 0.009), (0.001, 0.003)],
        m['lug'],
        c,
        axis=1,
        center=(s * 0.15, 0.162, z),
        steps=8,
      )
    for j, z in enumerate((-0.563, 0.586)):
      lathe(
        'Drain' + k + str(j),
        [(0, 0.052), (0.005, 0.057), (0.006, 0.069), (0.012, 0.068), (0.009, 0.052)],
        m['port'],
        c,
        axis=1,
        center=(s * 0.469, 0.151, z),
        steps=28,
      )
    block('CoolingDuct' + k, (s * 0.451, 0.239, -1.793), (0.24, 0.137, 0.103), m['port'], c, 0.032)
  for i, x in enumerate((-0.308, -0.212, -0.074, 0.074, 0.212, 0.308)):
    rail(
      'Skid' + str(i),
      [(x, 0.19, -1.86), (x, 0.171, -1.66), (x, 0.165, -1.51), (x, 0.164, -1.392)],
      0.0094,
      m['seal'],
      c,
    )
  # Taper the luggage tub beneath the falling aluminium nose.
  closed(
    'BootFloor',
    [
      [
        (x * w, y, z)
        for x, y in [
          (-0.9, 0.25),
          (0.9, 0.25),
          (1, 0.29),
          (1, h),
          (0.9, h + 0.028),
          (-0.9, h + 0.028),
          (-1, h),
          (-1, 0.29),
        ]
      ]
      for z, w, h in (
        (-2.011, 0.396, 0.484),
        (-1.856, 0.461, 0.532),
        (-1.632, 0.47, 0.625),
        (-1.209, 0.474, 0.701),
        (-0.858, 0.474, 0.742),
      )
    ],
    m['liner'],
    c,
  )
  for k, s in [('L', -1), ('R', 1)]:
    block('RearGuard' + k, (s * 0.551, 0.419, 1.727), (0.253, 0.376, 0.131), m['port'], c, 0.029)
    # Duck below the carpet between the suspension turrets.
    closed(
      'FrameRail' + k,
      [
        [(s * (0.451 + 0.032 * u), 0.206 + 0.5 * h * (1 + v), z) for u, v in oval(24, 0.375)]
        for z, h in [
          (-1.092, 0.232),
          (-0.942, 0.217),
          (-0.855, 0.091),
          (-0.789, 0.02),
          (0.521, 0.02),
          (0.679, 0.081),
          (0.802, 0.102),
          (1.26, 0.231),
        ]
      ],
      m['seal'],
      c,
    )


def pipes(c, m):
  # A short section of each exchanger and the crossing pipe are visible
  # from below. Most of the rear engine sits above the removable cover.
  block('LowerCase', (0, 0.389, 1.463), (0.839, 0.402, 0.599), m['oxide'], c, 0.076)
  block('EngineSkid', (0, 0.164, 1.359), (0.68, 0.032, 0.574), m['lug'], c, 0.015)
  block('ServiceCover', (0, 0.149, 1.226), (0.294, 0.013, 0.182), m['port'], c, 0.005)
  for i in range(3):
    block(
      'OilSlot' + str(i), (0, 0.141, 1.211 + i * 0.028), (0.144, 0.006, 0.011), m['seal'], c, 0.0027
    )
  for k, s in [('L', -1), ('R', 1)]:
    closed(
      'Shield' + k,
      [
        [(s * (0.388 + u * 0.086 * f), 0.246 + v * 0.074 * f, z) for u, v in oval(22, 0.562)]
        for z, f in ((1.078, 0.641), (1.116, 0.916), (1.226, 1), (1.505, 0.981), (1.623, 0.512))
      ],
      m['oxide'],
      c,
    )
    for j in range(3):
      rail(
        'Runner' + k + str(j),
        [
          (s * 0.298, 0.344, 1.211 + 0.118 * j),
          (s * 0.34, 0.262, 1.191 + 0.117 * j),
          (s * 0.395, 0.241, 1.229 + 0.113 * j),
        ],
        0.026,
        m['burnt'],
        c,
      )
  rail(
    'Crossover',
    [
      (0.39, 0.249, 1.537),
      (0.363, 0.207, 1.637),
      (0.308, 0.195, 1.664),
      (-0.265, 0.196, 1.661),
      (-0.344, 0.221, 1.665),
      (-0.419, 0.254, 1.612),
    ],
    0.026,
    m['burnt'],
    c,
    steps=18,
  )
  closed(
    'Catalyst',
    [
      [(-0.449 + u * 0.084 * f, 0.262 + v * 0.069 * f, z) for u, v in oval(26, 0.878)]
      for z, f in ((1.596, 0.396), (1.659, 0.697), (1.708, 0.986), (1.824, 0.96), (1.845, 0.561))
    ],
    m['oxide'],
    c,
  )
  closed(
    'CrossSilencer',
    [
      [(x, 0.31 + 0.103 * f * u, 1.831 + 0.081 * f * v) for u, v in oval(28, 0.725)]
      for x, f in (
        (-0.455, 0.617),
        (-0.413, 0.87),
        (-0.358, 1),
        (0.352, 1),
        (0.394, 0.918),
        (0.475, 0.594),
      )
    ],
    m['oxide'],
    c,
  )
  for i, x in enumerate((-0.341, -0.259, 0.256, 0.343)):
    rail(
      'BandClamp' + str(i),
      [(x, 0.31 + 0.104 * u, 1.831 + 0.082 * v) for u, v in oval(36, 0.725)] + [(x, 0.414, 1.831)],
      0.0068,
      m['lug'],
      c,
    )
  rail(
    'Bend',
    [(0.432, 0.316, 1.827), (0.515, 0.306, 1.81), (0.537, 0.31, 1.75), (0.581, 0.311, 1.706)],
    0.03,
    m['burnt'],
    c,
    steps=18,
  )
  closed(
    'LastBox',
    [
      [(0.618 + 0.088 * f * u, 0.309 + 0.097 * f * v, z) for u, v in oval(24, 0.725)]
      for z, f in ((1.656, 0.766), (1.673, 0.991), (1.789, 1), (1.84, 0.929), (1.887, 0.633))
    ],
    m['burnt'],
    c,
  )
  for i, z in enumerate((1.693, 1.782)):
    rail(
      'BoxBead' + str(i),
      [(0.618 + 0.089 * u, 0.309 + 0.098 * v, z) for u, v in oval(24, 0.725)] + [(0.707, 0.309, z)],
      0.0047,
      m['lug'],
      c,
    )


def outlet(c, m):
  # Slashed, slightly downward oval with a rolled lip and a shaded bore.
  # Height of the open end follows the sweep of the bumper, B58 and B78.
  def layer(z, w, h, slope, y=0.264):
    return [(0.603 + w * u, y + h * v, z + slope * (v * 0.027 - u * 0.022)) for u, v in oval(56)]

  ring = [
    layer(1.831, 0.033, 0.034, 0, 0.302),
    layer(1.901, 0.041, 0.035, 0.18, 0.286),
    layer(1.954, 0.051, 0.041, 0.716, 0.269),
    layer(1.994, 0.058, 0.045, 0.971),
    layer(2.011, 0.059, 0.045, 1),
  ]
  sheet('Terminal', ring, m['burnt'], c, wrap=True)
  sheet(
    'RolledTip',
    [
      ring[-1],
      layer(2.013, 0.0595, 0.0451, 1),
      layer(2.015, 0.058, 0.0448, 1),
      layer(2.015, 0.056, 0.042, 1),
      layer(2.012, 0.055, 0.0408, 1),
    ],
    m['chrome'],
    c,
    wrap=True,
  )
  sheet(
    'Soot',
    [
      layer(2.012, 0.055, 0.0408, 1),
      layer(1.986, 0.054, 0.0401, 0.968),
      layer(1.916, 0.039, 0.032, 0.19, 0.279),
      layer(1.882, 0.031, 0.031, 0, 0.296),
    ],
    m['port'],
    c,
    wrap=True,
  )
  closed(
    'ThroatShadow',
    [layer(1.872, 0.033, 0.032, 0, 0.294), layer(1.901, 0.034, 0.032, 0, 0.29)],
    m['port'],
    c,
  )


def under(c, m):
  shroud(c, m)
  pipes(c, m)
  outlet(c, m)
