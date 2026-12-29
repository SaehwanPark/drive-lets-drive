"""Recessed multifunction pad, thumb rolls and the straight lower chord."""

from math import cos, sin, sqrt, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples, smooth
from stencil import Ink

TILT = -0.236
REACH = 0.566


def wrap(p, r, m):
  def point(t, u, v):
    # Tangent transition around the cut-off bottom, not a rescaled ellipse.
    x, y = cos(t), sin(t)
    pressure = smooth((abs(x) - 0.865) / 0.12) * smooth((y + 0.54) / 0.305)
    depth = 0.018 + 0.003 * pressure
    corner = 0.011 * smooth((y + 0.4) / 0.5) * pressure
    base = r * y
    dy = 0.5 * ((base + 0.153) + sqrt((base + 0.153) ** 2 + 0.0037**2))
    return (
      (r + depth * u) * x - 0.003 * pressure * x,
      dy - 0.153 + u * depth * y,
      v * depth + corner - 0.012 * (1 - pressure) * abs(x),
    )

  steps = samples(0, tau, 152)
  sheet(
    'Rim',
    [[point(t, u, v) for u, v in oval(18, 0.84)] for t in steps],
    m['leather'],
    p,
    wrap=True,
    flip=True,
  )
  for j, d in enumerate((-0.704, -0.55)):
    rail(
      'Thread' + str(j),
      [point(t, d, 0.84 if j else 0.724) for t in steps],
      0.00096,
      m['seam'],
      p,
      steps=5,
    )
  for i, t in enumerate((0.559, 2.58, 3.78, 5.64)):
    ring = oval(28, 0.84)
    rail(
      'Join' + str(i),
      [point(t, 1.018 * u, 1.018 * v) for u, v in ring + ring[:1]],
      0.0015,
      m['seal'],
      p,
      steps=6,
    )


def buttons(p, m, s, key):
  side = mount('Spoke' + key, parent=p)
  closed(
    'Pier' + key,
    [
      [(s * x, y + h * u, z + 0.013 * v) for u, v in oval(20, 0.543)]
      for x, y, h, z in (
        (0.031, -0.006, 0.048, -0.009),
        (0.066, -0.012, 0.041, -0.003),
        (0.104, -0.015, 0.035, 0.003),
        (0.132, -0.01, 0.037, 0.007),
        (0.149, -0.012, 0.047, 0.008),
        (0.16, -0.003, 0.068, 0.004),
        (0.17, 0.014, 0.059, 0.003),
      )
    ],
    m['gloss'],
    side,
  )
  rail(
    'TrimSpoke' + key,
    [
      (s * x, y, 0.019)
      for x, y in (
        (0.055, -0.041),
        (0.098, -0.045),
        (0.136, -0.039),
        (0.15, -0.022),
        (0.152, 0.015),
      )
    ],
    0.0033,
    m['silver'],
    side,
  )
  rail(
    'ThumbPad' + key,
    [(s * 0.158, 0.066, -0.02), (s * 0.151, 0.05, -0.005), (s * 0.148, 0.033, 0.009)],
    0.012,
    m['leather'],
    side,
  )
  ink = Ink(0.0265)
  for j, text in enumerate(
    ('RES', 'SET', '+', '-', 'MODE', 'O') if s < 0 else ('OK', '+', '-', 'TEL', 'UP', 'DN')
  ):
    x = s * (0.086 + (j % 2) * 0.035)
    y = 0.012 - (j // 2) * 0.019
    block(f'Key{j}' + key, (x, y, 0.021), (0.033, 0.017, 0.009), m['black'], side, 0.003)
    ink.text(text, x, y, 0.0059, weight=0.134)
  ink.apply('Symbols' + key, m['light'], side)
  for j in range(8):
    rail(
      'Stitch' + key + str(j),
      [(s * (0.171 + 0.002 * k), 0.081 - 0.005 * j + 0.001 * k, 0.016) for k in (-1, 1)],
      0.00078,
      m['seam'],
      side,
      steps=5,
    )


def helm(cabin, m, spec):
  column = mount('Column', (0, -spec['drop'], -REACH), cabin)
  column.rotation_euler.x = TILT
  # Return the shroud below the central RPM window as it enters the dash.
  closed(
    'Sleeve',
    [
      [(w * u, y + h * v, z) for u, v in oval(26, 0.69)]
      for z, y, w, h in (
        (-0.258, -0.084, 0.078, 0.051),
        (-0.225, -0.077, 0.075, 0.054),
        (-0.181, -0.058, 0.066, 0.052),
        (-0.093, -0.016, 0.061, 0.047),
        (-0.053, -0.004, 0.055, 0.037),
        (-0.039, 0, 0.031, 0.028),
      )
    ],
    m['seat'],
    column,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    rail(
      'Stalk' + key,
      [(s * 0.056, 0.009, -0.087), (s * 0.108, 0.021, -0.071), (s * 0.146, 0.036, -0.053)],
      0.009,
      m['seal'],
      column,
    )
    for j, x in enumerate((0.118, 0.144)):
      block(
        'End' + str(j) + key,
        (s * x, 0.024 + j * 0.009, -0.065 + j * 0.011),
        (0.032, 0.024, 0.027),
        m['black'],
        column,
        0.008,
        (0, -s * 0.319, s * 0.223),
      )
      for k in range(2):
        block(
          'Tick' + str(j) + str(k) + key,
          (s * (x - 0.004 + 0.007 * k), 0.024 + j * 0.009, -0.051 + j * 0.011),
          (0.0015, 0.011, 0.002),
          m['print'],
          column,
          angles=(0, 0, -s * 0.17),
        )
  wheel = mount('Handwheel', parent=column)
  wrap(wheel, spec['rim'], m)
  for s, key in ((-1, 'L'), (1, 'R')):
    buttons(wheel, m, s, key)
    rail(
      'BaseArm' + key,
      [
        (s * x, y, z)
        for x, y, z in (
          (0.046, -0.048, 0),
          (0.034, -0.083, 0.01),
          (0.021, -0.137, 0.006),
          (0.039, -0.149, 0.003),
        )
      ],
      0.012,
      m['gloss'],
      wheel,
    )
    rail(
      'BaseChrome' + key,
      [
        (s * x, y, z)
        for x, y, z in (
          (0.037, -0.059, 0.017),
          (0.018, -0.115, 0.019),
          (0.012, -0.124, 0.019),
          (0.003, -0.125, 0.019),
        )
      ],
      0.0027,
      m['silver'],
      wheel,
    )
  block('BaseInsert', (0, -0.129, 0.009), (0.067, 0.026, 0.018), m['black'], wheel, 0.008)
  block('BaseTrim', (0, -0.14, 0.016), (0.063, 0.005, 0.006), m['silver'], wheel, 0.002)
  for i in (-1, 1):
    block(
      'Slit' + str(i),
      (i * 0.006, -0.129, 0.019),
      (0.005, 0.011, 0.003),
      m['cut'],
      wheel,
      0.001,
      (0, 0, -0.42),
    )
  wheel = mount('BossOffset', (0, -0.008, 0), wheel)
  lathe(
    'BagBase',
    [
      (-0.063, 0.007),
      (-0.043, 0.045),
      (-0.003, 0.068),
      (0.018, 0.067),
      (0.021, 0.058),
      (0.011, 0.004),
    ],
    m['gloss'],
    wheel,
    2,
  )
  lathe(
    'PadEdge',
    [(0.018, 0.066), (0.02, 0.067), (0.021, 0.065), (0.022, 0.063), (0.016, 0.062)],
    m['rim'],
    wheel,
    2,
  )
  lathe(
    'AirBag',
    [
      (0.011, 0.001),
      (0.015, 0.061),
      (0.021, 0.063),
      (0.026, 0.06),
      (0.032, 0.054),
      (0.035, 0.044),
      (0.036, 0.026),
      (0.033, 0.001),
    ],
    m['hide'],
    wheel,
    2,
  )
  lathe(
    'Horn',
    [(0.033, 0.001), (0.034, 0.026), (0.039, 0.024), (0.041, 0.021), (0.042, 0.001)],
    m['gloss'],
    wheel,
    2,
  )
  lathe(
    'HornRing',
    [(0.039, 0.025), (0.041, 0.024), (0.041, 0.021), (0.038, 0.021)],
    m['foil'],
    wheel,
    2,
  )
  for j in (-1, 0, 1):
    block(
      'HornSlash' + str(j),
      (0.008 * j, 0, 0.042),
      (0.003, 0.025 if not j else 0.018, 0.002),
      m['silver'],
      wheel,
      0.0007,
      (0, 0, -0.397),
    )
  note = Ink(0.0358)
  note.text('AIRBAG', 0, -0.041, 0.0037)
  note.apply('Restraint', m['weave'], wheel)
