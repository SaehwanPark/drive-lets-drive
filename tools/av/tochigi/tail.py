"""Long tail. A low bridge over a smoked band, with the centre stop lamp in the foil."""

from kit import block, lathe, material, mount, rail, sheet
from profiles import blend, closed, glaze, mix, oval, samples, smooth

from .canopy import TAIL, hatch
from .skin import BACK, edge, port

TOP = 0.792
BASE = 0.623


def lip(s, u, y):
  x = abs(port(1, y, BACK)[0])
  z = 2.124 - 0.082 * (u**4.3) - 0.306 * (y - BASE) * (1 - u**2.91)
  return s * x * u * (1 - 0.021 * u**12 * smooth((y - BASE) / (TOP - BASE))), y, z


def trunk(s, u, t):
  # Split the boot from the sloping backlight on its actual curved edge.
  z = hatch(s * u, 1)[2]
  z1 = mix(z, BACK, t)
  w, h = edge(z1)
  x1 = s * u * (w + (0.689 - edge(TAIL - 0.08)[0]) * (1 - t))
  y1 = h + 0.023 * (1 - u**2)
  return x1, mix(y1, 0.803 + 0.089 * u**10, smooth((t - 0.652) / 0.353)), z1


def lid(waist, m):
  node = mount('Boot', parent=waist)
  for lab, s in [('L', -1), ('R', 1)]:
    rows = [[trunk(s, u, t) for u in samples(0, 1, 30)] for t in samples(0, 1, 28)]
    sheet('Hinged' + lab, rows, m['coat'], node, flip=s > 0)
    sheet(
      'Ridge' + lab,
      [[row[-1], (s * edge(row[-1][2])[0], edge(row[-1][2])[1], row[-1][2])] for row in rows[:-1]],
      m['coat'],
      node,
      flip=s > 0,
    )
    # The upper face of the rear lamp passes beneath the spoiler.
    profile = []
    for u in samples(0, 1, 38):
      a = trunk(s, u, 1)
      b = lip(s, u, TOP)
      profile.append([blend(a, b, t) for t in samples(0, 1, 6)])
    sheet('Cove' + lab, profile, m['coat'], node, flip=s < 0)
    rail(
      'TrunkLine' + lab, [trunk(s, 0.886, t) for t in samples(0, 1, 25)], 0.0033, m['gasket'], node
    )
    rail('HatchSeal' + lab, [hatch(s * u, 1) for u in samples(0, 1, 30)], 0.009, m['gasket'], node)


def arch(waist, m):
  node = mount('Hoop', parent=waist)

  def plane(x):
    a = abs(x) / 0.72
    return 0.984 - 0.029 * a * a, 2.118 - 0.051 * a**3

  profile = [
    (0.001, -0.012),
    (-0.006, -0.0125),
    (-0.029, -0.010),
    (-0.066, -0.005),
    (-0.127, -0.003),
    (-0.172, -0.009),
    (-0.19, -0.021),
    (-0.194, -0.029),
    (-0.18, -0.034),
    (-0.131, -0.039),
    (-0.083, -0.046),
    (-0.035, -0.048),
    (-0.003, -0.043),
    (0.002, -0.035),
  ]
  rows = []
  for x in samples(-0.726, 0.726, 56):
    h, f = plane(x)
    rows.append([(x, h + y, f + z) for z, y in profile])
  closed('Foil', rows, m['coat'], node)
  for lab, s in [('L', -1), ('R', 1)]:
    rows = []
    for t in samples(0, 1, 13):
      x = mix(0.784, 0.704, t)
      z = mix(2.023, 1.981, t)
      y = mix(0.776, 0.94, t)
      rows.append(
        [
          (s * (x + u * mix(0.035, 0.046, t)), y, z + v * mix(0.044, 0.088, t))
          for u, v in oval(28, 0.51)
        ]
      )
    closed('Tip' + lab, rows, m['coat'], node)
    cover = []
    for t in samples(0, 1, 14):
      x = mix(0.755, 0.717, t)
      y = mix(0.764, 0.943, t)
      z = mix(2.061, 2.075, t)
      cover.append(
        [(s * (x + u * mix(0.071, 0.035, t)), y, z + v * 0.016) for u, v in oval(22, 0.44)]
      )
    closed('Tower' + lab, cover, m['lacquer'], node)
    rail('SealTower' + lab, [r[11] for r in cover], 0.007, m['gasket'], node)
  for k, (mat, h, d, xmax) in enumerate(
    [('black', 0.015, 0.004, 0.506), ('stop', 0.0085, 0.009, 0.494)]
  ):
    rows = []
    for x in samples(-xmax, xmax, 42):
      y, z = plane(x)
      rows.append([(x, y - 0.029 + a * h, z + d + b * 0.005) for a, b in oval(12, 0.41)])
    closed(['StripSeal', 'HighStop'][k], rows, m[mat], node)


def lights(waist, m):
  node = mount('TailLenses', parent=waist)
  m['oxblood'] = material('Oxblood', 0x45121A, 0.394, 0.72)
  m['wine'] = glaze('SmokedRed', 0x531423, 0.648, 0.384, 0.862)
  m['mulberry'] = glaze('AmberTint', 0x391624, 0.836, 0.347, 0.67)
  for lab, s in [('L', -1), ('R', 1)]:

    def strip(label, x0, x1, lo, hi, d, mat, s=s, lab=lab):
      def q(u, y):
        x, h, z = lip(s, u, y)
        return x, h, z + d

      x, y, z = q((x0 + x1) / 2, (lo + hi) / 2)
      # Keep the source origin in the emitter, including on the left.
      p = mount(label + 'Base' + lab, (x, y, z), node)
      grid = [
        [(a - x, b - y, c - z) for a, b, c in [q(u, y0) for u in samples(x0, x1, 22)]]
        for y0 in samples(lo, hi, 9)
      ]
      return sheet(label + lab, grid, m[mat], p, flip=s < 0)

    strip('PlateBack', 0, 1, BASE, TOP, 0, 'oxblood')
    strip('Reverse_', 0.177, 0.312, BASE + 0.018, TOP - 0.014, 0.004, 'reverse')
    strip('Brake_', 0.337, 0.777, BASE + 0.019, TOP - 0.016, 0.006, 'stop')
    strip('Signal_R', 0.797, 0.986, BASE + 0.015, TOP - 0.019, 0.004, 'signal')
    strip('TailTint', 0.169, 0.792, BASE + 0.004, TOP - 0.005, 0.013, 'wine')
    strip('SideShade', 0.791, 0.995, BASE + 0.004, TOP - 0.005, 0.014, 'mulberry')
    for idx, (u, v) in enumerate([(0.18, 0.31), (0.34, 0.77), (0.795, 0.982)]):
      for j in range(10):
        y = 0.648 + j * 0.0146
        rail(
          f'LensFin{idx}_{j}_{lab}',
          [(x, h, z + 0.009) for x, h, z in [lip(s, t, y) for t in samples(u, v, 24)]],
          0.00094,
          m['lens'] if not idx else m['lacquer'],
          node,
          steps=6,
        )
    for k, u in enumerate([0.169, 0.32, 0.788, 0.996]):
      rail(
        'LensCut' + lab + str(k),
        [(x, y, z + 0.012) for x, y, z in [lip(s, u, y) for y in samples(BASE, TOP, 9)]],
        0.0039,
        m['gasket'] if k != 2 else m['lacquer'],
        node,
      )
    for k, y0 in enumerate([BASE, TOP]):
      rail(
        'LensEdge' + lab + str(k),
        [(x, y, z + 0.008) for x, y, z in [lip(s, u, y0) for u in samples(0, 1, 28)]],
        0.006,
        m['black'],
        node,
      )
    # Thin centre reflector between the reverse lamps.
    strip('Garnet', 0, 0.159, BASE + 0.011, TOP - 0.009, 0.01, 'wine')
    strip('SoftFocus', 0.174, 0.313, BASE + 0.011, TOP - 0.011, 0.015, 'wine')
    for j, u in enumerate(samples(0.353, 0.761, 27)):
      rail(
        'Grid' + lab + str(j),
        [(x, y, z + 0.007) for x, y, z in [lip(s, u, t) for t in samples(0.65, 0.763, 4)]],
        0.0015,
        m['run'],
        node,
        steps=5,
      )
    for j, u in enumerate(samples(0.342, 0.77, 4)):
      rail(
        'Cell' + lab + str(j),
        [(x, y, z + 0.009) for x, y, z in [lip(s, u, t) for t in samples(0.645, 0.768, 4)]],
        0.0025,
        m['lacquer'],
        node,
        steps=6,
      )
  for i, x in enumerate([-0.024, 0.024, 0]):
    block(
      'Monogram' + str(i),
      (x, 0.709, 2.122),
      (0.009, 0.061 if i == 2 else 0.052, 0.005),
      m['dark'],
      node,
      0.001,
      (0.178, 0, 0.758 if i == 2 else 0),
    )
  lathe(
    'Cylinder',
    [(0, 0.012), (0.004, 0.012), (0.005, 0.002), (-0.003, 0.002)],
    m['foil'],
    node,
    axis=2,
    center=(0.111, 0.711, 2.12),
    steps=24,
  )


def build(waist, m):
  lid(waist, m)
  arch(waist, m)
  lights(waist, m)
