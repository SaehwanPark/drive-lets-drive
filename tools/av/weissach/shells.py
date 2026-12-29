"""Thin bucket shells with through slots, separate pads and stitched rolled edges. B105–118."""

from math import atan2, cos, exp, sin

from kit import block, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

# Height, half width, centreline of the upholstery, forward reach of the bolsters.
back = stations(
  [
    (0.328, 0.205, 0.179, 0.082),
    (0.417, 0.218, 0.168, 0.123),
    (0.562, 0.219, 0.150, 0.164),
    (0.694, 0.219, 0.176, 0.126),
    (0.792, 0.231, 0.189, 0.10),
    (0.891, 0.270, 0.208, 0.095),
    (0.928, 0.266, 0.214, 0.089),
    (0.982, 0.202, 0.218, 0.071),
    (1.016, 0.155, 0.222, 0.042),
    (1.075, 0.137, 0.229, 0.023),
    (1.125, 0.131, 0.234, 0.019),
    (1.160, 0.115, 0.242, 0.016),
    (1.181, 0.081, 0.249, 0.012),
    (1.192, 0.026, 0.261, 0.006),
  ]
)


def passage(tag, p, m, frame, s):
  """Map a squared annulus to both skins. Roll the return around the open slot."""
  rim = []
  # Match each of the four adjoining edges at twelve intervals.
  for i in range(4):
    for j in range(12):
      t = j / 6 - 1
      u, v = ((1, t), (-t, 1), (-1, -t), (t, -1))[i]
      a = atan2(v, u)
      rim.append(((u + 1) / 2, (v + 1) / 2, cos(a), sin(a)))
  shoulder = tag.startswith('Shoulder')

  def shape(a, b, r):
    def rounded(t):
      return (-1 if t < 0 else 1) * abs(t) ** 0.625

    x, y = rounded(a), rounded(b)
    if shoulder:
      return 0.455 + r * (0.218 * x - 0.037 * y), 0.485 + r * (-0.123 * x + 0.123 * y)
    return 0.582 + r * (0.306 * x - 0.011 * y), 0.64 + r * (0.048 * x + 0.074 * y)

  def curve(d, r=1, t=1):
    return [frame(*blend((u, v), shape(a, b, r), t), d) for u, v, a, b in rim]

  for j, d in enumerate([0, 1]):
    sheet(
      tag + 'Skin' + str(j),
      [curve(d, 1.2, t) for t in samples(0, 1, 8)],
      m['skin'] if not j or not shoulder else m['gloss'],
      p,
      flip=(s > 0) != bool(j),
      wrap=True,
    )
  sheet(
    tag + 'Bound',
    [
      curve(d, r)
      for d, r in [
        (0.06, 1.25),
        (-0.012, 1.177),
        (-0.045, 1.10),
        (-0.012, 1.04),
        (0.047, 1.02),
        (0.12, 1.00),
      ]
    ],
    m['trim'] if shoulder else m['gasket'],
    p,
    flip=s > 0,
    wrap=True,
  )
  sheet(
    tag + 'Return',
    [
      curve(d, r)
      for d, r in [
        (0.115, 1.001),
        (0.26, 0.993),
        (0.944, 0.993),
        (1.025, 1.013),
        (1.017, 1.16),
        (0.85, 1.248),
      ]
    ],
    m['gasket'],
    p,
    flip=s > 0,
    wrap=True,
  )


def spine(p, m, k, x):
  def skin(s, u, y, d):
    w, z, wing = back(y)
    curve = 0.15 * u * u + 0.85 * smooth((u - 0.577) / 0.437)
    thick = 0.026 + 0.016 * smooth((y - 0.953) / 0.111)
    return x + s * u * w, y, z - wing * curve + d * thick

  lo, hi = 0.887, 1.048
  for s in [-1, 1]:
    tag = k + ('A' if s < 0 else 'B')
    passage('Shoulder' + tag, p, m, lambda u, v, d, s=s: skin(s, u, mix(lo, hi, v), d), s)
    for i, ys in enumerate([samples(0.328, lo, 35), samples(hi, 1.192, 18)]):
      for j, d in enumerate([0, 1]):
        sheet(
          'Cheek' + tag + str(i) + str(j),
          [[skin(s, u, y, d) for u in samples(0, 1, 12)] for y in ys],
          m['skin' if d == 0 else 'gloss'],
          p,
          flip=(s > 0) != bool(j),
        )
    loop = [
      (1, y) for y in samples(0.328, lo, 35) + samples(lo, hi, 12)[1:] + samples(hi, 1.192, 18)[1:]
    ]
    loop.extend((u, 1.192) for u in samples(1, 0, 12)[1:])

    def roll(u, y, d, r, s=s):
      a, b, c = skin(s, u, y, d)
      return a + s * r * u, b + r * smooth((y - 1.135) / 0.057), c

    sheet(
      'Roll' + tag,
      [
        [
          roll(u, y, d, r)
          for d, r in [(0, 0), (0.066, 0.007), (0.31, 0.013), (0.72, 0.012), (0.986, 0.006), (1, 0)]
        ]
        for u, y in loop
      ],
      m['skin'],
      p,
      flip=s > 0,
    )
    for j, d in enumerate([0.393, 0.62]):
      rail(
        'Cord' + tag + str(j),
        [roll(u, y, d, 0.01209) for u, y in loop],
        0.00115,
        m['thread'],
        p,
        steps=5,
      )


def base(p, m, k, x):
  for s in [-1, 1]:
    tag = k + ('A' if s < 0 else 'B')

    def cushion(u, v, d, s=s):
      z = mix(-0.182, -0.044, u)
      h = 0.491 + 0.051 * smooth((z + 0.174) / 0.174)
      y = mix(0.318, h, v)
      return x + s * (0.167 + 0.039 * d + 0.021 * v), y, z

    passage('Lap' + tag, p, m, cushion, -s)
    for j, z in enumerate([-0.269, 0.096]):

      def end(v, d, i=j, z=z, s=s, cushion=cushion):
        a, b, _ = cushion(i, v, d)
        if i == 0:
          return a - 0.015 * s * (1 - v), b - 0.028 * v, z + 0.019 * (2 * v - 1) ** 4
        y = b + 0.091 * v
        w, zc, reach = back(y)
        return x + s * (w - 0.026 + 0.032 * d), y, zc - reach + 0.012 + d * 0.011

      for d in [0, 1]:
        sheet(
          'HipSide' + tag + str(j) + str(d),
          [
            [blend(cushion(j, v, d), end(v, d), t) for t in samples(0, 1, 4)]
            for v in samples(0, 1, 12)
          ],
          m['skin'],
          p,
          flip=((s > 0) != bool(j)) != bool(d),
        )
      sheet(
        'HipEnd' + tag + str(j),
        [[end(v, d) for d in samples(0, 1, 6)] for v in samples(0, 1, 12)],
        m['skin'],
        p,
        flip=(s > 0) != bool(j),
      )
    path = [(x + s * 0.2075, 0.463, -0.25)]
    path.extend(cushion(u, 1, 0.5) for u in samples(0, 1, 12))
    path.append((x + s * 0.209, path[-1][1] + 0.091, 0.023))
    rail('HipTop' + tag, path, 0.01985, m['skin'], p, steps=16)
    closed(
      'HipNose' + tag,
      [
        [(x + s * (0.2075 + r * u), 0.463 + r * v, z) for u, v in oval(16)]
        for z, r in [(-0.268, 0.003), (-0.263, 0.015), (-0.255, 0.019), (-0.248, 0.02)]
      ],
      m['skin'],
      p,
    )
    rail(
      'HipStitch' + tag,
      [(a + s * 0.004, b + 0.0193, c) for a, b, c in path],
      0.00131,
      m['thread'],
      p,
      steps=6,
    )
    block('Runner' + tag, (x + s * 0.156, 0.256, -0.026), (0.026, 0.043, 0.468), m['lug'], p, 0.006)
    block(
      'Slider' + tag, (x + s * 0.156, 0.283, -0.018), (0.021, 0.024, 0.402), m['trim'], p, 0.004
    )
  closed(
    'SeatPan' + k,
    [
      [(x + a * w, y, z + b * d) for a, b in oval(40, 0.34)]
      for y, w, z, d in [
        (0.284, 0.156, -0.024, 0.185),
        (0.294, 0.197, -0.016, 0.218),
        (0.32, 0.212, -0.037, 0.228),
        (0.353, 0.211, -0.038, 0.23),
        (0.381, 0.185, -0.046, 0.222),
      ]
    ],
    m['gasket'],
    p,
  )


def pad(tag, p, m, x, name, low, high, upright):
  # A shallow trough under the centre seam and stretched creases at the corners.
  def point(u, v, depth=0):
    a = mix(low, high, v)
    roll = 0.005 * exp(-((u / 0.073) ** 2)) + 0.016 * u**4 + 0.006 * (2 * v - 1) ** 8
    fold = 0.0016 * sin(34 * v + 4 * u) * abs(u) ** 3 + 0.00096 * sin(17 * v + 5 * u + 2) * abs(u)
    settle = roll + fold + depth
    if upright:
      w, z, _ = back(a)
      return x + u * min(0.155, 0.674 * w), a, z - 0.045 + settle - 0.031 * u**4
    return x + 0.173 * u, 0.407 - 0.144 * (a - 0.046) - settle, a

  d = 0.016 if upright else 0.053
  side = [(0, d), (0.002, d * 0.23), (0.013, 0.005), (0.031, 0.0013)]
  levels = (
    side + [(t, 0) for t in samples(0.069, 0.931, 17)] + [(1 - v, depth) for v, depth in side[::-1]]
  )
  closed(
    tag,
    [
      [point(u, v, h) for u in samples(-1, 1, 26)]
      + [point(0.994, v, h + 0.012), point(0, v, h + 0.022), point(-0.994, v, h + 0.012)]
      for v, h in levels
    ],
    m[name],
    p,
  )
  for i, u in enumerate([-0.025, 0.025]):
    rail(
      tag + 'Welt' + str(i),
      [point(u, v, h - 0.0002) for v, h in levels[1:-1]],
      0.00074,
      m['stitch' if name != 'ash' else 'thread'],
      p,
      steps=5,
    )


def bucket(p, m, k, s):
  x = 0.338 * s
  spine(p, m, k, x)
  base(p, m, k, x)
  pad('Thigh' + k, p, m, x, 'slate', -0.286, -0.086, False)
  pad('Pelvis' + k, p, m, x, 'stone', -0.085, 0.129, False)
  pad('Waist' + k, p, m, x, 'chalk', 0.357, 0.602, True)
  pad('Scapula' + k, p, m, x, 'ash', 0.603, 0.846, True)
  a = x - s * 0.251
  rail('Cable' + k, [(a, 0.24, 0.193), (a, 0.358, 0.085), (a, 0.447, 0.034)], 0.010, m['liner'], p)
  block(
    'TongueSlot' + k,
    (a, 0.467, 0.022),
    (0.03, 0.066, 0.047),
    m['gasket'],
    p,
    0.006,
    angles=(-0.517, 0, 0),
  )
  block(
    'RedButton' + k,
    (a - s * 0.002, 0.494, 0.001),
    (0.022, 0.012, 0.033),
    m['web'],
    p,
    0.003,
    angles=(-0.517, 0, 0),
  )
