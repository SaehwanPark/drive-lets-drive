"""Upper projector, lower reflector, separate running lamps. B57 to B69."""

from math import cos, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .apron import face
from .boot import lens
from .flank import elevation


def lamp(sight, m, s, k):
  ring = oval(80)

  def oval_row(r, q):
    return [lens(s, u * r, v * r, q) for u, v in ring]

  def revolved(name, pattern, mat):
    sheet(name + k, [oval_row(r, q) for r, q in pattern], m[mat], sight, wrap=True, flip=s < 0)

  revolved(
    'Bucket',
    [
      (0.002, -0.127),
      (0.681, -0.122),
      (0.88, -0.091),
      (0.938, -0.052),
      (0.97, -0.012),
      (0.978, -0.003),
    ],
    'gloss',
  )
  revolved(
    'Band',
    [
      (0.861, -0.023),
      (0.882, -0.006),
      (0.906, -0.001),
      (0.93, 0.0001),
      (0.962, -0.001),
      (0.976, -0.008),
    ],
    'foil',
  )
  revolved(
    'Liner',
    [(0.445, -0.091), (0.624, -0.081), (0.824, -0.05), (0.85, -0.022), (0.891, -0.002)],
    'lens',
  )
  revolved(
    'Clear',
    [(0.002, 0.028), (0.28, 0.026), (0.51, 0.021), (0.697, 0.016), (0.891, 0.008), (0.982, 0.0001)],
    'clear',
  )
  # The dish follows the vehicle axis. Its frame stays inside a much
  # more sharply raked cover.
  projector = mount('Head_' + k, (s * 0.67, 0.696, -1.743), sight)

  def part(name, mat, points):
    lathe(name + k, points, m[mat], projector, axis=2, steps=64)

  part(
    'Drum',
    'gloss',
    [
      (0.062, 0.052),
      (0.031, 0.076),
      (-0.006, 0.073),
      (-0.02, 0.063),
      (-0.022, 0.035),
      (0.047, 0.027),
    ],
  )
  part(
    'ChromeRing',
    'mill',
    [
      (0.002, 0.074),
      (-0.013, 0.072),
      (-0.021, 0.064),
      (-0.02, 0.057),
      (-0.018, 0.054),
      (-0.013, 0.041),
      (0.002, 0.047),
    ],
  )
  part(
    'Bore',
    'black',
    [(-0.016, 0.057), (-0.018, 0.052), (-0.018, 0.046), (-0.008, 0.042), (0.004, 0.052)],
  )
  part(
    'Retainer',
    'foil',
    [(-0.013, 0.044), (-0.016, 0.042), (-0.017, 0.04), (-0.014, 0.039), (-0.01, 0.037)],
  )
  part(
    'Violet',
    'projector',
    [(-0.014, 0.041), (-0.027, 0.038), (-0.036, 0.001), (-0.031, 0.001), (-0.018, 0.036)],
  )
  part(
    'GlassCore',
    'head',
    [
      (-0.013, 0.039),
      (-0.021, 0.035),
      (-0.027, 0.024),
      (-0.03, 0.012),
      (-0.031, 0.001),
      (-0.002, 0.001),
      (-0.005, 0.036),
    ],
  )
  for i in range(3):
    a = tau * i / 3
    block(
      f'Lock{i}' + k,
      (0.061 * sin(a), 0.061 * cos(a), -0.022),
      (0.014, 0.014, 0.009),
      m['jacket'],
      projector,
      0.002,
      angles=(0, 0, -a),
    )

  def ellipse(a, b, d):
    return (
      s * (0.678 + 0.076 * a),
      0.609 + 0.029 * b - 0.009 * a * a,
      -1.837 + 0.019 * a + d + 0.006 * b,
    )

  rows = []
  for i, r in enumerate((0.003, 0.39, 0.77, 0.94, 1)):
    rows.append(
      [
        ellipse(r * u, r * v, 0.026 * (1 - r * r) + 0.002 * (n % 2))
        for n, (u, v) in enumerate(oval(56, 0.736))
      ]
    )
  sheet('LowerCone' + k, rows, m['foil'], sight, wrap=True, flip=s < 0)
  rail('Inset' + k, rows[-1] + [rows[-1][0]], 0.0048, m['jacket'], sight)
  block(
    'Halogen' + k, (s * 0.677, 0.609, -1.829), (0.031, 0.015, 0.023), m['reflector'], sight, 0.006
  )
  rail(
    'Brow' + k,
    [ellipse(u, 1.24 - 0.3 * u * u, 0.004) for u in samples(-1.16, 1.16, 20)],
    0.007,
    m['foil'],
    sight,
  )
  # Washer beneath the lower inner edge.
  x, y, z = lens(s, -0.36, -1.034, -0.001)
  block(
    'Washer' + k, (x, y, z), (0.025, 0.017, 0.022), m['foil'], sight, 0.007, angles=(0.52, 0, 0)
  )


def clear_strip(p, m, s, k):
  # Upper edge runs outwards over the intake. The tip folds down.
  heights = stations(
    [
      (0, 0.428, 0.431),
      (0.12, 0.429, 0.455),
      (0.33, 0.43, 0.471),
      (0.62, 0.431, 0.482),
      (0.811, 0.416, 0.483),
      (0.926, 0.412, 0.48),
      (1, 0.408, 0.425),
    ]
  )

  def point(t, v, d):
    a, b = heights(t)
    x, y, z = face(s * (0.534 + 0.381 * t), mix(a, b, v))
    return x + s * t * d * 0.66, y, z - d

  shape = oval(18, 0.36)

  def frame(tag, low, high, inset, outer, start, finish, mat):
    skin = []
    for t in samples(start, finish, 32):
      skin.append(
        [
          point(t, mix(low, high, 0.5 + 0.5 * b), mix(inset, outer, 0.5 + 0.5 * a))
          for a, b in shape
        ]
      )
    closed(tag + k, skin, m[mat], p)

  frame('LightCase', 0, 1, -0.012, 0.007, 0, 1, 'gasket')
  frame('Carrier', 0.09, 0.91, 0.005, 0.011, 0.053, 0.991, 'lens')
  frame('DayArc', 0.121, 0.589, 0.01, 0.015, 0.058, 0.937, 'reverse')
  place = point(0.61, 0.62, 0.013)
  anchor = mount('Signal_F' + k, place, p)
  for n in range(15):
    a = 0.142 + n * 0.055
    rows = []
    for u in samples(a, a + 0.043, 4):
      line = []
      for v, w in oval(10, 0.46):
        line.append(
          tuple(
            x - y
            for x, y in zip(point(u, 0.719 + 0.106 * v, 0.012 + 0.0021 * w), place, strict=True)
          )
        )
      rows.append(line)
    closed(f'Facet{n}' + k, rows, m['signal'], anchor)
  frame('StripGlass', 0.058, 0.959, 0.008, 0.018, 0.045, 0.995, 'filter')
  # The clear US position light follows the arch return.
  panels = []
  for u in samples(0, 1, 16):
    z = -1.808 + 0.161 * u
    a = 0.563 - 0.038 * smooth(u * 2.51)
    pnl = []
    for b, c in shape:
      x, y, _ = elevation(s, z, mix(a, 0.57, 0.5 + 0.5 * b))
      pnl.append((x + s * (0.001 + 0.003 * c), y, z))
    panels.append(pnl)
  closed('Wedge' + k, panels, m['lens'], p)
  rail('SideGuide' + k, [r[1] for r in panels], 0.0028, m['reverse'], p)
