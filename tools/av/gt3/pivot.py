"""Form the moving part with a spanwise cambered extrusion and coaxial bearings."""

from kit import mount, lathe, rail, block
from arches import HANDS, fin
from surface import steps


def hinge(p, m):
  axis = mount('FlapPivot', (0, 1.321, 2.061), p)
  axis['openRadians'] = -0.496
  fin(
    'UpperPlane',
    0,
    1.785,
    [
      (-0.008, -0.013),
      (0.005, -0.015),
      (0.016, 0.011),
      (0.068, 0.21),
      (0.053, 0.215),
      (0.021, 0.117),
      (-0.009, 0.039),
    ],
    m['carbon'],
    axis,
    0.004,
  )
  for h, k in HANDS:
    lathe(
      'Bearing' + k,
      [(h * 0.882, 0.006), (h * 0.882, 0.016), (h * 0.936, 0.016), (h * 0.936, 0.006)],
      m['rim'],
      axis,
      axis=0,
    )
    rail('Link' + k, [(h * 0.395, 1.286, 2.031), (h * 0.395, 1.316, 2.061)], 0.009, m['dark'], p)


def build(p, m, panel, at):
  def rear(x, y, d):
    return x, y, 2.266 - 0.214 * (x / 0.787) ** 4 + d

  block('Registration', (0, 0.497, 2.268), (0.444, 0.117, 0.019), m['disc'], p, 0.006)
  rail('Tray', [rear(x, 0.24, -0.042) for x in steps(64, -0.746, 0.746)], 0.057, m['gasket'], p)
  for h, k in HANDS:

    def lamps(x, y, d):
      return h * x, y + 0.018 * x, 2.217 - 0.205 * (x / 0.77) ** 4 + d

    for n, y, d, r, a, b, mat in [
      ('Housing', 0.757, -0.012, 0.046, 0.001, 0.766, 'gloss'),
      ('Brake_', 0.767, 0.029, 0.015, 0.001, 0.78, 'stop'),
      ('Signal_R', 0.732, 0.032, 0.008, 0.565, 0.736, 'signal'),
      ('Reflection', 0.441, 0.009, 0.009, 0.517, 0.713, 'run'),
    ]:
      rail(
        n + k,
        [(rear(h * x, y, d) if n == 'Reflection' else lamps(x, y, d)) for x in steps(48, a, b)],
        r,
        m[mat],
        p,
      )
    for j in range(6):
      rail(
        'Gutter' + k + str(j),
        [(h * (0.087 + j * 0.054), 0.897, 1.832), (h * (0.087 + j * 0.054), 0.851, 2.086)],
        0.013,
        m['carbon'],
        p,
      )
    rail('High' + k, [(0.026 * h, 0.855, 2.103), (0.026 * h, 0.928, 1.838)], 0.014, m['stop'], p)
    rail(
      'Ducktail' + k,
      [(x * h, 0.851 + 0.022 * x, 2.129 - 0.336 * x**4) for x in steps(42, 0, 0.717)],
      0.02,
      m['carbon'],
      p,
    )
    lathe(
      'Exit' + k,
      [(2.227, 0.053), (2.279, 0.052), (2.285, 0.061), (2.196, 0.065)],
      m['rim'],
      p,
      axis=2,
      center=(h * 0.075, 0.221, 0),
    )
    lathe(
      'Inside' + k,
      [(2.19, 0.002), (2.272, 0.001), (2.273, 0.053), (2.203, 0.053)],
      m['gasket'],
      p,
      axis=2,
      center=(h * 0.075, 0.221, 0),
    )
    for j in range(5):
      fin(
        f'Diffuser{k}{j}',
        h * (0.181 + j * 0.123),
        0.017,
        [(0.172, 1.818), (0.317, 2.274), (0.109, 2.277), (0.079, 1.927)],
        m['carbon'],
        p,
      )
    fin(
      'Corner' + k,
      h * 0.917,
      0.062,
      [(0.098, 0.798), (0.134, 0.569), (0.681, 0.695), (0.58, 0.762)],
      m['carbon'],
      p,
    )
    fin(
      'Skeg' + k,
      h * 0.887,
      0.055,
      [(0.119, 1.713), (0.164, 2.038), (0.248, 2.051), (0.642, 1.717)],
      m['carbon'],
      p,
    )
