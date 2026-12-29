"""Three independent skins per side, clipped against the stamped wheel returns."""

from math import cos, hypot, pi, sin, sqrt

from kit import block, mesh, mount, rail, sheet

from .sections import (
  CUT,
  DECK,
  FRONT,
  REAR,
  SHUT,
  SIDES,
  curve,
  loop,
  section,
  softened,
  steps,
)

ARCH = 0.358
HUB = 0.304
START = -1.972
END = 1.987


def sill(z):
  return 0.172 + 0.011 * z + 0.013 * curve((-z - 1.55) / 0.32) + 0.092 * curve((z - 1.55) / 0.167)


def waist(z):
  return 0.527 + 0.024 * z - 0.019 * curve((-1.53 - z) / 0.36)


def cant(z):
  return section(
    z,
    [
      (START, 0.648),
      (-1.78, 0.677),
      (-1.56, 0.713),
      (-1.35, 0.739),
      (-1.1, 0.766),
      (-0.91, 0.789),
      (CUT, 0.812),
      (0.412, 0.837),
      (1.192, 0.858),
      (DECK, 0.869),
      (1.963, 0.77),
      (END, 0.707),
    ],
  )


def shoulder(z):
  return section(
    z,
    [
      (START, 0.705),
      (-1.87, 0.724),
      (-1.52, 0.75),
      (-1.21, 0.76),
      (-0.74, 0.756),
      (0.6, 0.762),
      (1.1, 0.769),
      (1.46, 0.768),
      (1.85, 0.747),
      (END, 0.718),
    ],
  )


def section_x(y, z):
  h = cant(z)
  body = shoulder(z)
  arc = hypot(abs(z) - 1.2, max(y - HUB, 0))
  # Crown, shallow hollow above the rail and the dark lower return.
  r = waist(z)
  width = section(
    y,
    [
      (0.14, -0.049),
      (0.163, -0.024),
      (0.19, -0.012),
      (r - 0.079, 0.014),
      (r - 0.053, 0.019),
      (r + 0.041, 0.022),
      (r + 0.057, 0.02),
      (r + 0.077, 0.015),
      (h - 0.046, 0.006),
      (h - 0.018, 0.003),
      (h, -0.009),
    ],
  )
  swage = 0.006 * curve((r + 0.084 - y) / 0.027) * (1 - curve((r + 0.057 - y) / 0.012))
  peak = 0.805 if z < 0 else 0.8125
  form = body + width + swage
  pull = curve((0.481 - arc) / 0.108)
  return form + (peak - 0.013 - form) * pull


def lip(z):
  d = abs(abs(z) - 1.2)
  if d >= ARCH:
    return sill(z)
  return HUB + sqrt(max(0, ARCH * ARCH - d * d))


def skin(tag, side, a, b, base, m):
  # Add exact samples at the tangent where a cut turns vertically. The
  # long door is a single compound outer pressing under its own hinge.
  zlist = steps(64, a, b)
  if b < CUT or a > SHUT:
    c = FRONT if b < 0 else REAR
    zlist += [c - ARCH - 0.0002, c + ARCH + 0.0002] + [
      c + ARCH * cos(t) for t in steps(62, 0.004, pi - 0.004)
    ]
  zlist = sorted({round(z, 8) for z in zlist if a <= z <= b})

  def strip(key, mat, points):
    verts = []
    faces = []
    prev = None
    for z in zlist:
      lower = lip(z)
      idx = []
      last = None
      for h, d in points(z):
        clipped = max(lower, h)
        if last is not None and last >= clipped - 0.000001:
          idx.append(idx[-1])
          continue
        idx.append(len(verts))
        verts.append((side * (section_x(clipped, z) + d), clipped, z))
        last = clipped
      if prev is not None:
        for i in range(1, len(idx)):
          corners = tuple(dict.fromkeys([prev[i - 1], prev[i], idx[i], idx[i - 1]]))
          if len(corners) >= 3:
            faces.append(corners if side == 1 else corners[::-1])
      prev = idx
    return mesh(key + tag, verts, faces, m[mat], base, smooth=True)

  strip(
    'Rocker',
    'lower',
    lambda z: [
      (sill(z), 0),
      (0.189 + 0.008 * z, 0),
      (0.222 + 0.01 * z, 0),
      (0.319 + 0.015 * z, 0),
      (waist(z) - 0.108, 0),
      (waist(z) - 0.074, 0),
    ],
  )
  strip(
    'Pinstripe',
    'coat',
    lambda z: [
      (waist(z) - 0.074, 0),
      (waist(z) - 0.07, 0.001),
      (waist(z) - 0.03, 0.001),
      (waist(z) - 0.025, 0),
    ],
  )
  strip(
    'Moulding',
    'belt',
    lambda z: [
      (waist(z) + h, d)
      for h, d in [
        (-0.025, -0.001),
        (-0.023, 0.005),
        (-0.018, 0.0096),
        (-0.014, 0.011),
        (0.016, 0.011),
        (0.02, 0.009),
        (0.024, 0.004),
        (0.025, 0),
      ]
    ],
  )

  def crown(z):
    h = waist(z)
    return [
      (h + 0.025, 0),
      (h + 0.048, 0),
      (h + 0.057, 0),
      (h + 0.061, 0),
      (h + 0.08, 0),
    ] + [(h + 0.08 + (cant(z) - h - 0.08) * t, 0) for t in steps(9)[1:]]

  strip('Press', 'coat', crown)


def well(s, label, c, m, base):
  # The bevel rolls into the opening. A second dark shell inside the
  # return contains the turned front wheel, above and below the axle.
  peak = 0.805 if c < 0 else 0.8125

  def arc(x, r):
    lead = 0.187 if c < 0 else 0.173
    end = 0.16 if c < 0 else 0.239 + 0.051 * curve((0.79 - x) / 0.2)
    return (
      [(x * s, lead, c - r), (x * s, HUB, c - r)]
      + [(x * s, HUB + r * sin(t), c - r * cos(t)) for t in steps(64, 0, pi)[1:]]
      + [(x * s, end, c + r)]
    )

  dark = m['liner']
  dark.use_backface_culling = False
  outside = m['brow']
  outside.use_backface_culling = False
  rows = [
    arc(peak + x, ARCH + r)
    for x, r in [
      (-0.038, 0.004),
      (-0.013, -0.003),
      (-0.004, -0.002),
      (-0.001, 0),
      (0, 0.009),
      (-0.002, 0.029),
      (-0.005, 0.035),
      (-0.011, 0.04),
      (-0.025, 0.043),
    ]
  ]
  sheet('Eyebrow' + label, rows, outside, base, flip=s < 0)
  wall = 0.371 if c < 0 else 0.505
  sheet(
    'Well' + label,
    [arc(peak - 0.026, 0.362), arc(0.66, 0.374), arc(wall, 0.374)],
    dark,
    base,
  )
  wallline = arc(wall, 0.374)
  mesh('Standoff' + label, wallline, [tuple(range(len(wallline)))], dark, base)


def hinge(s, side, m, fixed):
  p = (s * 0.749, 0.476, CUT + 0.029)
  pivot = mount('DoorHinge' + side, p, fixed)
  door = mount('Door' + side, tuple(-v for v in p), pivot)
  skin('Door' + side, s, CUT + 0.002, SHUT - 0.002, door, m)
  z = SHUT - 0.14
  h = cant(z) - 0.082
  x = section_x(h, z)
  block('Thumb' + side, (s * x, h, z), (0.018, 0.046, 0.178), m['gasket'], door, 0.008)
  block(
    'Handle' + side,
    (s * (x + 0.009), h + 0.005, z),
    (0.017, 0.026, 0.155),
    m['cover'],
    door,
    0.006,
  )
  block(
    'UnderPull' + side,
    (s * (x + 0.013), h - 0.006, z),
    (0.011, 0.006, 0.143),
    m['reveal'],
    door,
    0.002,
  )
  mount('PullPoint' + side, (s * (x + 0.022), h, z), door)
  from kit import lathe

  lathe(
    'Tumbler' + side,
    [
      (-0.006, 0.002),
      (-0.006, 0.013),
      (0.001, 0.013),
      (0.004, 0.010),
      (0.004, 0.002),
    ],
    m['raw'],
    door,
    center=(s * (x + 0.002), h - 0.046, z + 0.064),
    steps=28,
  )
  block(
    'Keyslot' + side,
    (s * (x + 0.006), h - 0.046, z + 0.064),
    (0.002, 0.002, 0.012),
    m['cove'],
    door,
    0.0005,
  )
  for n, u in enumerate((CUT, SHUT)):
    a = sill(u)
    outline = [(s * (section_x(y, u) - 0.002), y, u) for y in steps(31, a, cant(u))]
    rail('Gap' + str(n) + side, outline, 0.0036, m['gasket'], fixed)
    rows = [
      outline,
      [(s * 0.692, y, z) for _, y, z in outline],
      [(s * 0.65, y, z + (0.024 if n else -0.024)) for _, y, z in outline],
    ]
    sheet('Jamb' + str(n) + side, rows, m['coat'], fixed, flip=(n == 0) == (s == 1))
  block(
    'Scuff' + side,
    (s * 0.699, 0.175, -0.025),
    (0.10, 0.057, 1.46),
    m['seal'],
    fixed,
    0.014,
  )
  block(
    'Threshold' + side,
    (s * 0.70, 0.21, -0.025),
    (0.069, 0.014, 1.324),
    m['brow'],
    fixed,
    0.005,
  )
  return door


def flanks(fixed, m):
  doors = {}
  for s, side in SIDES:
    skin('Wing' + side, s, START, CUT - 0.002, fixed, m)
    skin('Quarter' + side, s, SHUT + 0.002, END, fixed, m)
    well(s, 'F' + side, FRONT, m, fixed)
    well(s, 'R' + side, REAR, m, fixed)
    doors[side] = hinge(s, side, m, fixed)
    # Compact mud flaps only at the trailing side of the rear wheels.
    from .sections import outline

    outline(
      'Flap' + side,
      [
        (s * x, y, 1.609 - 0.18 * y)
        for x, y in [
          (0.59, 0.285),
          (0.793, 0.284),
          (0.791, 0.151),
          (0.774, 0.145),
          (0.627, 0.151),
          (0.597, 0.168),
        ]
      ],
      (0, 0, 0.014),
      m['brow'],
      fixed,
      0.005,
    )
    block(
      'FlapLip' + side,
      (s * 0.71, 0.163, 1.596),
      (0.145, 0.007, 0.005),
      m['trim'],
      fixed,
      0.002,
    )
  filler = softened([(0.688, 1.579), (0.789, 1.579), (0.789, 1.729), (0.688, 1.729)], 0.014)
  loop('Filler', [(section_x(y, z), y, z) for y, z in filler], 0.0021, m['cove'], fixed)
  return doors
