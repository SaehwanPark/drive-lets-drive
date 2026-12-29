"""Pressed bumper openings, bonnet shoulder and rear lid.

Vertical coordinates below describe each die at its outer split. The leading
edge falls at the badge while the deck is slightly crowned at the lock.
"""

from math import exp, hypot

from kit import rail, sheet
from profiles import mix, samples, smooth, stations

from .press import bands, height, line, nose, tail, width

prow = stations(
  [
    (0.135, 0.316),
    (0.165, 0.323),
    (0.19, 0.315),
    (0.204, 0.302),
    (0.216, 0.299),
    (0.232, 0.302),
    (0.303, 0.314),
    (0.362, 0.318),
    (0.413, 0.312),
    (0.462, 0.299),
    (0.511, 0.283),
    (0.563, 0.27),
    (0.601, 0.258),
    (0.621, 0.251),
  ]
)
stern = stations(
  [
    (0.196, 0.129),
    (0.237, 0.147),
    (0.282, 0.167),
    (0.351, 0.193),
    (0.401, 0.204),
    (0.43, 0.206),
    (0.441, 0.2),
    (0.449, 0.216),
    (0.47, 0.221),
    (0.537, 0.218),
    (0.564, 0.206),
    (0.588, 0.164),
    (0.618, 0.151),
    (0.647, 0.149),
    (0.69, 0.14),
    (0.802, 0.137),
    (0.861, 0.128),
    (0.884, 0.113),
    (0.892, 0.098),
  ]
)


def opening(x, y, cx, cy, w, h, r):
  u, v = abs(x - cx) - w + r, abs(y - cy) - h + r
  return hypot(max(0, u), max(0, v)) + min(max(u, v), 0) - r


def frontcut(x, y):
  return min(
    opening(x, y, 0, 0.279, 0.443 - (y - 0.28) * 0.127, 0.088, 0.047),
    opening(abs(x), y, 0.685, 0.287, 0.149, 0.083, 0.067),
  )


def backcut(x, y):
  return opening(x, y, 0, 0.417, 0.245 + 0.031 * (y - 0.414), 0.111, 0.024)


def panel(back, t, y, offset=0, cut=True):
  end = tail if back else nose
  w = width(end, y)
  p = abs(t)
  x = t * w
  if back:
    chord = stern(y)[0]
    d = backcut(x, y)
    up = 0.032 * (1 - p * p) * smooth((y - 0.599) / 0.296)
    up += 0.043 * (1 - smooth((y - 0.196) / 0.121)) * smooth((0.732 - abs(x)) / 0.181)
    sign = 1
    depth = 0.106
  else:
    chord = prow(y)[0]
    d = frontcut(x, y)
    up = -0.08 * (1 - p**2.93) * smooth((y - 0.356) / 0.265)
    sign = -1
    depth = 0.132
  u = (max(0, 1 - p**2.33)) ** 0.393
  lip = (
    (0.005 * exp(-(((d - 0.007) / 0.011) ** 2)) - depth * smooth((0.006 - d) / 0.034)) if cut else 0
  )
  # Die relief ends inside the fascia, before its joint with the wing.
  lip *= smooth((1 - p) / 0.024)
  return (x, y + up, sign * min(2.25, abs(end) + chord * u + lip + offset))


def at(back, x, y, d=0):
  return panel(back, x / width(tail if back else nose, y), y, d, False)


def split(back, t):
  # Both ends meet the hood and deck just inside the shoulder roll.
  return panel(back, t, line(tail if back else nose)[0])


def plan(back, z, t):
  h, w, _, _ = line(z)
  p = abs(t)
  x = t * (w - 0.079)
  # Knee rising from above the headlight to the foot of the A-pillar.
  arch = 0.048 * (1 - p**2.8)
  if not back:
    actual = 0.487 + 0.145 * (z + 2.15)
    arch += 0.012 * (1 - p**5) * exp(-(((abs(x) - actual) / 0.058) ** 2))
    arch -= 0.006 * (1 - p**4) * exp(-(((abs(x) - actual + 0.059) / 0.05) ** 2))
  return x, h + arch, z


def skin(back, z, t):
  end = tail if back else nose
  anchor = split(back, t)
  # Coordinate z is the station on the side rail at this section.
  a = smooth(1 - abs(z - end) / (0.37 if back else 0.65))
  foot = plan(back, z, t)
  out = plan(back, end, t)
  return tuple(p + (u - v) * a for p, u, v in zip(foot, anchor, out, strict=True))


def base(back, t):
  return 1.728 - 0.232 * t * t if back else -0.887 + 0.182 * t * t


def closeout(body, back, m):
  end = tail if back else nose
  q = 'Rear' if back else 'Front'
  grid = set(samples(-1, 1, 110))
  # Resolve both the tight corner radii and the rounded returns.
  for x in [0.925, 0.961, 0.979, 0.987, 0.994, 0.998, 0.9996]:
    grid.update([x, -x])
  for lo, hi in [(0.212, 0.312)] if back else [(0.433, 0.525), (0.57, 0.674), (0.907, 0.991)]:
    for t in samples(lo, hi, 20):
      grid.update([t, -t])
  xs = sorted({round(t, 6) for t in grid})
  ys = [height(end, v) for v in bands]
  ys.extend(samples(0.273, 0.561, 44) if back else samples(0.146, 0.413, 45))
  if not back:
    ys.extend([0.135, 0.156, 0.204, 0.215])
  else:
    ys.extend(
      [0.41, 0.43, 0.44, 0.444, 0.449, 0.458, 0.521, 0.544, 0.56, 0.58, 0.586, 0.599, 0.636]
    )
  ys = sorted({round(v, 6) for v in ys})
  sheet('Bumper' + q, [[panel(back, t, y) for t in xs] for y in ys], m['coat'], body, flip=not back)
  for a, s in [('L', -1), ('R', 1)]:
    # A turned-under flange catches the tiny difference in tessellation
    # between the bumper die and the side pressing on the shared edge.
    seam = [panel(back, s, y) for y in ys]
    sheet(
      'Return' + q + a,
      [
        [(x - s * 0.001, h, z), (x - s * 0.006, h, z + (-0.022 if back else 0.022))]
        for x, h, z in seam
      ],
      m['coat'],
      body,
      flip=(s > 0) != back,
    )
  toes = [panel(back, t, ys[0]) for t in xs]
  sheet(
    q + 'Valance',
    [toes, [(x * 0.972, y + 0.002, z + (-0.075 if back else 0.076)) for x, y, z in toes]],
    m['shield'],
    body,
    flip=back,
  )
  if not back:
    for s, a in [(-1, 'L'), (1, 'R')]:
      sheet(
        'Cheek' + a,
        [
          [
            (s * (width(z, 0.196) + dx), y, z)
            for dx, y in [
              (-0.062, 0.139),
              (-0.012, 0.136),
              (0.002, 0.142),
              (0.012, 0.165),
              (0.006, 0.186),
              (0, 0.196),
            ]
          ]
          for z in samples(nose, -1.759, 11)
        ],
        m['coat'],
        body,
        flip=s < 0,
      )
    for s, name in [(-1, 'Left'), (1, 'Right')]:
      sheet(
        'LipEnd' + name,
        [
          [panel(False, s * t, y) for t in [0.997, 0.9998, 1.0]]
          + [(s * (width(nose, y) - 0.024), y, end + 0.026)]
          for y in [0.135, 0.143, 0.166, 0.194]
        ],
        m['coat'],
        body,
        flip=s > 0,
      )
  ts = samples(-1, 1, 80)
  sheet(
    'Boot' if back else 'Hood',
    [[skin(back, mix(end, base(back, t), k), t) for t in ts] for k in samples(0, 1, 43)],
    m['coat'],
    body,
    flip=not back,
  )
  if back:
    rail(
      'DeckShut',
      [panel(True, t, 0.685, 0.001) for t in samples(-0.399, 0.399, 60)],
      0.0041,
      m['gasket'],
      body,
    )
  else:
    rail(
      'HoodShut', [split(False, t) for t in samples(-0.504, 0.504, 64)], 0.006, m['gasket'], body
    )
  for s, label in [(-1, 'L'), (1, 'R')]:
    seam = []
    for f in samples(0, 0.998, 46):
      t = s * mix(0.9, 0.875, f)
      seam.append(skin(back, mix(end, base(back, t), f), t))
    rail(q + 'Scribe' + label, seam, 0.0021, m['gasket'], body)


def build(body, m):
  closeout(body, False, m)
  closeout(body, True, m)
