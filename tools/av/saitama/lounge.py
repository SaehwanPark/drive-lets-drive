"""Five places, soft leather panels drawn in to the sewn bands, broad head restraints."""

from math import cos, exp, pi, sin, sqrt

from kit import block, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations


def head(label, x, y, z, width, height, depth, p, m):
  def point(a, u, v):
    f = 1 - 0.132 * u**2
    return x + width * a * f, y + u * height, z + u * 0.025 + depth * v * (1 - 0.325 * u * u)

  for j in [-1, 1]:
    block(
      'Stay' + label + str(j),
      (x + j * 0.071, y - height - 0.025, z - 0.023),
      (0.012, 0.109, 0.012),
      m['foil'],
      p,
      0.004,
    )
  rows = []
  for u in samples(-1, 1, 22):
    r = 0.782 + 0.218 * smooth((1 - abs(u)) / 0.342)
    rows.append([point(a * r, u, b * r) for a, b in oval(40, 0.573)])
  closed('Headrest' + label, rows, m['seat'], p)
  for j in [-1, 1]:
    rail(
      'Hem' + label + str(j),
      [point(j * 0.741, u, -0.878) for u in samples(-0.75, 0.749, 19)],
      0.00145,
      m['grain'],
      p,
      steps=7,
    )


shape = stations(
  [
    (0, 0.211, 0.168, 0.042),
    (0.082, 0.247, 0.3, 0.107),
    (0.265, 0.258, 0.319, 0.125),
    (0.523, 0.253, 0.347, 0.109),
    (0.648, 0.244, 0.375, 0.094),
    (0.81, 0.228, 0.423, 0.086),
    (0.933, 0.221, 0.472, 0.079),
    (0.969, 0.215, 0.484, 0.071),
    (0.993, 0.195, 0.489, 0.055),
    (1, 0.164, 0.491, 0.05),
  ]
)


def padded(u, a, b):
  return exp(-(((u - a) / b) ** 2))


def pleat(u, t):
  # Creases gather unevenly at the two upper seam lines.
  bias = sin(21 * u + t * 2) * 0.002
  band = padded(t, 0.594 + bias, 0.013) + padded(t, 0.706 - bias, 0.011)
  folds = (
    0.0015
    * sin(109 * u + 1.8 * cos(32 * u) + 12 * t)
    * padded(t, 0.652, 0.111)
    * (0.75 + 0.27 * cos(21 * u))
  )
  return 0.012 * band + folds


def front(s, idx, base, m):
  p = mount('Seat' + idx, parent=base)
  x = s * 0.406
  for d in [-1, 1]:
    block(
      f'Track{idx}{d}',
      (x + d * 0.163, 0.309, 0.056),
      (0.039, 0.037, 0.487),
      m['graphite'],
      p,
      0.009,
    )
  block('Plinth' + idx, (x, 0.365, 0.033), (0.466, 0.093, 0.456), m['grain'], p, 0.033)

  def squab(u, t):
    z = mix(-0.202, 0.342, t)
    h = (
      0.54
      - 0.061 * t
      + 0.011 * sin(t * 6.24)
      + 0.062 * smooth((abs(u) - 0.602) / 0.323) * (0.78 + 0.22 * sin(pi * t))
    )
    h -= 0.012 * padded(abs(u), 0.662, 0.028) + 0.009 * padded(t, 0.405, 0.017)
    h += (
      0.0013
      * sin(123 * u + 1.97 * sin(22 * u) + t * 16)
      * padded(t, 0.405, 0.092)
      * (0.78 + 0.29 * sin(27 * u))
    )
    h -= 0.058 * smooth((abs(u) - 0.881) / 0.119) + 0.076 * smooth((0.096 - t) / 0.096)
    return x + u * (0.259 - 0.022 * t - 0.021 * abs(2 * t - 1) ** 6), h, z

  def back(u, t):
    width, centre, d = shape(t)
    y = 0.473 + t * 0.682
    offset = abs(u)
    lateral = 0.079 * padded(offset, 0.81, 0.196) * padded(t, 0.382, 0.34)
    z = centre - d - lateral + 0.055 * smooth((offset - 0.864) / 0.136)
    z += 0.012 * padded(offset, 0.644, 0.021) + 0.023 * smooth((t - 0.944) / 0.056)
    z += pleat(u, t) * (1 - smooth((offset - 0.59) / 0.063))
    return x + width * u, y, z

  us = samples(-1, 1, 80)
  for name, fn, k in [('Base', squab, 55), ('Lounge', back, 86)]:
    ts = samples(0, 1, k)
    sheet(name + 'Foam' + idx, [[fn(u, t) for u in us] for t in ts], m['seat'], p, flip=True)
    # Wrap the side seam around the shell without exposing the inner face.
    contour = []
    for t in ts:
      a, b = fn(-1, t), fn(1, t)
      if name == 'Base':
        contour.append(
          [
            a,
            (a[0] + 0.007, 0.417, a[2]),
            (a[0] + 0.03, 0.396, a[2]),
            (b[0] - 0.027, 0.396, b[2]),
            (b[0] - 0.006, 0.414, b[2]),
            b,
          ]
        )
      else:
        w, c, d = shape(t)
        contour.append(
          [
            a,
            (x - w - 0.006, a[1], c + 0.039),
            (x - w + 0.022, a[1], c + 0.077),
            (x, a[1], c + 0.089),
            (x + w - 0.022, b[1], c + 0.077),
            (x + w + 0.006, b[1], c + 0.039),
            b,
          ]
        )
    sheet('SeatReturn' + idx + name, contour, m['grain'], p)
    for j in [0, -1]:
      curve = [fn(u, ts[j]) for u in us]
      if name == 'Base':
        inner = [(e[0], 0.396, e[2]) for e in curve]
      else:
        c = shape(ts[j])[1]
        inner = [
          (e[0], e[1], c + mix(0.042, 0.087, 1 - u * u)) for e, u in zip(curve, us, strict=True)
        ]
      sheet('TopFold' + idx + name + str(j), [curve, inner], m['seat'], p, flip=j < 0)
    for d in (-1, 1):
      rail(f'Piping{idx}{name}{d}', [fn(d * 0.666, t) for t in ts], 0.00148, m['cord'], p, steps=7)
    for j, t in enumerate([0.405] if name == 'Base' else [0.594, 0.706]):
      rail(
        f'FoldLine{idx}{name}{j}',
        [fn(u, t) for u in samples(-0.637, 0.637, 50)],
        0.0017,
        m['mat'],
        p,
      )
  head(idx, x, 1.26, 0.48, 0.133, 0.094, 0.071, p, m)
  block(
    'CoverPocket' + idx,
    (x, 0.688, 0.442),
    (0.38, 0.244, 0.019),
    m['grain'],
    p,
    0.007,
    (0.159, 0, 0),
  )
  rail(
    'SeatAnchor' + idx,
    [(s * 0.214, 0.367, 0.227), (s * 0.149, 0.414, 0.21), (s * 0.143, 0.472, 0.196)],
    0.017,
    m['seal'],
    p,
  )
  block(
    'Release' + idx,
    (s * 0.143, 0.499, 0.195),
    (0.043, 0.064, 0.053),
    m['black'],
    p,
    0.012,
    (0.163, 0, 0),
  )
  block('Tab' + idx, (s * 0.143, 0.532, 0.2), (0.034, 0.011, 0.038), m['stopRed'], p, 0.004)


def build(room, m):
  seats = mount('FrontSeats', parent=room)
  for tag, s in [('L', -1), ('R', 1)]:
    front(s, tag, seats, m)


def rear(room, m):
  p = mount('RearSuite', parent=room)

  # The rear wheelhouses encroach on the outer corners of the cushion.
  def cushion(u, t):
    edge = smooth((abs(u) - 0.61) / 0.259)
    x = 0.712 * u
    z = mix(0.654, 1.228 - 0.221 * edge, t)
    cover = 0.533 + 0.018 * abs(u) ** 4 - 0.039 * t - 0.036 * smooth((0.111 - t) / 0.111)
    cover += 0.019 * padded(u, 0, 0.191) - 0.012 * padded(abs(u), 0.296, 0.017)
    cover -= 0.009 * padded(t, 0.389, 0.015)
    return x, cover, z

  sheet(
    'Bench',
    [[cushion(u, t) for u in samples(-1, 1, 82)] for t in samples(0, 1, 44)],
    m['seat'],
    p,
    flip=True,
  )
  for j in [-1, 1]:
    rail(
      'ThreePlace' + str(j), [cushion(j * 0.296, t) for t in samples(0, 1, 45)], 0.002, m['cord'], p
    )
  block('Riser', (0, 0.391, 0.813), (1.432, 0.191, 0.321), m['grain'], p, 0.039)
  block('BenchFrame', (0, 0.412, 0.934), (0.949, 0.165, 0.587), m['seat'], p, 0.053)

  # The lower seatback wraps the arches. Upper bolster returns to full width.
  def lean(u, t):
    w = 0.698
    z = 1.123 + 0.304 * t - 0.071 * abs(u) ** 4 - 0.039 * padded(t, 0.346, 0.25)
    z += pleat(u, t) * smooth((abs(u) - 0.23) / 0.119) + 0.018 * padded(abs(u), 0.287, 0.024)
    y = 0.472 + 0.627 * t
    clearance = 1.374 - sqrt(max(0, 0.395**2 - (max(0, y - 0.342)) ** 2))
    z = mix(z, min(z, clearance - 0.017), smooth((abs(u) - 0.619) / 0.11))
    return w * u, y, z

  sheet(
    'RearLeather',
    [[lean(u, t) for u in samples(-1, 1, 107)] for t in samples(0, 1, 72)],
    m['seat'],
    p,
    flip=True,
  )
  for j in [-1, 1]:
    rail(
      'BolsterJoin' + str(j), [lean(j * 0.29, t) for t in samples(0, 1, 49)], 0.003, m['grain'], p
    )
  block('FoldArm', (0, 0.783, 1.235), (0.311, 0.496, 0.124), m['seat'], p, 0.039, (0.421, 0, 0))
  block('ParcelShelf', (0, 1.015, 1.637), (1.407, 0.062, 0.455), m['grain'], p, 0.029)
  for i, s in enumerate([-1, 0, 1]):
    head(
      'Rear' + str(i),
      s * 0.435,
      1.148 if s else 1.106,
      1.411,
      0.123 if s else 0.109,
      0.074,
      0.065,
      p,
      m,
    )
  # Third brake light faces out under the backlight rather than through a headrest.
  closed(
    'HighMount',
    [
      [((0.19 - 0.023 * v) * u, 1.103 + 0.059 * v, z) for u, v in oval(24, 0.33)]
      for z in [1.472, 1.605]
    ],
    m['grain'],
    p,
  )
  block('HighStop', (0, 1.136, 1.606), (0.326, 0.029, 0.009), m['stop'], p, 0.004)
  for s in [-1, 1]:
    block(
      'GrandBuckle' + str(s), (s * 0.19, 0.53, 1.087), (0.039, 0.047, 0.055), m['black'], p, 0.007
    )
    block(
      'GrandTab' + str(s), (s * 0.19, 0.553, 1.087), (0.03, 0.01, 0.039), m['stopRed'], p, 0.004
    )
  p = mount('Safety', parent=room)
  for i, (x, z) in enumerate([(-0.612, 1.263), (0.144, 1.303), (0.612, 1.263)]):
    sheet(
      'RearBelt' + str(i),
      [
        [(x + q, y, u) for q in [-0.022, 0.022]]
        for y, u in [
          (1.016, z + 0.236),
          (1.109, z + 0.083),
          (1.106, z + 0.033),
          (0.909, z - 0.037),
          (0.738, z - 0.157),
          (0.682, z - 0.129 if not i % 2 else 1.052),
          (0.599, 1.046),
          (0.526, 0.973),
        ]
      ],
      m['trim'],
      p,
    )
  for s in [-1, 1]:
    tag = str(s)
    block(
      'BeltRail' + tag,
      (s * 0.755, 1.137, 0.281),
      (0.051, 0.364, 0.097),
      m['grain'],
      p,
      0.024,
      (0.122, 0, s * 0.266),
    )
    block('Slot' + tag, (s * 0.716, 1.214, 0.274), (0.031, 0.063, 0.076), m['graphite'], p, 0.014)
    sheet(
      'FrontBelt' + tag,
      [
        [(s * x, y, z + j) for j in [-0.022, 0.022]]
        for x, y, z in [
          (0.714, 1.222, 0.274),
          (0.686, 1.203, 0.277),
          (0.689, 0.862, 0.296),
          (0.671, 0.497, 0.305),
          (0.656, 0.329, 0.308),
        ]
      ],
      m['seal'],
      p,
      flip=s < 0,
    )
