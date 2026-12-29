"""HID barrels, high beam, marker and corrugated turn reflector."""

from math import cos, sin, tau

from kit import mount, rail, sheet
from profiles import oval, samples

from .prow import face, fog, lamp


def optics(idx, s, base, m):
  def near(u, v, d):
    return lamp(s, u, v, d)

  def reflector(name, fn, u, v, r, h, layers, mat, power=1):
    centre = fn(u, v, layers[0][1])

    # A round bowl faces straight down the road inside the swept clear cover.
    # Use the tangent plane at the mounting point instead of warping its rim.
    def p(x, y, d):
      if fn is near and u < 0.8:
        dx = (x - u) * 0.392
        dy = (y - v) * (0.132 if u < 0.55 else 0.117)
        return s * dx, dy, dx * (0.328 + u * 0.388) + d - layers[0][1]
      if fn is not near:
        dx = (x - u) * 0.207
        dy = (y - v) * 0.147
        return s * dx, dy, dx * 0.427 + d - layers[0][1]
      return tuple(a - b for a, b in zip(fn(x, y, d), centre, strict=True))

    rows = [[p(u + k * r * f, v + j * h * f, d) for k, j in oval(48, power)] for f, d in layers]
    obj = sheet(name + idx, rows, m[mat], base, flip=s < 0, wrap=True)
    obj.location = (centre[0], -centre[2], centre[1])

  for name, u, v, r, h in [
    ('Flood', 0.184, 0.521, 0.172, 0.46),
    ('Arc', 0.669, 0.52, 0.152, 0.473),
  ]:
    reflector(
      name + 'Cup',
      near,
      u,
      v,
      r,
      h,
      [(0.018, 0.092), (0.23, 0.09), (0.58, 0.073), (0.79, 0.05), (0.948, 0.026), (1, 0.02)],
      'reflector',
    )
    reflector(
      name + 'Lip',
      near,
      u,
      v,
      r,
      h,
      [(0.935, 0.028), (0.949, 0.018), (0.985, 0.015), (1, 0.016), (1.039, 0.026)],
      'foil',
    )
    reflector(
      name + 'Ridge',
      near,
      u,
      v,
      r,
      h,
      [(0.806, 0.049), (0.826, 0.035), (0.85, 0.033), (0.86, 0.048)],
      'graphite',
    )
    for j in range(21):
      a = tau * j / 21
      rail(
        f'{name}Prism{j}{idx}',
        [
          (
            cx + s * dx,
            cy + f * h * sin(a) * (0.132 if u < 0.55 else 0.117),
            cz + d + dx * (0.328 + u * 0.388),
          )
          for cx, cy, cz in [near(u, v, 0)]
          for f, d in [(0.36, 0.077), (0.592, 0.068), (0.812, 0.042), (0.927, 0.023)]
          for dx in [f * r * cos(a) * 0.392]
        ],
        0.00114,
        m['lip'],
        base,
        steps=5,
      )
  reflector(
    'HighSpot',
    near,
    0.184,
    0.521,
    0.056,
    0.139,
    [(0.02, 0.022), (0.5, 0.024), (0.933, 0.03), (1, 0.044)],
    'cast',
  )
  reflector(
    'Baffle',
    near,
    0.669,
    0.52,
    0.11,
    0.332,
    [(0.018, 0.044), (0.88, 0.042), (0.97, 0.017), (1, 0.016), (1.08, 0.016), (1.09, 0.051)],
    'shroud',
  )
  reflector(
    'HIDrim',
    near,
    0.669,
    0.52,
    0.108,
    0.327,
    [(0.82, 0.023), (0.86, 0.014), (0.944, 0.015), (0.96, 0.021)],
    'lip',
  )
  reflector(
    'Head_',
    near,
    0.669,
    0.52,
    0.095,
    0.285,
    [(0.009, 0.006), (0.23, 0.0068), (0.57, 0.009), (0.76, 0.012), (1, 0.021)],
    'head',
  )
  reflector(
    'TurnTray',
    near,
    0.423,
    0.504,
    0.098,
    0.415,
    [(0.01, 0.077), (0.57, 0.059), (0.842, 0.036), (1, 0.02)],
    'foil',
    0.61,
  )
  reflector(
    'Signal_F',
    near,
    0.423,
    0.504,
    0.061,
    0.22,
    [(0.01, 0.021), (0.44, 0.022), (0.869, 0.027), (1, 0.054)],
    'signal',
  )
  for j in range(8):
    rail(
      f'IndicatorDiffuser{idx}{j}',
      [near(0.352 + j * 0.02, v, 0.018) for v in samples(0.173, 0.858, 7)],
      0.002,
      m['prism'],
      base,
    )
  reflector(
    'PositionLight',
    near,
    0.895,
    0.536,
    0.081,
    0.405,
    [(0.017, 0.069), (0.605, 0.047), (0.957, 0.024), (1, 0.019)],
    'lip',
    0.387,
  )
  for j in range(14):
    rail(
      f'ParkingRib{idx}{j}',
      [near(0.824 + j * 0.011, v, 0.012) for v in samples(0.148, 0.911, 7)],
      0.00135,
      m['reflector'],
      base,
      steps=6,
    )
  sheet(
    'HeadCover' + idx,
    [
      [near(u, v, -0.006 * sin(u * 3.14159) * sin(v * 3.14159)) for u in samples(0, 1, 42)]
      for v in samples(0, 1, 14)
    ],
    m['prism'],
    base,
    flip=s > 0,
  )

  def low(u, v, d):
    return fog(s, u, v, d)

  reflector(
    'FogMount',
    low,
    0.497,
    0.481,
    0.437,
    0.402,
    [(0.012, 0.079), (0.897, 0.042), (0.919, 0.024), (0.992, 0.026), (1, 0.034)],
    'gloss',
    0.611,
  )
  reflector(
    'FogCup',
    low,
    0.498,
    0.48,
    0.312,
    0.292,
    [(0.01, 0.071), (0.56, 0.054), (0.918, 0.038), (1, 0.034)],
    'foil',
  )
  reflector(
    'FogProjector',
    low,
    0.498,
    0.48,
    0.203,
    0.186,
    [(0.022, 0.031), (0.631, 0.034), (1, 0.042)],
    'head',
  )
  reflector(
    'FogShell',
    low,
    0.498,
    0.48,
    0.313,
    0.293,
    [(0.019, 0.022), (0.52, 0.026), (0.858, 0.029), (1, 0.031)],
    'prism',
  )
  rail(
    'WashCover' + idx,
    [
      face(s * (0.802 + 0.048 * a), 0.562 + 0.018 * b, -0.0006)
      for a, b in oval(34, 0.38) + [(1, 0)]
    ],
    0.0019,
    m['gasket'],
    base,
  )


def build(waist, m):
  for idx, s in [('L', -1), ('R', 1)]:
    optics(idx, s, mount('HID' + idx, parent=waist), m)
