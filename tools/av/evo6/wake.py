"""Side profile study. Extrude transverse stations through the arches and C-pillar."""

from kit import block, mesh, rail, sheet
from surface import curve, steps, well, arc, mix


def build(p, m, revised=False):
  curve_top = curve(
    [
      (-2.085, 0.711, 0.816, 0.667),
      (-1.458, 0.774, 0.875, 0.751),
      (-0.823, 0.845, 0.837, 0.796),
      (-0.293, 1.316, 0.83, 0.651),
      (-0.113, 1.391, 0.839, 0.63),
      (0.419, 1.415, 0.841, 0.617),
      (0.812, 1.383, 0.831, 0.622),
      (1.14, 1.205, 0.855, 0.651),
      (1.669, 0.931, 0.847, 0.761),
      (2.121, 0.859, 0.782, 0.749),
    ]
  )

  def roof(z):
    return curve_top(z)[0]

  def belt(z):
    return min(0.832 + 0.039 * z, roof(z) - 0.056)

  centers = (-1.255, 1.255)

  def width(y, z):
    a, b, c = curve_top(z)
    if y > belt(z):
      return mix(b, c, (y - belt(z)) / (a - 0.034 - belt(z)))
    d = min(abs(k - z) for k in centers)
    r = (d * d + max(0, y - 0.31715) ** 2) ** 0.5
    return min(0.885, b - 0.023 * (y - 0.57) ** 2 + 0.034 * max(0, min(1, (0.51 - r) / 0.096)))

  def top(z, x):
    return x * curve_top(z)[2], roof(z) - 0.034 * x**4, z

  for i, (u, v, paint) in enumerate(
    [
      (-2.085, -0.811, 'coat'),
      (-0.811, -0.259, 'glass'),
      (-0.259, 0.86, 'coat'),
      (0.86, 1.558, 'glass'),
      (1.558, 2.011 if revised else 2.121, 'coat'),
    ]
  ):
    sheet(
      'Deck' + str(i),
      [[top(z, x) for x in steps(18, -1, 1)] for z in steps(36, u, v)],
      m[paint],
      p,
      flip=True,
    )
  for s, t in [(-1, 'L'), (1, 'R')]:

    def outer(z, y):
      return (s * width(y, z), y, z)

    for i, (u, v, mat) in enumerate(
      [
        (-2.085, -0.731, 'coat'),
        (-0.731, 0.179, 'glass'),
        (0.179, 0.269, 'seal'),
        (0.269, 1.237, 'glass'),
        (1.237, 2.121, 'coat'),
      ]
    ):
      sheet(
        'Archway' + t + str(i),
        [[outer(z, y) for y in steps(6, belt(z), roof(z) - 0.034)] for z in steps(46, u, v)],
        m[mat],
        p,
        flip=s < 0,
      )
    sheet(
      'Skin' + t,
      [
        [outer(z, y) for y in steps(15, well(z, centers, 0.377, 0.159, 0.31715), belt(z))]
        for z in steps(294, -2.085, 2.011 if revised else 2.121)
      ],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, c in enumerate(centers):
      arc(c, s, 0.377, 0.31715, width, m['liner'], p, t + str(i))
    for i, z in enumerate([-0.756, 0.18, 1.126]):
      rail(
        'Seam' + t + str(i),
        [outer(z, y) for y in steps(12, well(z, centers, 0.379, 0.161, 0.31715), belt(z))],
        0.004,
        m['gasket'],
        p,
      )
    for z in [0.032, 0.918]:
      block('Latch' + t + str(z), outer(z, belt(z) - 0.075), (0.034, 0.033, 0.169), m['trim'], p, 0.008)
    rail('Rubber' + t, [outer(z, belt(z)) for z in steps(40, -0.727, 1.235)], 0.015, m['gasket'], p)
    rail('Cantrail' + t, [top(z, s) for z in steps(60, -0.72, 1.265)], 0.021, m['coat'], p)
    block('Step' + t, (s * 0.836, 0.186, 0), (0.08, 0.129, 1.698), m['coat'], p, 0.017)
    # View from behind: support slides inboard towards the trailing edge.
    path = [(0.899, 1.74), (0.978, 1.931), (1.149, 2.064), (1.152, 2.163), (0.914, 2.132)]
    nodes = [
      (s * (0.75 - 0.149 * (z - 1.74) + offset), y, z) for offset in [-0.011, 0.011] for y, z in path
    ]
    faces = [tuple(range(5)), tuple(range(5, 10))] + [
      (j, (j + 1) % 5, (j + 1) % 5 + 5, j + 5) for j in range(5)
    ]
    mesh('Buttress' + t, nodes, faces, m['coat'], p, closed=True, bevel=0.006)
    if not revised:
      block('Brake_' + t, (s * 0.693, 0.655, 2.132), (0.299, 0.159, 0.064), m['stop'], p, 0.026)
    if not revised:
      block('Signal_R' + t, (s * 0.679, 0.801, 2.104), (0.236, 0.119, 0.082), m['signal'], p, 0.032)
    block('Head_' + t, (s * 0.567, 0.61, -2.134), (0.321, 0.131, 0.065), m['head'], p, 0.02)
    block('Signal_F' + t, (s * 0.75, 0.612, -2.099), (0.09, 0.114, 0.088), m['signal'], p, 0.029)
  if not revised:
    block('Rear', (0, 0.503, 1.942), (1.626, 0.736, 0.466), m['coat'], p, 0.067)
  block('Front', (0, 0.43, -1.931), (1.67, 0.569, 0.44), m['coat'], p, 0.086)
  if not revised:
    block('Registration', (0, 0.679, 2.149), (0.329, 0.163, 0.022), m['disc'], p, 0.006)
  for j, (y, z, w, h) in enumerate([(1.116, 2.057, 1.402, 0.166), (0.947, 1.906, 1.459, 0.218)]):
    block('Plane' + str(j), (0, y, z), (w, 0.032, h), m['coat'], p, 0.01, (-0.093, 0, 0))
  block('BridgeStop', (0, 0.961, 2.014), (0.411, 0.027, 0.017), m['stop'], p, 0.005)
  block('Mouth', (0, 0.325, -2.148), (0.849, 0.226, 0.052), m['gasket'], p, 0.02)
  block('Top', (0, 0.608, -2.147), (0.739, 0.112, 0.043), m['gasket'], p, 0.015)
  if not revised:
    block('Number', (-0.529, 0.332, -2.14), (0.313, 0.158, 0.015), m['disc'], p, 0.004)
  if not revised:
    block('Duct', (0, 0.79, -1.355), (0.532, 0.025, 0.277), m['seal'], p, 0.009, (-0.109, 0, 0))
  if revised:
    from .rounding import rear

    rear(p, m)
