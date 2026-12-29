"""Twin seats with high thighs, sewn bolsters and accordion door inserts."""

from math import cos, pi, sin

from kit import block, lathe, material, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .skin import belt, seam


def tuck(u, t):
  # A pulled stitch is deepest near a seam. Varying diagonal creases
  # relax towards the middle of each sewn panel.
  wave = sin(2 * pi * (u * 2.71 + t * 0.34)) + 0.48 * sin(2 * pi * (u * 5.9 - t * 0.58))
  return (0.00116 + 0.00267 * (abs(t) ** 3)) * wave


def seat(node, key, s, m):
  home = mount('Seat' + key, (s * 0.35, 0, 0), node)
  for k, d in enumerate([-1, 1]):
    block(
      f'Slide{key}{k}', (d * 0.155, 0.238, 0.055), (0.034, 0.058, 0.477), m['iron'], home, 0.009
    )
    block(
      f'Runner{key}{k}', (d * 0.155, 0.248, 0.098), (0.046, 0.037, 0.334), m['gasket'], home, 0.008
    )
  block('CushionShell' + key, (0, 0.281, 0.022), (0.43, 0.087, 0.443), m['soot'], home, 0.032)
  bottom = stations(
    [
      (-0.244, 0.341, 0.211),
      (-0.211, 0.37, 0.232),
      (-0.121, 0.365, 0.234),
      (0.014, 0.335, 0.229),
      (0.128, 0.328, 0.215),
      (0.238, 0.361, 0.189),
    ]
  )
  back = stations(
    [
      (0.286, 0.159, 0.172),
      (0.392, 0.148, 0.204),
      (0.50, 0.173, 0.209),
      (0.617, 0.209, 0.201),
      (0.72, 0.264, 0.217),
      (0.802, 0.301, 0.202),
      (0.848, 0.326, 0.156),
      (0.857, 0.34, 0.123),
    ]
  )

  # Refer each sewn run to the two inboard edges of the bolsters.
  def relief(a, b, n, base, profile, squab):
    for j in range(n):
      strip = []
      for t in samples(-1, 1, 18):
        h = mix(a, b, (j + 0.5 + 0.5 * t) / n)
        value, w = profile(h)
        row = []
        for u in samples(-1, 1, 56):
          r = w * (0.681 if squab else 0.607)
          d = 0.004 + 0.010 * (1 - t**6) + 0.005 * u * u + tuck(u, t)
          row.append((r * u, value + d, h) if squab else (r * u, h, value - d))
        strip.append(row)
      suffix = base + key + str(j)
      sheet(suffix, strip, m['hide'], home, flip=True)
      rail('Piping' + suffix, strip[0], 0.0023, m['welting'], home, steps=6)
    rows = []
    for h in samples(a, b, 22):
      v, w = profile(h)
      if squab:
        rows.append([(u * w, v - 0.047 + 0.044 * t, h) for u, t in oval(32, 0.401)])
      else:
        rows.append([(u * w, h, v + 0.051 + 0.048 * t) for u, t in oval(32, 0.394)])
    closed('Lining' + base + key, rows, m['seat'], home)

  relief(-0.239, 0.192, 3, 'Thigh', bottom, True)
  relief(0.331, 0.845, 4, 'Lumbar', back, False)
  for lab, sign in [('A', -1), ('B', 1)]:
    suffix = lab + key
    side = []
    for z in samples(-0.249, 0.239, 28):
      y, w = bottom(z)
      tip = smooth((z + 0.254) / 0.056) * smooth((0.265 - z) / 0.077)
      rows = [
        (
          sign * (w * 0.813 + u * (0.031 + 0.021 * tip)),
          y - 0.014 + 0.032 * tip + t * (0.026 + 0.032 * tip) + 0.024 * u * tip,
          z,
        )
        for u, t in oval(32, 0.718)
      ]
      side.append(rows)
    closed('SquabRoll' + suffix, side, m['hide'], home)
    rail('SquabCord' + suffix, [row[12] for row in side], 0.00164, m['line'], home, steps=6)
    side = []
    for h in samples(0.307, 0.844, 34):
      z, w = back(h)
      q = smooth((h - 0.304) / 0.118) * smooth((0.754 - h) / 0.141)
      top = smooth((h - 0.76) / 0.09)
      side.append(
        [
          (
            sign * (w * 0.765 + u * (0.056 + 0.012 * q - 0.024 * top)),
            h,
            z - 0.024 * q + t * (0.043 + 0.041 * q) - u * 0.028 * q,
          )
          for u, t in oval(36, 0.682)
        ]
      )
    closed('RibRoll' + suffix, side, m['hide'], home)
    for idx in [19, 24, 31]:
      rail(
        f'BackWelt{suffix}{idx}',
        [row[idx] for row in side],
        0.00139,
        m['line'] if idx == 24 else m['welting'],
        home,
        steps=6,
      )
    rail(
      'Pin' + suffix,
      [(sign * 0.068, 0.827, 0.367), (sign * 0.068, 0.919, 0.357)],
      0.0068,
      m['iron'],
      home,
    )
  head = []
  for x in samples(-1, 1, 28):
    r = 1 - 0.43 * x**12
    head.append(
      [
        (
          0.137 * x,
          0.967 + 0.093 * r * u - 0.007 * x**4,
          0.351 + 0.067 * r * t + 0.017 * u - 0.027 * x**2,
        )
        for u, t in oval(32, 0.637)
      ]
    )
  closed('HeadRestraint' + key, head, m['hide'], home)
  for i in (2, 26):
    rail('PadHem' + key + str(i), head[i] + [head[i][0]], 0.002, m['welting'], home)
  block(
    'Buckle' + key,
    (-s * 0.224, 0.39, 0.118),
    (0.035, 0.078, 0.056),
    m['black'],
    home,
    0.007,
    (-0.283, 0, 0),
  )
  block(
    'Tab' + key,
    (-s * 0.224, 0.427, 0.108),
    (0.027, 0.009, 0.041),
    m['lacquer'],
    home,
    0.003,
    (-0.283, 0, 0),
  )
  beltpath = [
    (s * 0.252, 0.24, 0.254),
    (s * 0.269, 0.473, 0.314),
    (s * 0.275, 0.807, 0.405),
    (s * 0.248, 0.932, 0.502),
    (s * 0.236, 0.756, 0.524),
  ]
  sheet(
    'Webbing' + key,
    [[(x, y, z - 0.023), (x - s * 0.004, y, z + 0.023)] for x, y, z in beltpath],
    m['liner'],
    home,
    flip=s < 0,
  )
  block(
    'UpperAnchor' + key, (s * 0.257, 0.894, 0.494), (0.054, 0.073, 0.063), m['seal'], home, 0.019
  )


def door(node, key, s, m):
  card = mount('Lining' + key, parent=node)
  rows = []
  for u in samples(0, 1, 43):
    row = []
    for t in samples(0, 1, 24):
      y = mix(0.25, 0.796, t)
      z = mix(seam(y, True) + 0.007, seam(y, False) - 0.011, u)
      x, upper, _ = belt(s, z)
      y = mix(0.253, upper - 0.009, t)
      row.append((s * (0.693 + 0.038 * smooth((t - 0.72) / 0.28) + 0.019 * (2 * u - 1) ** 4), y, z))
    rows.append(row)
  sheet('Pad' + key, rows, m['seat'], card, flip=s > 0)
  for i, edge in enumerate([rows[0], rows[-1], [r[0] for r in rows], [r[-1] for r in rows]]):
    sheet(
      f'Skirt{key}{i}',
      [[p, (s * (0.739 if i != 3 else abs(belt(s, p[2])[0])), p[1], p[2])] for p in edge],
      m['hide'],
      card,
      flip=(s > 0) == (i in (0, 3)),
    )
  block(
    'Triangle' + key,
    (s * 0.722, 0.762, -0.574),
    (0.053, 0.072, 0.181),
    m['seal'],
    card,
    0.018,
    (0, 0.12 * s, 0.18 * s),
  )
  # A fluted insert is divided into three vertical bays behind the grip.
  for i in range(3):
    gather = []
    for p in samples(0, 1, 17):
      z = -0.124 + 0.188 * (p + i)
      strip = []
      for v in samples(0, 1, 37):
        y = mix(0.449 + z * 0.028, 0.671 + z * 0.019, v)
        u = v + 0.054 * p
        ripple = sin(pi * (14 * u + 0.93 * p)) + 0.43 * cos(pi * (22 * v + 1.37 * p))
        x = 0.686 - 0.008 * sin(pi * p) - 0.0043 * ripple * (0.63 + 0.37 * cos(2 * pi * p))
        strip.append((s * x, y, z))
      gather.append(strip)
    sheet('Gather' + key + str(i), gather, m['hide'], card, flip=s > 0)
    rail('Gusset' + key + str(i), gather[0], 0.003, m['welting'], card, steps=7)
  block(
    'ElbowPad' + key,
    (s * 0.657, 0.468, 0.021),
    (0.098, 0.07, 0.787),
    m['hide'],
    card,
    0.031,
    (-0.016, 0, 0),
  )
  block(
    'SwitchRecess' + key, (s * 0.639, 0.498, -0.266), (0.059, 0.013, 0.159), m['black'], card, 0.005
  )
  for k in range(2 if s > 0 else 1):
    block(
      'Switch' + key + str(k),
      (s * 0.639, 0.507, -0.309 + k * 0.071),
      (0.033, 0.014, 0.055),
      m['trim'],
      card,
      0.005,
      (-0.071, 0, 0),
    )
  hand = [
    (s * x, y, z)
    for x, y, z in [
      (0.681, 0.623, -0.239),
      (0.651, 0.613, -0.223),
      (0.616, 0.586, -0.19),
      (0.617, 0.511, -0.138),
      (0.636, 0.481, -0.11),
    ]
  ]
  rail('Grab' + key, hand, 0.017, m['hide'], card, steps=16)
  rail('GrabThread' + key, [(x - s * 0.017, y, z) for x, y, z in hand], 0.0012, m['line'], card)
  block('Latch' + key, (s * 0.684, 0.615, -0.325), (0.031, 0.076, 0.178), m['black'], card, 0.015)
  rail(
    'Lever' + key,
    [(s * 0.663, 0.625, -0.379), (s * 0.656, 0.624, -0.311), (s * 0.668, 0.609, -0.268)],
    0.009,
    m['trim'],
    card,
  )
  for i, (w, x, mat) in enumerate([(0.087, 0.683, 'seal'), (0.076, 0.678, 'liner')]):
    lathe(
      'Bass' + key + str(i),
      [(s * d, r) for d, r in [(-0.01, 0.001), (-0.01, w), (0.006, w), (0.008, 0.001)]],
      m[mat],
      card,
      center=(s * x, 0.373, -0.465),
      steps=42,
    )
  for i in range(13):
    z = (i - 6) * 0.0106
    h = (0.071**2 - z**2) ** 0.5
    rail(
      f'Grille{key}{i}',
      [(s * 0.665, 0.375 - h, z - 0.465), (s * 0.665, 0.375 + h, z - 0.465)],
      0.0017,
      m['seat'],
      card,
      steps=6,
    )


def build(room, doors, m):
  m['welting'] = material('EdgeFold', 0x1C1D1E, 0.625)
  shell = mount('Tub', parent=room)
  block('Wool', (0, 0.195, -0.064), (1.402, 0.039, 1.311), m['liner'], shell, 0.017)
  for key, s in [('L', -1), ('R', 1)]:
    block('Well' + key, (s * 0.406, 0.223, -0.413), (0.427, 0.019, 0.515), m['soot'], shell, 0.009)
    block(
      'Rocker' + key, (s * 0.646, 0.243, -0.037), (0.107, 0.118, 1.03), m['black'], shell, 0.028
    )
    block('Strip' + key, (s * 0.643, 0.301, -0.047), (0.076, 0.004, 0.804), m['rim'], shell, 0.0015)
    block(
      'Toe' + key,
      (s * 0.349, 0.407, -0.721),
      (0.548, 0.424, 0.087),
      m['liner'],
      shell,
      0.018,
      (-0.254, 0, 0),
    )
    block('Cap' + key, (s * 0.651, 0.242, -0.111), (0.111, 0.098, 1.272), m['liner'], shell, 0.015)
    seat(room, key, s, m)
    door(doors[key], key, s, m)
