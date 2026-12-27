"""Build out from paired lamp shelves and the rear pneumatic brake."""

from arches import fin, HANDS
from surface import steps, well, curve
from kit import rail, block, lathe, mesh
from math import tau, cos, sin


def sweep(name, rings, mat, p):
  n = len(rings[0])
  m = n * (len(rings) - 1)
  faces = [tuple(range(n)), tuple(range(m, m + n))]
  for j in range(0, m, n):
    for i in range(n):
      v = j + (i + 1) % n
      faces.append((j + i, v, v + n, j + i + n))
  mesh(name, [v for row in rings for v in row], faces, mat, p, smooth=True, closed=True)


def study(p, m):
  section = curve(
    [
      (-2.354, 0.39, 0.438, 0.581),
      (-2.155, 0.492, 0.567, 0.788),
      (-1.967, 0.56, 0.677, 0.945),
      (-1.6, 0.59, 0.779, 0.985),
      (-1.291, 0.627, 0.83, 1.005),
      (-0.627, 0.704, 0.739, 0.951),
      (0.217, 0.724, 0.732, 0.922),
      (0.9, 0.812, 0.829, 0.944),
      (1.376, 0.839, 0.895, 1.004),
      (1.935, 0.759, 0.791, 0.962),
      (2.301, 0.623, 0.647, 0.876),
    ]
  )

  def ring(z):
    deck, y, w = section(z)
    a = well(z, (-1.31, 1.41), 0.412, 0.138, 0.348)
    row = [
      (0.042, deck),
      (0.517 * w, deck - 0.021),
      (0.672 * w, y - 0.033),
      (0.834 * w, y),
      (0.955 * w, y - 0.014),
      (w, y - 0.034),
      (w - 0.012, a),
      (0.568 * w, a),
      (0.436 * w, 0.134),
      (0.079, 0.113),
    ]
    return [(s * x, h, z) for s in [1, -1] for x, h in (row if s > 0 else row[::-1])]

  sweep('Fenders', [ring(z) for z in steps(198, -2.354, 2.301)], m['coat'], p)
  roof = curve(
    [
      (-1.019, 0.567, 0.057, 0.228),
      (-0.6, 0.718, 0.169, 0.613),
      (-0.116, 0.885, 0.237, 0.711),
      (0.289, 0.927, 0.248, 0.687),
      (0.714, 0.894, 0.195, 0.649),
      (1.695, 0.742, 0.071, 0.327),
    ]
  )

  def cross(z):
    y, r, w = roof(z)
    return [(w * cos(t), y + r * sin(t), z) for t in steps(40, 0, tau)[:-1]]

  sweep('Pearl', [cross(z) for z in steps(73, -1.019, 1.695)], m['glass'], p)
  fin(
    'Airbox',
    0,
    0.302,
    [(1.125, 0.014), (1.253, 0.006), (1.214, 0.607), (0.8, 1.497), (0.781, 0.994)],
    m['carbon'],
    p,
    0.032,
  )
  fin(
    'Keel', 0, 0.042, [(0.741, 1.971), (1.11, 1.955), (1.226, 0.513), (0.84, 0.587)], m['blade'], p, 0.012
  )
  fin('Bridge', 0, 1.882, [(0.911, 1.972), (0.931, 1.968), (0.976, 2.241), (0.956, 2.284)], m['coat'], p)
  fin('Flaperon', 0, 1.15, [(0.978, 2.243), (0.996, 2.252), (1.04, 2.372), (1.019, 2.376)], m['coat'], p)
  for s, k in HANDS:
    block('Link' + k, (s * 0.401, 0.801, 2.106), (0.036, 0.288, 0.11), m['dark'], p, 0.012)
    block(
      'Pocket' + k,
      (s * 0.605, 0.545, -2.204),
      (0.47, 0.129, 0.14),
      m['gloss'],
      p,
      0.048,
      (0.31, -0.408 * s, 0.212 * s),
    )
    for j in range(3):
      block(
        ('Head_' if not j else 'Projector' + str(j)) + k,
        (s * (0.463 + 0.11 * j), 0.515 + j * 0.025, -2.334 + 0.054 * j),
        (0.091, 0.054, 0.039),
        m['head'],
        p,
        0.011,
        (0.341, -0.39 * s, 0.17 * s),
      )
      block(
        ('Brake_' if not j else 'Marker' + str(j)) + k,
        (s * (0.478 + 0.129 * j), 0.582 + j * 0.012, 2.322),
        (0.112, 0.032, 0.033),
        m['stop' if not j else 'run'],
        p,
        0.009,
        (0, 0, 0.104 * s),
      )
    block('Signal_F' + k, (s * 0.794, 0.594, -2.119), (0.094, 0.024, 0.073), m['signal'], p, 0.008)
    block('Signal_R' + k, (s * 0.848, 0.621, 2.321), (0.061, 0.027, 0.025), m['signal'], p, 0.006)
    rail(
      'Rail' + k,
      [
        (s * 0.131, 0.285, 2.329),
        (s * 0.397, 0.492, 2.32),
        (s * 0.766, 0.521, 2.317),
        (s * 0.873, 0.469, 2.304),
        (s * 0.79, 0.169, 2.316),
        (s * 0.1, 0.173, 2.321),
      ],
      0.031,
      m['gloss'],
      p,
    )
    for j in range(5):
      block(
        'Scale' + k + str(j),
        (s * 0.791, 0.828, -1.451 + j * 0.092),
        (0.283, 0.013, 0.084),
        m['carbon'],
        p,
        0.004,
        (-0.43, 0, 0),
      )
    block(
      'Intake' + k,
      (s * 0.584, 0.264, -2.217),
      (0.657, 0.234, 0.247),
      m['seal'],
      p,
      0.072,
      (0, -0.29 * s, 0),
    )
    lathe(
      'Waste' + k,
      [(-0.051, 0.023), (0.032, 0.023), (0.034, 0.029), (-0.05, 0.03)],
      m['warm'],
      p,
      2,
      (s * 0.056, 0.203, 2.339),
    )
  lathe(
    'Bore',
    [(-0.057, 0.081), (0.037, 0.08), (0.037, 0.091), (-0.057, 0.092)],
    m['foil'],
    p,
    2,
    (0, 0.311, 2.335),
  )
