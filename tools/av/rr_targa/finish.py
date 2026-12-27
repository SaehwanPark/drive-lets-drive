"""Raked elliptical projectors, opening around the front seats and a louvred deck."""

from math import pi, cos, sin
from kit import block, rail, lathe
from arches import HANDS, projector
from street import stitch, mirrors, lens, barrel, bumper, turnback, registration, column
from interior import cabin, vent
from fourdoor import dial
from surface import steps
from .arch import shape


class Header:
  continuous = True

  def side(self, p, m, x, s, k):
    # The opening continues aft from the windshield header to the arch.
    path = [
      (x - s * dx, y, z)
      for dx, y, z in [
        (0.245, 0.094, -0.286),
        (0.206, 0.054, -0.35),
        (0.133, -0.086, -0.544),
        (0.055, -0.301, -0.764),
        (0.048, -0.395, -0.922),
      ]
    ]
    if m.get('open'):
      top = m['open'] == 'lift'
      path = [
        (x - s * 0.287, 0.201 if top else 0.137, -0.192),
        (x - s * 0.263, 0.145 if top else 0.108, -0.249),
        *path,
      ]
      if not top:
        rail(
          'Crown' + k,
          [(x - s * (0.245 + 0.564 * t), 0.096 + 0.028 * t, -0.278 - 0.021 * t) for t in steps(24)],
          0.033,
          m['seal'],
          p,
          steps=19,
        )
    rail('InnerPillar' + k, path, 0.043, m['seal'], p, steps=24)
    rail('Welt' + k, [(x - s * 0.036, y - 0.016, z + 0.018) for x, y, z in path], 0.009, m['fabric'], p)
    block('SillPad' + k, (x - s * 0.064, -0.309, -0.784), (0.149, 0.109, 0.261), m['seal'], p, 0.043)


def binnacle(spec, p, m, c, w, warm):
  block('TopPad', (c, -0.359, -0.74), (w * 2, 0.179, 0.353), m['liner'], p, 0.065)
  block('KneePad', (c, -0.504, -0.716), (w * 2, 0.208, 0.276), m['fabric'], p, 0.056)
  block('GaugeBox', (0, -0.297, -0.654), (0.55, 0.179, 0.158), m['seal'], p, 0.051, (-0.142, 0, 0))
  brow = [
    (x, -0.186 - 0.078 * (x / 0.271) ** 4, -0.56 - 0.072 * (x / 0.27) ** 2)
    for x in steps(52, -0.274, 0.274)
  ]
  rail('Brow', brow, 0.026, m['seal'], p, steps=20)
  rail('SeamDash', [(x, y - 0.01, z + 0.024) for x, y, z in brow], 0.003, m['fabric'], p)
  for h, k in HANDS:
    x = h * 0.212
    for i, (r, d, mat) in enumerate([(0.048, 0, 'disc'), (0.043, 0.004, 'seal')]):
      lathe(
        'Outer' + k + str(i),
        [(-0.03, 0.001), (-0.03, r), (d, r), (d, 0.001)],
        m[mat],
        p,
        axis=2,
        center=(x, -0.301, -0.563),
      )
    for j, a in enumerate(steps(12, -0.683, 3.819)):
      block(
        'Scale' + k + str(j),
        (x + 0.035 * cos(a), -0.301 + 0.035 * sin(a), -0.557),
        (0.007, 0.0016, 0.0016),
        m['detail'],
        p,
        0.0004,
        (0, 0, a),
      )
    a = 1.611 + h * 0.725
    block(
      'OuterHand' + k,
      (x + 0.016 * cos(a), -0.301 + 0.016 * sin(a), -0.555),
      (0.034, 0.002, 0.002),
      m['needle'],
      p,
      0.0004,
      (0, 0, a),
    )
    vent('End' + k, p, m, c + h * (w - (0.168 if m.get('open') else 0.124)), -0.35, -0.575, 0.101, 0.089)
    vent('Stack' + k, p, m, c + h * 0.075, -0.343, -0.539, 0.105, 0.071)
    rail(
      'Console' + k,
      [
        (c + h * 0.151, -0.285, -0.574),
        (c + h * 0.139, -0.451, -0.496),
        (c + h * 0.113, -0.617, -0.329),
        (c + h * 0.113, -0.63, -0.122),
      ],
      0.009,
      m['disc'],
      p,
    )
    dial(p, m, c + h * 0.103, -0.489, -0.484, 0.017, k)
    for j in range(4):
      block(
        'Bank' + k + str(j),
        (c + h * 0.079, -0.574 - 0.011 * j, -0.392 + 0.047 * j),
        (0.042, 0.019, 0.039),
        m['dark'],
        p,
        0.006,
        (-0.192, 0, 0),
      )
  block('PCM', (c, -0.434, -0.567), (0.274, 0.286, 0.121), m['seal'], p, 0.028, (-0.19, 0, 0))
  block('Radio', (c, -0.449, -0.492), (0.171, 0.105, 0.011), m['gloss'], p, 0.005, (-0.19, 0, 0))
  block('Bridge', (c, -0.642, -0.327), (0.21, 0.082, 0.435), m['trim'], p, 0.024, (-0.215, 0, 0))
  if warm:
    rail(
      'Insert',
      [(x, -0.415, -0.566 - 0.087 * ((x - c) / w) ** 2) for x in steps(32, c + 0.164, c + w)],
      0.011,
      m['rim'],
      p,
    )


def complete(spec, body, p, m, variant):
  warm = variant != 'shadow'
  if variant in ('lift', 'frame'):
    m['open'] = variant
    # Parts exposed through the open top stay on the outer shell when
    # the live instruments move to the camera branch.
    block('CrashPad', (0, 0.701, -0.551), (1.456, 0.141, 0.279), m['seat'], p, 0.045)
    block('PodTop', (-0.343, 0.782, -0.523), (0.522, 0.129, 0.19), m['seal'], p, 0.048)
    block('Ledge', (0, 0.683, -0.41), (1.382, 0.069, 0.056), m['sand'], p, 0.022)
    block('GearCover', (0, 0.434, -0.294), (0.234, 0.114, 0.489), m['rim'], p, 0.043, (-0.354, 0, 0))
  m.update(platePocket=True, shelf='curve', stopAt='bias', round=True)
  panel, deck, f = shape(spec, p, m)
  front = bumper(
    p,
    m,
    -1,
    2.18,
    0.817,
    0.194,
    [
      (0.116, 0.029, 'seal'),
      (0.155, 0.019, 'coat'),
      (0.217, 0.047, 'coat'),
      (0.335, 0.023, 'coat'),
      (0.431, 0, 'coat'),
      (0.475, 0.037, 'seal'),
      (0.492, 0.056, None),
    ],
  )
  back = bumper(
    p,
    m,
    1,
    2.18,
    0.842,
    0.179,
    [
      (0.133, 0.063, 'seal'),
      (0.279, 0.032, 'seal'),
      (0.307, 0.023, 'coat'),
      (0.471, 0, 'coat'),
      (0.56, 0.024, 'coat'),
      (0.599, 0.048, None),
    ],
  )
  lens('Undertray', p, front, -1, 0, 0.227, 0.312, 0.043, m['gasket'], exp=0.41)
  lens(
    'BridgeRed',
    p,
    f,
    1,
    0,
    0.666,
    0.477,
    0.012 if warm else 0.019,
    m['lacquer' if warm else 'run'],
    rim=(0.004, m['seal']),
  )
  registration(p, m, 2.151, 0.439)
  block('Apron', (0, 0.195, 1.914), (1.419, 0.106, 0.42), m['seal'], p, 0.039)

  def line(z, w, lift):
    return [deck(1 if u > 0 else -1, abs(u), z, lift) for u in steps(56, -w, w)]

  for j in range(15):
    z = 1.625 + j * 0.023
    rail('Mesh' + str(j), line(z, 0.565, 0.009), 0.012, m['gasket'], p)
  for j in range(3):
    rail('Louvre' + str(j), line(1.65 + j * 0.129, 0.562, 0.021), 0.014, m['rim' if warm else 'coat'], p)
  rail('ThirdStop', line(1.591, 0.21, 0.015), 0.012, m['stop'], p)
  rail('Spoiler', line(2.03, 0.757, 0.01), 0.011, m['seal'], p)
  for h, k in HANDS:
    stitch(
      'Door' + k,
      panel,
      p,
      m,
      h,
      [
        (0.73, -0.705),
        (0.681, -0.771),
        (0.244, -0.81),
        (0.187, -0.718),
        (0.189, 0.401),
        (0.232, 0.483),
        (0.731, 0.494),
      ],
      0.0037,
    )
    stitch('Sill' + k, panel, p, m, h, [(0.16, -0.861), (0.18, 0.817)], 0.026, 'coat', 0.009)
    stitch('Inset' + k, panel, p, m, h, [(0.191, -0.87), (0.21, 0.83)], 0.005)
    block('PullWell' + k, panel(h, 0.675, 0.347, 0.011), (0.021, 0.063, 0.177), m['dark'], p, 0.01)
    block('Pull' + k, panel(h, 0.685, 0.351, 0.027), (0.022, 0.029, 0.166), m['coat'], p, 0.009)
    mirrors(p, m, h, k, 0.886, 0.809, -0.496, 0.936)
    rail(
      'Bonnet' + k,
      [deck(h, 0.47 + 0.179 * t, -2.123 + t * 1.299, 0.003) for t in steps(53)],
      0.0035,
      m['gasket'],
      p,
    )
    rail(
      'Hatch' + k,
      [deck(h, 0.611 + 0.041 * t, 1.551 + 0.477 * t, 0.004) for t in steps(24)],
      0.0033,
      m['gasket'],
      p,
    )
    projector(
      p,
      m,
      h,
      k,
      (0.61, 0.64, -2.052),
      0.12 if warm else 0.104,
      0.148 if warm else 0.135,
      0.749 if warm else 0.801,
      0.375,
    )
    lens(
      'Eye' + k,
      p,
      front,
      -1,
      h * 0.575,
      0.321,
      0.184,
      0.112,
      m['gasket'],
      rim=(0.005, m['seal']),
      exp=0.527,
      slope=0.017 * h,
      skew=0.016 * h,
    )
    for j in range(3):
      lens(
        'Duct' + k + str(j),
        p,
        front,
        -1,
        h * 0.57,
        0.267 + 0.047 * j,
        0.153,
        0.009,
        m['trim'],
        skew=0.014 * h,
        lift=0.023,
      )
    lens('Running' + k, p, front, -1, h * 0.575, 0.415, 0.167, 0.017, m['head'], lift=0.026, skew=0.015 * h)
    lens(
      'Signal_F' + k, p, front, -1, h * 0.587, 0.39, 0.14, 0.012, m['signal'], lift=0.025, skew=0.016 * h
    )
    lens(
      'StopCase' + k,
      p,
      f,
      1,
      h * 0.593,
      0.641,
      0.206,
      0.046,
      m['lacquer'],
      exp=0.623,
      skew=h * 0.024,
      rim=(0.005, m['seal']),
    )
    turnback(p, m, h, k, f, panel, 0.699, 1.804, 1.974, 0.615, 0.706, False)
    lens(
      'Brake_' + k,
      p,
      f,
      1,
      h * 0.607,
      0.656,
      0.198,
      0.018 if warm else 0.027,
      m['stop'],
      lift=0.034,
      skew=0.026 * h,
      exp=0.592,
    )
    lens('Signal_R' + k, p, f, 1, h * 0.622, 0.626, 0.132, 0.01, m['signal'], lift=0.036, skew=0.018 * h)
    lens('White' + k, p, f, 1, h * 0.463, 0.604, 0.042, 0.011, m['reverse'], lift=0.033, skew=0.006 * h)
    lens('Reflector' + k, p, back, 1, h * 0.634, 0.365, 0.095, 0.011, m['lacquer'], skew=0.016 * h)
    lens('PipeCove' + k, p, back, 1, h * 0.573, 0.221, 0.138, 0.072, m['gasket'])
    for n, x in enumerate([0.518, 0.624]):
      barrel('Pipe' + k + str(n), p, m, h * x, 0.217, 2.154, 0.042)
    block(
      'UpperCard' + k,
      (h * 0.736, 0.667, 0.02),
      (0.084, 0.188, 1.404),
      m['sand' if warm else 'seat'],
      p,
      0.026,
    )
    rail(
      'DoorCap' + k,
      [(h * 0.734, 0.737 + 0.027 * t, -0.683 + 1.386 * t) for t in steps(24)],
      0.022,
      m['seal'],
      p,
    )
  if warm:
    m['upholstery'] = m['sand']
  a = 0.594 if warm else 0.391
  group = cabin(spec, body, m, lambda *a: binnacle(*a, warm), 'reach', (-a, pi + a, pi * 1.5), Header())
  column(group, 0.452, 0.342)
