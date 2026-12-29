"""Flat interior mirror and convex door glass, bound in the eye and hinge frames."""

from math import sqrt

from kit import block, rail, sheet
from profiles import closed, oval, samples, smooth

from .screen import adjusted


def mirror(m, body, carrier, centre, normal, extent, local, k, s):
  # An oblique tangent frame allows the housings to turn with the glass.
  x, y, z = centre
  nx, ny, nz = normal
  r = sqrt(nx * nx + nz * nz)
  nx, ny, nz = nx / sqrt(r * r + ny * ny), ny / sqrt(r * r + ny * ny), nz / sqrt(r * r + ny * ny)
  r = sqrt(nx * nx + nz * nz)
  a, b = extent

  def point(u, v, d):
    px = a * (
      u
      if not s
      else u * (1 - 0.143 * smooth((v - 0.21) / 0.79)) - 0.071 * s * smooth((v - 0.25) / 0.75)
    )
    py = b * v if not s else b * (v * (1 - 0.104 * u * s) + 0.058 * s * u)
    return (
      x + px * nz / r - py * nx * ny / r + d * nx,
      y + py * r + d * ny,
      z - px * nx / r - py * nz * ny / r + d * nz,
    )

  def pane(u, v):
    h = u * (1 - 0.071 * v**12)
    i = v * (1 - 0.077 * u**12) if not s else v * (1 - 0.217 * u**4)
    if s:
      h = u * (1 - 0.127 * v**6)
    bend = 0 if not s else -((a * h) ** 2 + (b * i) ** 2) / (2 * 1.235)
    return tuple(c - t for c, t in zip(point(h, i, bend), local, strict=True))

  sheet(
    'MirrorGlass' + k,
    [[pane(u, v) for u in samples(-1, 1, 30)] for v in samples(-1, 1, 20)],
    m['silver'],
    carrier,
  )
  ribs = oval(52, 0.661 if s else 0.307)
  compound = m['coat'] if s else m['hide']
  back = (
    [
      (-0.136, 0.057),
      (-0.131, 0.313),
      (-0.116, 0.671),
      (-0.081, 0.92),
      (-0.043, 1.097),
      (-0.025, 1.127),
      (-0.014, 1.128),
    ]
    if s
    else [(-0.04, 0.633), (-0.034, 0.884), (-0.023, 1.031), (-0.007, 1.067), (-0.003, 1.065)]
  )
  closed(
    'MirrorCowl' + k, [[point(u * f, v * f, d) for u, v in ribs] for d, f in back], compound, body
  )
  border = (
    [
      (-0.016, 1.125),
      (0.009, 1.133),
      (0.017, 1.116),
      (0.019, 1.094),
      (0.016, 1.045),
      (-0.011, 1.014),
    ]
    if s
    else [(-0.006, 1.067), (0.003, 1.075), (0.006, 1.029), (0.005, 1), (-0.004, 0.985)]
  )
  sheet(
    'MirrorRim' + k,
    [[point(u * f, v * f, d) for u, v in ribs] for d, f in border],
    compound,
    body,
    wrap=True,
  )
  if s:
    rail(
      'MirrorBead' + k,
      [point(1.125 * u, 1.125 * v, -0.014) for u, v in ribs + [ribs[0]]],
      0.0015,
      m['dark'],
      body,
    )
    closed(
      'MirrorRubber' + k,
      [[point(u * f, v * f, d) for u, v in ribs] for d, f in [(-0.014, 1.109), (-0.005, 1.054)]],
      m['gasket'],
      body,
    )
  else:
    block(
      'MirrorToggle',
      (x, y - 0.037, z - 0.011),
      (0.034, 0.011, 0.022),
      m['neutral'],
      body,
      0.005,
      angles=(0, -0.356, 0),
    )


def centre(cabin, trim, m, origin):
  anchor = adjusted(0.011, 0.819, -0.007)
  rail(
    'MirrorStem', [anchor, (0.004, 1.114, -0.378), (0.003, 1.093, -0.359)], 0.012, m['seal'], trim
  )
  block('MirrorFoot', anchor, (0.119, 0.026, 0.097), m['gloss'], trim, 0.012, angles=(-0.386, 0, 0))
  mirror(
    m, trim, cabin, (-0.012, 1.089, -0.334), (-0.344, -0.009, 0.938), (0.11, 0.03), origin, 'C', 0
  )


def outside(door, m, s, k):
  # B120 and B129 show a black wing-shaped foot below a deep painted shell.
  pivot = (0.813 * s, 0.534, -0.727)
  centre = (s * 0.884, 0.915, -0.414)
  normal = (0.317, 0.091, 0.944) if s < 0 else (-0.484, 0.043, 0.874)
  mirror(m, door, door.parent, centre, normal, (0.084, 0.051), pivot, k, s)
  closed(
    'ArmBase' + k,
    [
      [(s * (x + 0.038 * a * f), h, z + 0.056 * b * f) for a, b in oval(24, 0.867)]
      for x, h, z, f in [
        (0.794, 0.788, -0.521, 1),
        (0.811, 0.838, -0.519, 0.884),
        (0.819, 0.863, -0.513, 0.931),
        (0.833, 0.874, -0.509, 0.879),
      ]
    ],
    m['gasket'],
    door,
  )
  closed(
    'ArmCrown' + k,
    [
      [(s * x, h + 0.019 * v * f, z + 0.063 * u * f) for u, v in oval(28, 0.647)]
      for x, h, z, f in [
        (0.806, 0.866, -0.516, 0.759),
        (0.827, 0.865, -0.534, 0.953),
        (0.88, 0.868, -0.52, 0.921),
        (0.927, 0.87, -0.508, 0.79),
        (0.947, 0.876, -0.486, 0.51),
      ]
    ],
    m['seat'],
    door,
  )
  closed(
    'ArmPip' + k,
    [
      [(s * x, y, z) for x, y, z in points]
      for points in [
        [
          (0.747, 0.852, -0.686),
          (0.751, 0.935, -0.562),
          (0.745, 0.931, -0.544),
          (0.755, 0.851, -0.539),
        ],
        [
          (0.764, 0.852, -0.685),
          (0.767, 0.934, -0.562),
          (0.759, 0.931, -0.543),
          (0.77, 0.851, -0.538),
        ],
      ]
    ],
    m['seal'],
    door,
  )
