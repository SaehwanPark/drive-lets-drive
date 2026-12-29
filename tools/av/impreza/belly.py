"""Dark wheel returns, longitudinal driveline, stock outlet at left."""

from kit import block, lathe, mount, rail, sheet

from .metal import SIDES, press, roll, steps
from .quarters import radius


def boxes(under, m):
  for s, key in SIDES:
    for axle, name in ((-1.26, 'N' + key), (1.26, 'T' + key)):
      r = radius(axle)
      # Keep the liner vertical inside the steering envelope.
      x = s * (0.452 if axle < 0 else 0.519)
      sheet(
        'Arch felt' + name,
        [
          [(x, y, axle + z) for z in steps(-r - 0.027, r + 0.027, 9)]
          for y in [0.216, 0.239, 0.573, 0.734]
        ],
        m['liner'],
        under,
        flip=s > 0,
      )
      block(
        'Wheel roof' + name, (s * 0.595, 0.716, axle), (0.281, 0.042, 0.764), m['pit'], under, 0.019
      )
      block('Axle' + name, (s * 0.513, 0.308, axle), (0.317, 0.061, 0.064), m['iron'], under, 0.022)
      lathe(
        'Boot' + name,
        [(0.0, 0.026), (0.002, 0.057), (0.031, 0.061), (0.055, 0.051), (0.059, 0.027)],
        m['seal'],
        under,
        0,
        (s * 0.53, 0.308, axle),
        26,
      )
      for k in range(2):
        z = ((-1) ** k) * (r + 0.031) + axle
        block(
          'Wheel return' + name + str(k),
          (s * 0.619, 0.41, z),
          (0.345, 0.353, 0.064),
          m['liner'],
          under,
          0.012,
        )
    # Close the small ledge where the curved bumper meets its rear easement.
    for end, z in ((1, 1.627), (-1, -1.644)):
      tag = key + str(end)
      block(
        'Corner return' + tag, (s * 0.744, 0.375, z), (0.134, 0.261, 0.039), m['sill'], under, 0.013
      )
    rail(
      'Trailing member' + key,
      [(s * 0.548, 0.286, 0.771), (s * 0.624, 0.246, 1.247), (s * 0.165, 0.24, 1.355)],
      0.022,
      m['iron'],
      under,
      steps=8,
    )
    block('Floor' + key, (s * 0.391, 0.224, 0.057), (0.641, 0.097, 1.709), m['liner'], under, 0.031)
  block('Transmission tunnel', (0, 0.26, 0.216), (0.274, 0.19, 1.904), m['liner'], under, 0.062)
  block('Crossmember', (0, 0.247, -1.792), (1.341, 0.093, 0.447), m['liner'], under, 0.025)
  block('Boxer sump', (0, 0.382, -1.259), (0.827, 0.418, 0.762), m['crush'], under, 0.085)
  block('Prop shaft', (0, 0.224, 0.31), (0.089, 0.093, 1.67), m['iron'], under, 0.037)
  block('Viscous', (0, 0.288, 1.24), (0.315, 0.248, 0.325), m['iron'], under, 0.074)
  block('Tank', (0, 0.286, 0.872), (0.902, 0.156, 0.375), m['crush'], under, 0.046)
  block('Well', (0, 0.362, 1.777), (1.22, 0.216, 0.636), m['liner'], under, 0.047)
  block('Boot pan', (0, 0.532, 1.493), (1.001, 0.141, 0.93), m['felt'], under, 0.032)
  block('Bulkhead', (0, 0.611, -0.798), (1.459, 0.481, 0.121), m['crush'], under, 0.045)


def exhaust(under, m):
  route = [
    (0.319, 0.317, -1.549),
    (0.303, 0.25, -0.973),
    (0.153, 0.197, -0.645),
    (0.09, 0.187, -0.056),
    (-0.144, 0.206, 0.425),
    (-0.265, 0.23, 1.103),
    (-0.296, 0.28, 1.519),
    (-0.405, 0.243, 1.721),
  ]
  rail('Pipe', route, 0.029, m['steel'], under, steps=14)
  press(
    'Silencer',
    [
      [(-0.416 + x, 0.245 + y, z) for x, y in roll(0.202 - f, 0.135 - f, 0.032)]
      for z, f in [(1.609, 0.024), (1.628, 0), (1.85, 0), (1.875, 0.023)]
    ],
    m['iron'],
    under,
  )
  for k, z in enumerate([1.639, 1.846]):
    shape = roll(0.205, 0.137, 0.038)
    rail(
      'Retainer' + str(k),
      [(-0.416 + x, 0.245 + y, z) for x, y in shape + shape[:1]],
      0.0041,
      m['steel'],
      under,
    )
  center = (-0.446, 0.231, 1.83)
  lathe(
    'Tube',
    [(0.01, 0.029), (0.015, 0.032), (0.137, 0.038), (0.235, 0.043), (0.229, 0.039), (0.132, 0.035)],
    m['steel'],
    under,
    2,
    center,
  )
  lathe(
    'Chrome edge',
    [
      (0.14, 0.038),
      (0.193, 0.0465),
      (0.315, 0.0465),
      (0.321, 0.045),
      (0.323, 0.042),
      (0.318, 0.041),
      (0.179, 0.04),
    ],
    m['file'],
    under,
    2,
    center,
  )
  lathe(
    'Carbon',
    [(0.01, 0.001), (0.017, 0.039), (0.308, 0.041), (0.309, 0.038), (0.269, 0.035), (0.268, 0.001)],
    m['pit'],
    under,
    2,
    center,
  )


def underside(waist, m):
  group = mount('Running gear', parent=waist)
  boxes(group, m)
  exhaust(group, m)
