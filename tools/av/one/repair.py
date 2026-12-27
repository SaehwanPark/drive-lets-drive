"""Body-colour roll and one-piece edge alternatives for the lens and intake returns."""

from surface import steps, curve
from math import sin, cos, tau, copysign
from kit import block, rail, sheet
from arches import fin


def side(p, m, k, s, sides):
  strip = curve(
    [
      (-0.867, 0.149, 0.257),
      (-0.797, 0.125, 0.301),
      (-0.443, 0.121, 0.268),
      (0.302, 0.123, 0.298),
      (0.773, 0.127, 0.427),
      (0.94, 0.152, 0.553),
    ]
  )
  panels = []
  for z in steps(92, -0.867, 0.94):
    a, b = strip(z)
    panels.append([sides(s, y, z, 0.009) for y in steps(13, a, b)])
  sheet('Rocker' + k, panels, m['carbon'], p, flip=s < 0)
  rail('Cut' + k, [r[-1] for r in panels], 0.006, m['blade'], p)
  # Deflector ahead of the rear arch joins the outer sill.
  fin(
    'Spat' + k,
    s * 0.994,
    0.022,
    [(0.121, 0.918), (0.149, 0.815), (0.457, 0.912), (0.557, 0.975), (0.135, 0.971)],
    m['carbon'],
    p,
    0.007,
  )
  rail(
    'Channel' + k, [(sides(s, 0.297, z, 0.022)) for z in steps(17, -0.727, -0.392)], 0.009, m['gloss'], p
  )
  fin(
    'Unroll' + k,
    s * 0.943,
    0.089,
    [(0.123, 0.918), (0.128, 0.711), (0.28, 0.87), (0.384, 0.944), (0.182, 0.972)],
    m['carbon'],
    p,
    0.011,
  )


def box(p, m):
  # A rolled, hollow duct. The opening and its outlet are physically
  # separated by a return, with no coplanar roof patch.
  seal = p.get('finish') == 'bead'
  rows = []
  for z, y, w, h in [
    (0.077, 1.19, 0.128, 0.042),
    (0.048, 1.194, 0.138, 0.051),
    (0.051, 1.195, 0.151, 0.058),
    (0.081, 1.196, 0.162, 0.065),
    (0.143, 1.191, 0.164, 0.07),
    (0.375, 1.164, 0.159, 0.079),
    (0.676, 1.121, 0.132, 0.075),
    (0.96, 1.054, 0.088, 0.055),
    (1.118, 0.973, 0.042, 0.042),
  ]:

    def power(v):
      return copysign(abs(v) ** (0.54 if seal else 0.367), v)

    rows.append([(w * power(cos(t)), y + h * power(sin(t)), z) for t in steps(44, 0, tau)[:-1]])
  sheet('Inlet', rows, m['carbon'], p, wrap=True)
  if seal:
    rail('Piping', rows[1] + rows[1][:1], 0.003, m['rim'], p)


def fascia(p, m, leds, c, style):
  if style == 'lip':
    block('Collar', (0, -0.206, -0.592), (0.374, 0.152, 0.042), m['trim'], p, 0.013, (-0.19, 0, 0))
    block('DialFace', (0, -0.206, -0.57), (0.357, 0.136, 0.009), m['gasket'], p, 0.003, (-0.19, 0, 0))
    rail(
      'Wrap',
      [
        (c + x, y, z)
        for x, y, z in [
          (-0.766, -0.219, -0.64),
          (-0.554, -0.223, -0.68),
          (-0.332, -0.24, -0.692),
          (0.029, -0.223, -0.72),
          (0.33, -0.221, -0.738),
          (0.626, -0.224, -0.704),
          (0.702, -0.219, -0.644),
        ]
      ],
      0.011,
      m['trim'],
      p,
    )
  else:
    block('Collar', (0, -0.19, -0.626), (0.373, 0.154, 0.041), m['carbon'], p, 0.019, (-0.19, 0, 0))
    block('Mask', (0, -0.19, -0.603), (0.355, 0.133, 0.011), m['gasket'], p, 0.004, (-0.19, 0, 0))
  for k, x in enumerate([-0.353, 0.297, 0.5]):
    block('Vent' + str(k), (x, -0.266, -0.529), (0.133, 0.036, 0.086), m['gasket'], p, 0.011)
    for j in range(3):
      rail(
        'Trim' + str(k) + str(j),
        [(x + d, -0.274 + j * 0.007, -0.482) for d in (-0.049, 0.049)],
        0.002,
        m['rim'],
        p,
      )
  for k in range(5):
    lathe_keys = [0.33 + k * 0.041, -0.321, -0.493]
    block('Key' + str(k), lathe_keys, (0.036, 0.017, 0.032), m['blade'], p, 0.004)
    block('Icon' + str(k), (0.33 + k * 0.041, -0.312, -0.487), (0.018, 0.002, 0.003), leds, p)
  rail(
    'Seam',
    [(c + 0.705 * t, -0.249 + 0.009 * t * t, -0.494 - 0.025 * t**2) for t in steps(28, -1, 1)],
    0.003,
    m['copper'],
    p,
  )


def sill(name, path, r, mat, p):
  # Glazing is flush at the ends. Return only the long lower seam.
  points = path[:66]
  rail(name, points, 0.005, mat, p, steps=8)


def console(p, m, leds, window):
  from kit import lathe

  if window == 'flush':
    rail(
      'RailIn', [(0.302, -0.249, -0.58), (0.402, -0.228, -0.553), (0.508, -0.196, -0.532)], 0.002, leds, p
    )
    for j in range(3):
      lathe(
        'VentNut' + str(j),
        [(0, 0.002), (0.012, 0.013), (0.026, 0.014), (0.029, 0.003)],
        m['rim'],
        p,
        2,
        (0.328 + 0.054 * j, -0.245, -0.473),
        24,
      )
  else:
    for j in range(4):
      block(
        'Hotkey' + str(j),
        (0.31 + j * 0.053, -0.218, -0.588 + j * 0.015),
        (0.038, 0.044, 0.006),
        m['trim'],
        p,
        0.002,
        (0, -0.235, 0),
      )
      block(
        'Under' + str(j),
        (0.31 + j * 0.053, -0.235, -0.583 + j * 0.015),
        (0.032, 0.004, 0.0025),
        leds,
        p,
        0.0005,
        (0, -0.235, 0),
      )
  # Physical push buttons, not substitute telemetry.
  for j in range(4):
    x = 0.312 + 0.047 * j
    block('Rocker' + str(j), (x, -0.311, -0.457), (0.034, 0.028, 0.056), m['rim'], p, 0.007, (-0.158, 0, 0))
