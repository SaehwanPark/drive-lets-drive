"""Two different armrests on each side. The front garnish moves with the latch."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .flanks import guide, mid, seam

return_curve = stations(
  [
    (0.27, 0.817),
    (0.306, 0.781),
    (0.39, 0.769),
    (0.458, 0.761),
    (0.53, 0.753),
    (0.738, 0.78),
    (0.819, 0.763),
    (0.876, 0.756),
    (0.949, 0.772),
    (1.01, 0.786),
  ]
)


def leaf(tag, s, rear, root, m):
  name = 'Rear' if rear else 'Front'
  key = name + tag
  p = mount('Door' + key, parent=root)

  def inner(u, v):
    z = (
      mix(seam('lock', v) + 0.001, 0.785 + 0.551 * smooth((v - 0.19) / 0.776), u)
      if rear
      else mix(seam('hinge', v) + 0.006, seam('lock', v) - 0.005, u)
    )
    h = mix(0.283, guide(z)[0] - 0.004, v)
    x = return_curve(h)[0] + 0.018 * (2 * u - 1) ** 4
    return s * x, h, z

  def course(label, v0, v1, mat):
    sheet(
      label + key,
      [[inner(u, v) for u in samples(0, 1, 34)] for v in samples(v0, v1, 13)],
      m[mat],
      p,
      flip=s < 0,
    )

  course('LowerPocket', 0, 0.396, 'grain')
  course('Leatherette', 0.396, 0.78, 'seat')
  course('Charcoal', 0.78, 1, 'grain')
  for j, v in enumerate([0, 0.396, 0.78, 1]):
    rail(f'Join{key}{j}', [inner(u, v) for u in samples(0, 1, 32)], 0.0027, m['black'], p)
  for j in [0, 1]:
    # The weatherseal stays with the door card as the painted leaf swings out.
    sheet(
      f'Brush{key}{j}',
      [
        [inner(u, j), (s * mid(z, h), h, z)] for u in samples(0, 1, 42) for _, h, z in [inner(u, j)]
      ],
      m['grain'],
      p,
      flip=(s > 0) == bool(j),
    )
    sheet(
      f'Welt{key}{j}',
      [
        [inner(j, v), (s * (mid(z, h) - 0.007), h, z)]
        for v in samples(0, 1, 32)
        for _, h, z in [inner(j, v)]
      ],
      m['grain'],
      p,
      flip=(s < 0) == bool(j),
    )
  center = 0.51 if rear else -0.406
  scale = 0.694 if rear else 1

  def pad(name, xc, yc, a, b, z0, z1, mat):
    rows = []
    for v in samples(-1, 1, 20):
      r = 1 - 0.31 * smooth((abs(v) - 0.778) / 0.222)
      rows.append(
        [
          (
            s * (xc + a * r * x),
            yc + b * r * y + 0.011 * v,
            center + scale * mix(z0, z1, (v + 1) / 2),
          )
          for x, y in oval(22, 0.46)
        ]
      )
    closed(name + key, rows, m[mat], p)

  pad('Cantilever', 0.734, 0.561, 0.054, 0.036, -0.323, 0.47, 'grain')
  pad('BurrInsert', 0.733, 0.594, 0.052, 0.009, -0.317, 0.396, 'timber')
  pad('ElbowPad', 0.727, 0.611, 0.049, 0.021, 0.031, 0.461, 'seat')
  rail(
    'DoubleSeam' + key,
    [
      (s * 0.681, 0.611 + 0.011 * t, center + scale * mix(0.052, 0.44, t))
      for t in samples(0, 1, 17)
    ],
    0.0014,
    m['cord'],
    p,
  )
  # Interior release sits in a dark well. Angled rear grip has a distinct return.
  z0 = center - 0.18 * scale if rear else -0.324
  block('Scoop' + key, (s * 0.754, 0.816, z0), (0.026, 0.083, 0.173), m['black'], p, 0.012)
  rail(
    'Catch' + key,
    [
      (s * x, y, z0 + z)
      for x, y, z in [
        (0.745, 0.797, -0.057),
        (0.727, 0.804, -0.044),
        (0.724, 0.822, 0.043),
        (0.752, 0.819, 0.065),
      ]
    ],
    0.011,
    m['lip'],
    p,
  )
  block(
    'LatchFlag' + key, (s * 0.739, 0.84, z0 - 0.038), (0.009, 0.013, 0.027), m['stopRed'], p, 0.0035
  )
  if rear:
    rail(
      'Grab' + key,
      [
        (s * x, y, center + z)
        for x, y, z in [
          (0.758, 0.806, -0.198),
          (0.731, 0.777, -0.184),
          (0.689, 0.628, -0.057),
          (0.713, 0.596, -0.021),
        ]
      ],
      0.018,
      m['cast'],
      p,
    )
  else:
    block('Storage' + key, (s * 0.739, 0.392, -0.212), (0.053, 0.126, 0.586), m['mat'], p, 0.023)
    block('MapEdge' + key, (s * 0.714, 0.392, -0.212), (0.018, 0.116, 0.591), m['grain'], p, 0.008)
    lathe(
      'SpeakerMesh' + key,
      [
        (s * x, r)
        for x, r in [(0.763, 0.001), (0.746, 0.004), (0.746, 0.086), (0.751, 0.092), (0.771, 0.084)]
      ],
      m['shroud'],
      p,
      center=(0, 0.44, -0.714),
      steps=62,
    )
    for j in range(-9, 10):
      a = (0.084**2 - (j * 0.0084) ** 2) ** 0.5
      rail(
        f'Grille{key}{j}',
        [(s * 0.744, 0.44 + j * 0.0084, -0.714 + k * a) for k in [-1, 1]],
        0.00186,
        m['grain'],
        p,
        steps=5,
      )
  for i in range(4 if not rear and s < 0 else 1):
    x = 0.713 + 0.032 * (i % 2)
    z = center - scale * (0.143 - 0.082 * (i // 2))
    block(
      'Rocker' + key + str(i),
      (s * x, 0.604, z),
      (0.026, 0.014, 0.047),
      m['black'],
      p,
      0.003,
      (-0.15, 0, 0),
    )
    block(
      'RockerTip' + key + str(i),
      (s * x, 0.612, z + 0.012),
      (0.011, 0.004, 0.004),
      m['reflector'],
      p,
      0.001,
    )
  block(
    'Lock' + key,
    (s * 0.784, guide(0.962 if rear else 0.161)[0], 0.962 if rear else 0.161),
    (0.011, 0.042, 0.013),
    m['seal'],
    p,
    0.004,
  )


def build(room, leaves, m):
  for tag, s in [('L', -1), ('R', 1)]:
    leaf(tag, s, False, leaves[tag], m)
    leaf(tag, s, True, room, m)
    block(
      'TreadPlate' + tag, (s * 0.763, 0.279, -0.34), (0.09, 0.011, 0.862), m['dark'], room, 0.004
    )
    block('Carpet' + tag, (s * 0.45, 0.28, -0.421), (0.542, 0.023, 0.791), m['mat'], room, 0.01)
    block(
      'Closeout' + tag, (s * 0.777, 0.579, 0.26), (0.116, 0.618, 0.071), m['grain'], room, 0.032
    )
    # Trim over the rear tub, immediately below the rear quarter glass.
    block(
      'ValanceCover' + tag,
      (s * 0.756, 0.892, 1.315),
      (0.122, 0.259, 0.448),
      m['grain'],
      room,
      0.053,
    )
