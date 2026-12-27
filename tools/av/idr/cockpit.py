"""Single-seat tub and removable wheel in DriverEye coordinates."""

from kit import mount, block, rail, lathe
from arches import HANDS, fin


def fit(spec, body, m, raised, refit):
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  p = mount('InnerTrim', parent=cabin)
  x = -eye[0]
  block('Headrest', (0, -0.078, 0.234), (0.287, 0.26, 0.088), m['hide'], cabin, 0.036)
  block(
    'Back',
    (0, -0.314, 0.188 if refit else 0.166),
    (0.323, 0.466, 0.087),
    m['hide'],
    cabin,
    0.037,
    (-0.149, 0, 0),
  )
  block('Seat', (0, -0.599, -0.128), (0.395, 0.101, 0.556), m['fabric'], cabin, 0.042)
  block('Vault', (x, -0.394, -0.779), (0.911, 0.292, 0.255), m['carbon'], p, 0.079)
  block('Binnacle', (0, -0.259, -0.691), (0.346, 0.168, 0.113), m['gloss'], p, 0.026)
  block('Hood', (0, -0.18, -0.684), (0.353, 0.013, 0.126), m['hide'], p, 0.006)
  mount('DialMount', (0, -0.254, -0.63), p)
  block('Crown', (x, 0.155 if refit else 0.162, -0.09), (0.653, 0.022, 0.471), m['hide'], p, 0.009)
  for h, k in HANDS:
    rail(
      'Belt' + k,
      [
        (h * u, y, z)
        for u, y, z in [
          (0.08, 0.028, 0.198),
          (0.105, -0.069, 0.122),
          (0.139, -0.344, 0.106),
          (0.143, -0.575, -0.104),
        ]
      ],
      0.018,
      m['aqua'],
      cabin,
    )
    post = (
      [
        (0.426, -0.256, -0.766),
        (0.397, -0.201, -0.696),
        (0.362, -0.041, -0.48),
        (0.321, 0.111, -0.309),
        (0.252, 0.147, -0.24),
      ]
      if raised
      else [
        (0.419, -0.256, -0.697),
        (0.396, -0.084, -0.467),
        (0.331, 0.069, -0.245),
        (0.244, 0.142, -0.133),
      ]
    )
    rail('Post' + k, [(x + h * u, y, z) for u, y, z in post], 0.021 if refit else 0.029, m['hide'], p)
    rail(
      'Brace' + k,
      [(x + h * (u - 0.006), y - 0.014, z + 0.024) for u, y, z in post],
      0.007,
      m['graphite'],
      p,
    )
    block('Wall' + k, (x + h * 0.409, -0.427, -0.22), (0.077, 0.428, 1.116), m['carbon'], p, 0.038)
    rail('Trim' + k, [(x + h * 0.376, -0.22, z) for z in (0.097, -0.245, -0.618)], 0.011, m['rim'], p)
    block(
      'SwitchPanel' + k,
      (x + h * 0.295, -0.351, -0.572),
      (0.178, 0.213, 0.108),
      m['hide'],
      p,
      0.018,
      (-0.27, 0, 0),
    )
    for i in range(4):
      u = x + h * (0.257 + 0.064 * (i % 2))
      v = -0.303 - (i // 2) * 0.061
      block(
        'Breaker' + k + str(i),
        (u, v, -0.513 + 0.02 * (i // 2)),
        (0.031, 0.034, 0.021),
        m[['pin', 'dark', 'aqua', 'rim'][i]],
        p,
        0.006,
        (-0.27, 0, 0),
      )
    fin(
      'Sill' + k,
      x + h * 0.449,
      0.094,
      [(-0.21, -0.815), (-0.192, -0.478), (-0.171, -0.129), (-0.452, 0.049), (-0.455, -0.86)],
      m['hide'],
      p,
      0.019,
    )
  column = mount('Column', (0, -spec['drop'] + 0.014, -0.454 if raised else -0.42), cabin)
  column.rotation_euler.x = -0.245
  wheel = mount('Handwheel', parent=column)
  lathe(
    'Coupler',
    [(-0.149, 0.012), (-0.118, 0.041), (-0.052, 0.052), (-0.032, 0.038), (-0.032, 0.009)],
    m['dark'],
    wheel,
    axis=2,
  )
  block('Bus', (0, -0.004, -0.008), (0.237, 0.148, 0.038), m['carbon'], wheel, 0.017)
  block('Stripe', (0, 0.062, 0.012), (0.109, 0.008, 0.003), m['aqua'], wheel, 0.001)
  for h, k in HANDS:
    path = [
      (h * u, y, 0.005)
      for u, y in [
        (0.069, 0.063),
        (0.111, 0.086),
        (0.133, 0.073),
        (0.142, 0.047),
        (0.132, 0.005),
        (0.136, -0.049),
        (0.117, -0.082),
        (0.077, -0.075),
      ]
    ]
    rail('Grip' + k, path, 0.018, m['fabric'], wheel)
    block('Rocker' + k, (h * 0.125, -0.004, -0.045), (0.057, 0.093, 0.012), m['dark'], wheel, 0.004)
    for i in range(3):
      u = h * (0.089 - i * 0.026)
      lathe(
        'Push' + k + str(i),
        [(0.008, 0.003), (0.009, 0.012), (0.019, 0.011), (0.023, 0.009), (0.023, 0.003)],
        m[['pin', 'run', 'aqua'][i]],
        wheel,
        axis=2,
        center=(u, 0.039 - 0.01 * i, 0),
        steps=20,
      )
    lathe(
      'Dial' + k,
      [(0.007, 0.004), (0.01, 0.024), (0.025, 0.022), (0.027, 0.004)],
      m['rim'],
      wheel,
      axis=2,
      center=(h * 0.081, -0.027, 0),
      steps=32,
    )
    block('Mark' + k, (h * 0.081, -0.016, 0.027), (0.004, 0.016, 0.004), m['pin'], wheel, 0.001)
  return p
