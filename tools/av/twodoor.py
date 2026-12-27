"""Long coupe door, one recessed rear plate, a pair of small rear seats."""

from math import cos, sin, tau
from arches import HANDS
from kit import rail, block, lathe
from surface import steps
from street import bumper, registration, stitch, mirrors, wiper, silencer, lens


def chassis(p, m, skin, gt):
  panel, deck, f = skin
  a, w = (2.34, 0.883) if gt else (2.25, 0.836)
  m.update(round=True, platePocket=True, shelf='curve', stopAt='bias')
  front = bumper(
    p,
    m,
    -1,
    a,
    w,
    0.256 if gt else 0.194,
    [
      (0.123, 0.051, 'gasket'),
      (0.146, 0.02, 'coat'),
      (0.21, 0.019, 'coat'),
      (0.32, 0.028, 'coat'),
      (0.422, 0.014, 'coat'),
      (0.481, 0, 'coat'),
      (0.517, 0.008, 'coat'),
      (0.548, 0.035, 'seal'),
      (0.552, 0.073, None),
    ],
  )
  rear = bumper(
    p,
    m,
    1,
    a,
    w + 0.01,
    0.211,
    [
      (0.168, 0.086, 'seal'),
      (0.216, 0.069, 'coat'),
      (0.264, 0.032, 'coat'),
      (0.38, 0, 'coat'),
      (0.507, 0.007, 'coat'),
      (0.586, 0.022, 'coat'),
      (0.616, 0.041, 'seal'),
      (0.637, 0.081, None),
    ],
  )
  registration(p, m, a - 0.03, 0.441)
  silencer(p, m, -0.552 if gt else -0.571, 0.197 if gt else 0.21, a - 0.034, 0.071 if gt else 0.056)
  for h, k in HANDS:
    start, end = (-0.676, 0.719) if gt else (-0.809, 0.684)
    mirrors(
      p, m, h, k, 0.944 if gt else 0.924, 0.865 if gt else 0.856, start + 0.212, 0.957 if gt else 0.889
    )
    stitch(
      'Shut' + k,
      panel,
      p,
      m,
      h,
      [
        (0.803, start + 0.02),
        (0.612, start - 0.022),
        (0.271, start - 0.02),
        (0.202, start + 0.024),
        (0.189, start + 0.114),
        (0.189, end - 0.196),
        (0.214, end - 0.123),
        (0.35, end - 0.057),
        (0.656, end - 0.021),
        (0.874, end),
      ],
      0.0036,
    )
    stitch(
      'Seal' + k, panel, p, m, h, [(0.178, -0.957), (0.162, 0.048), (0.179, 0.876)], 0.012, 'seal', 0.006
    )
    y, z = (0.812, end - 0.141) if gt else (0.798, end - 0.172)
    block('Pull' + k, panel(h, y, z, 0.004), (0.018, 0.041, 0.152), m['dark'], p, 0.008)
    block('Latch' + k, panel(h, y + 0.009, z, 0.012), (0.023, 0.023, 0.148), m['coat'], p, 0.01)
    rail(
      'LongHood' + k,
      [deck(h, 0.462 + 0.308 * t, -a + 0.093 + t * (1.496 if gt else 1.327), 0.0016) for t in steps(42)],
      0.003,
      m['seal'],
      p,
    )
    rail(
      'Hinge' + k,
      [deck(h, 0.852 - 0.304 * t, a - 0.732 + 0.628 * t, 0.002) for t in steps(36)],
      0.0031,
      m['seal'],
      p,
    )
    block('RearSeat' + k, (h * 0.336, 0.579, 0.827), (0.537, 0.096, 0.416), m['seat'], p, 0.041)
    block(
      'Backrest' + k, (h * 0.336, 0.795, 1.139), (0.512, 0.441, 0.147), m['fabric'], p, 0.057, (-0.32, 0, 0)
    )
  block('Parcel', (0, 0.896, 1.434), (1.44, 0.062, 0.526), m['liner'], p, 0.027)
  y, z = (1.034, 1.741) if gt else (1.011, 1.569)
  wiper(
    p,
    m,
    'Back',
    (-0.417, y + 0.021, z - 0.036),
    (-0.185, y + 0.006, z + 0.013),
    (0.138, y - 0.037, z + 0.092),
  )
  return front, rear


def jet(tag, p, m, x, y, z, r, vent=True):
  lathe(
    'Throat' + tag,
    [(-0.042, 0.003), (-0.035, r * 0.89), (0.002, r), (0.005, r * 0.87), (0.002, 0.002)],
    m['gasket'],
    p,
    axis=2,
    center=(x, y, z),
  )
  rail(
    'Bezel' + tag,
    [(x + r * cos(t), y + r * sin(t), z + 0.004) for t in steps(42, 0, tau)],
    0.0035,
    m['rim'],
    p,
  )
  if vent:
    for i in range(3):
      block(
        'Louvre' + tag + str(i),
        (x, y + (i - 1) * r * 0.42, z + 0.005),
        (r * (1.59 if i != 1 else 1.8), 0.005, 0.009),
        m['trim'],
        p,
        0.002,
      )
  else:
    for i, t in enumerate(steps(12, -0.78, 3.92)):
      block(
        'Graduation' + tag + str(i),
        (x + 0.78 * r * cos(t), y + 0.78 * r * sin(t), z + 0.006),
        (0.0024, 0.009, 0.0022),
        m['disc'],
        p,
        0.0006,
        (0, 0, t - tau * 0.25),
      )


def lower(p, m, f, wide):
  # Duct and radiator blades stay behind the rubber bumper tip.
  lens(
    'Mouth',
    p,
    f,
    -1,
    0,
    0.31,
    0.475 if wide else 0.432,
    0.105,
    m['gasket'],
    exp=0.431 if wide else 0.321,
    lift=0.006,
    bevel=0.006,
  )
  for j in range(5):
    r = (0.417 if wide else 0.395) - 0.016 * abs(2 - j)
    rail(
      'Slat' + str(j), [f(-1, x, 0.239 + 0.035 * j, 0.011) for x in steps(25, -r, r)], 0.0045, m['trim'], p
    )
