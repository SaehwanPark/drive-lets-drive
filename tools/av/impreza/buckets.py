"""Two high-back seats with a floating cushion hem and open shoulder slot."""

from math import pi, sin

from kit import block, mount, rail

from .metal import SIDES, press, roll, steps


def bolster(name, parent, mat, sections):
  # Each slice is a different footprint in plan, measured from the seat rails.
  press(
    name,
    [[(x + u, y, z + v) for u, v in roll(w, d, min(w, d) * 0.392)] for y, x, z, w, d in sections],
    mat,
    parent,
  )


def front(room, m):
  group = mount('FrontSeats', parent=room)
  for k, side in SIDES:
    node = mount('Bucket' + side, (k * 0.335, 0, 0), group)
    bolster(
      'Squab' + side,
      node,
      m['weave'],
      [
        (0.297, 0, 0.071, 0.414, 0.429),
        (0.376, 0, 0.066, 0.50, 0.493),
        (0.414, 0, 0.045, 0.522, 0.516),
        (0.458, 0, 0.028, 0.482, 0.483),
        (0.472, 0, 0.005, 0.414, 0.417),
      ],
    )
    bolster(
      'Pan' + side,
      node,
      m['anthracite'],
      [
        (0.442, 0, 0.02, 0.277, 0.44),
        (0.468, 0, 0.028, 0.346, 0.488),
        (0.486, 0, 0.03, 0.309, 0.462),
        (0.492, 0, 0.022, 0.25, 0.405),
      ],
    )
    bolster(
      'Back' + side,
      node,
      m['weave'],
      [
        (0.428, 0, 0.254, 0.435, 0.167),
        (0.588, 0, 0.274, 0.42, 0.171),
        (0.816, 0, 0.313, 0.42, 0.15),
        (0.981, 0, 0.36, 0.409, 0.139),
        (1.054, 0, 0.379, 0.324, 0.125),
        (1.083, 0, 0.383, 0.235, 0.105),
      ],
    )
    bolster(
      'Back insert' + side,
      node,
      m['anthracite'],
      [
        (0.515, 0, 0.188, 0.261, 0.063),
        (0.57, 0, 0.191, 0.301, 0.081),
        (0.737, 0, 0.235, 0.311, 0.093),
        (0.892, 0, 0.263, 0.242, 0.081),
        (1.02, 0, 0.297, 0.196, 0.073),
        (1.06, 0, 0.315, 0.114, 0.068),
      ],
    )
    # The catalogue shows red ears at shoulder level, charcoal around the slot.
    bolster(
      'Headpad' + side,
      node,
      m['crush'],
      [
        (1.142, 0, 0.387, 0.112, 0.059),
        (1.125, 0, 0.408, 0.257, 0.084),
        (1.15, 0, 0.41, 0.303, 0.137),
        (1.216, 0, 0.426, 0.298, 0.148),
        (1.252, 0, 0.435, 0.237, 0.125),
        (1.257, 0, 0.441, 0.197, 0.095),
      ],
    )
    bolster(
      'Red crown' + side,
      node,
      m['red'],
      [
        (1.209, 0, 0.428, 0.306, 0.115),
        (1.247, 0, 0.431, 0.301, 0.147),
        (1.276, 0, 0.437, 0.249, 0.127),
        (1.28, 0, 0.443, 0.16, 0.078),
      ],
    )
    for s, suffix in SIDES:
      key = side + suffix
      block(
        'Seat track' + key, (s * 0.18, 0.289, 0.083), (0.042, 0.057, 0.535), m['iron'], node, 0.01
      )
      bolster(
        'Leg roll' + key,
        node,
        m['weave'],
        [
          (0.381, s * 0.192, 0.014, 0.11, 0.403),
          (0.45, s * 0.201, 0.037, 0.144, 0.482),
          (0.525, s * 0.204, 0.012, 0.137, 0.409),
          (0.574, s * 0.219, 0.056, 0.073, 0.237),
        ],
      )
      bolster(
        'Knee' + key,
        node,
        m['red'],
        [
          (0.451, s * 0.261, 0.023, 0.027, 0.256),
          (0.488, s * 0.260, 0.014, 0.061, 0.398),
          (0.543, s * 0.243, 0.008, 0.083, 0.385),
          (0.576, s * 0.221, 0.019, 0.065, 0.318),
          (0.58, s * 0.209, 0.027, 0.037, 0.198),
        ],
      )
      bolster(
        'Side pad' + key,
        node,
        m['weave'],
        [
          (0.485, s * 0.183, 0.221, 0.083, 0.124),
          (0.597, s * 0.194, 0.189, 0.132, 0.242),
          (0.79, s * 0.197, 0.231, 0.117, 0.254),
          (0.948, s * 0.197, 0.294, 0.126, 0.218),
          (1.021, s * 0.176, 0.324, 0.128, 0.174),
          (1.169, s * 0.132, 0.409, 0.072, 0.133),
          (1.22, s * 0.113, 0.421, 0.061, 0.121),
        ],
      )
      bolster(
        'Ear' + key,
        node,
        m['red'],
        [
          (0.866, s * 0.236, 0.252, 0.035, 0.098),
          (0.916, s * 0.236, 0.254, 0.071, 0.171),
          (0.977, s * 0.241, 0.287, 0.102, 0.232),
          (1.019, s * 0.216, 0.314, 0.124, 0.217),
          (1.124, s * 0.161, 0.376, 0.079, 0.159),
          (1.217, s * 0.147, 0.425, 0.055, 0.142),
          (1.251, s * 0.121, 0.435, 0.052, 0.112),
        ],
      )
      rail(
        'Edge piping' + key,
        [
          (s * x, y, z)
          for x, y, z in [
            (0.242, 0.873, 0.217),
            (0.222, 0.925, 0.165),
            (0.209, 0.975, 0.177),
            (0.197, 1.018, 0.206),
            (0.147, 1.122, 0.296),
            (0.131, 1.214, 0.352),
          ]
        ],
        0.0018,
        m['thread'],
        node,
      )
    block(
      'Tongue' + side,
      (-k * 0.243, 0.526, 0.212),
      (0.034, 0.087, 0.063),
      m['cord'],
      node,
      0.009,
      (-0.199, 0, 0),
    )
    block(
      'Release key' + side,
      (-k * 0.24, 0.57, 0.205),
      (0.026, 0.022, 0.043),
      m['buckle'],
      node,
      0.007,
      (-0.199, 0, 0),
    )


def rear(room, m):
  node = mount('RearSeat', parent=room)
  block('Rear squab', (0, 0.419, 0.835), (1.215, 0.171, 0.449), m['weave'], node, 0.067)
  block('Rear back', (0, 0.778, 1.098), (1.216, 0.66, 0.15), m['weave'], node, 0.066, (0.219, 0, 0))
  for s, key in SIDES:
    x = s * 0.34
    block(
      'Rear tilt' + key,
      (x, 0.751, 1.045),
      (0.39, 0.532, 0.094),
      m['anthracite'],
      node,
      0.041,
      (0.219, 0, 0),
    )
    block(
      'Rear cushion' + key, (x, 0.499, 0.811), (0.349, 0.061, 0.391), m['anthracite'], node, 0.029
    )
    block(
      'Rear head' + key,
      (x, 1.103, 1.175),
      (0.271, 0.173, 0.112),
      m['weave'],
      node,
      0.049,
      (0.123, 0, 0),
    )
    for j in range(3):
      rail(
        'Stitch' + key + str(j),
        [
          (x + 0.15 * u, 0.618 + 0.153 * j + 0.015 * sin(pi * u), 0.971 + 0.034 * j)
          for u in steps(-1, 1, 12)
        ],
        0.0013,
        m['weave'],
        node,
        steps=6,
      )
