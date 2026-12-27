"""Deep moulded frames. Light islands sit on a tilted reference plane."""

from arches import HANDS
from kit import rail
from surface import steps
from .ends import tunnel
from .skin import patch


def build(p, m, top):
  tunnel(p, m)
  for h, k in HANDS:

    def point(x, y, d):
      return (
        h * x,
        0.563 + 0.322 * (x - 0.583) + 0.65 * y + 0.63 * d,
        -2.122 + 0.492 * (x - 0.583) + 0.77 * y - 0.812 * d,
      )

    patch(
      'Case' + k,
      p,
      point,
      [(0.363, 0.029), (0.451, -0.073), (0.657, -0.071), (0.735, -0.046), (0.814, 0.085), (0.655, 0.069)],
      m['gasket'],
      (0, 0.7, -0.78),
      m['carbon'],
      0.008,
      0.15,
      0.019,
    )
    for j in range(3):
      x = 0.466 + 0.101 * j
      tag = k + str(j)
      patch(
        ('Head_' if j == 1 else 'Gem' + str(j)) + k,
        p,
        point,
        [(x, -0.042), (x + 0.073, -0.047), (x + 0.102, 0.04), (x + 0.025, 0.025)],
        m['head'],
        (0, 0.7, -0.78),
        m['lens'],
        0.009,
        0.322,
        0.028,
      )
      rail(
        'Shade' + tag, [point(x + 0.026, 0.01, 0.041), point(x + 0.079, 0.027, 0.041)], 0.006, m['foil'], p
      )
    rail(
      'Arc' + k,
      [point(x, y, 0.04) for x, y in [(0.395, 0.013), (0.466, 0.039), (0.649, 0.048), (0.776, 0.069)]],
      0.012,
      m['line'],
      p,
    )
    rail('Signal_F' + k, [point(0.715, -0.043, 0.028), point(0.769, 0.028, 0.028)], 0.009, m['signal'], p)

    # The air dam has a full-width entrance and two raised ducts.
    def mouth(x, y, d):
      return (h * x, y, -2.344 + 0.232 * (x / 0.886) ** 3 - d)

    front = (0, 0, -1)
    patch(
      'Entrance' + k,
      p,
      mouth,
      [
        (0, 0.117),
        (0, 0.359),
        (0.274, 0.347),
        (0.435, 0.427),
        (0.74, 0.431),
        (0.881, 0.335),
        (0.864, 0.156),
        (0.75, 0.103),
      ],
      m['gasket'],
      front,
      m['blade'],
      0.013,
      0.23,
      0.034,
    )
    patch(
      'Spat' + k,
      p,
      mouth,
      [(0.186, 0.342), (0.395, 0.402), (0.71, 0.392), (0.805, 0.33), (0.661, 0.299), (0.39, 0.303)],
      m['carbon'],
      front,
      m['alloy'],
      0.004,
      0.27,
      0.049,
    )
    for j in range(3):
      rail(
        'Reed' + k + str(j),
        [mouth(x, 0.167 + 0.046 * j, 0.06) for x in steps(13, 0.441, 0.775)],
        0.008,
        m['blade'],
        p,
      )
    rail(
      'Splitter' + k,
      [
        mouth(x, y, 0.045)
        for x, y in [
          (0.258, 0.125),
          (0.401, 0.306),
          (0.56, 0.34),
          (0.797, 0.318),
          (0.854, 0.181),
          (0.842, 0.123),
        ]
      ],
      0.023,
      m['carbon'],
      p,
    )

    def rear(x, y, d):
      return h * x, y, 2.302 - 0.142 * (x / 0.83) ** 4 + d

    patch(
      'Wake' + k,
      p,
      rear,
      [(0, 0.606), (0.752, 0.63), (0.852, 0.535), (0.834, 0.196), (0.689, 0.104), (0, 0.12)],
      m['gasket'],
      (0, 0, 1),
      m['trim'],
      0.006,
      0.131,
      0.021,
    )
    rail(
      'Bridge' + k,
      [
        rear(x, y, 0.038)
        for x, y in [
          (0, 0.612),
          (0.426, 0.606),
          (0.791, 0.592),
          (0.871, 0.548),
          (0.836, 0.343),
          (0.748, 0.237),
        ]
      ],
      0.017,
      m['coat'],
      p,
    )
    rail(
      'Brace' + k,
      [rear(x, y, 0.051) for x, y in [(0.116, 0.239), (0.246, 0.444), (0.33, 0.549), (0.788, 0.543)]],
      0.033,
      m['carbon'],
      p,
    )
    for i in range(3):
      x = 0.356 + 0.15 * i
      path = [rear(x + 0.123 * t, 0.553 - 0.026 * t + 0.008 * i, 0.069) for t in steps(11)]
      rail(('Brake_' if i == 1 else 'Tail' + str(i)) + k, path, 0.016, m['stop'], p)
    rail('Signal_R' + k, [rear(x, 0.479, 0.048) for x in steps(12, 0.599, 0.799)], 0.008, m['signal'], p)
    rail('Reflector' + k, [rear(x, 0.394, 0.038) for x in steps(7, 0.29, 0.422)], 0.011, m['reverse'], p)
