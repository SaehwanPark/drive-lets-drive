"""A rigid tub, a detachable engine fairing and four closed wheel pods."""

from math import cos, sin, pi
from arches import HANDS, fin
from kit import block, rail, lathe
from surface import steps, curve, well, mix
from idr.forms import solid, pod
from .aero import planes


def panel(p, m, name, s, zs, axle, layout, paint, angled):
  front = axle < 0
  final = bool(p.get('finished'))
  radius = (0.412 if front else 0.392) if final else (0.409 if front else 0.391)

  def ring(z):
    inside, outside, y, shoulder = layout(z)
    floor = well(z, [axle], radius, 0.099, 0.355)
    if final:
      d = abs(z - axle)
      floor = (
        0.393 + 0.389 * max(0, 1 - (d / radius) ** 2.4) ** (1 / 2.4)
        if d < radius
        else 0.099 + 0.294 * max(0, 1 - (d - radius) / 0.022)
      )
    # The inside corner goes below the lamp on the central aperture,
    # then rises onto the top skin above the bump and steering envelope.
    y = max(y, floor + 0.043)
    lower = min(y - 0.025, max(floor + 0.018, shoulder))
    sweep = min((y - floor) * 0.18, 0.048)
    ec = min((y - floor) * 0.15, 0.037)
    lip = mix(floor, lower, 0.46)
    edge = 0.07 if angled else 0.031
    return [
      (s * x, v, z)
      for x, v in [
        (inside + 0.017, floor + 0.006),
        (inside + 0.009, floor + 0.009),
        (inside, lip),
        (inside, lower),
        (inside + 0.009, lower + ec * 0.42),
        (inside + 0.051, y - 0.54 * sweep),
        (inside + 0.096, y - 0.138 * sweep),
        (mix(inside, outside, 0.62), y),
        (outside - 0.092, y - 0.13 * sweep),
        (outside - 0.042, y - 0.31 * sweep),
        (outside - 0.016, y - 1.08 * sweep),
        (outside - 0.006, y - 1.52 * sweep),
        (outside - 0.002, y - 1.68 * sweep),
        (outside, y - 1.92 * sweep),
        (outside, floor + ec * 0.85),
        (outside - 0.006, floor + 0.005),
        (outside - 0.035, floor),
        (outside - edge - 0.077, floor + 0.0004),
        (inside + 0.066, floor + 0.001),
      ]
    ]

  stations = sorted(
    set(
      [
        round(z, 6)
        for z in zs
        + steps(90, axle - radius - 0.03, axle + radius + 0.03)
        + [axle + sign * (radius + e) for sign in (-1, 1) for e in (0, 0.001, 0.004, 0.012, 0.023)]
      ]
    )
  )
  rings = [ring(z) for z in stations]
  count = len(rings[0])
  ob = solid(name, rings, m['carbon'], p)
  for mat in [paint, m['hot'], m['liner'], m['pearl']]:
    ob.data.materials.append(mat)
  for face in ob.data.polygons:
    if face.index < 2:
      face.use_smooth = False
      continue
    n, j = divmod(face.index - 2, count)
    if 3 <= j < 11:
      face.material_index = 1
    if 11 <= j <= 12:
      face.material_index = 2
    if j >= 15:
      face.material_index = 3
    if j == 10:
      face.material_index = 4
  if final:
    from .finish import liner

    liner(p, m, name, s, axle, layout)
    return ring
  rail(
    name + 'Lip',
    [(s * (layout(z)[1] - 0.004), well(z, [axle], radius, 0.099, 0.355) + 0.008, z) for z in stations],
    0.005,
    m['gasket'],
    p,
  )
  return ring


def helmet(p, m, sport):
  # Thin green-house with a broad fillet into the engine cover.
  canopy = curve(
    [
      (-0.984, 0.152, 0.548, 0.033),
      (-0.901, 0.254, 0.592, 0.082),
      (-0.696, 0.335, 0.661, 0.151),
      (-0.458, 0.363, 0.736, 0.188),
      (-0.288, 0.367, 0.764, 0.216),
      (-0.054, 0.371, 0.771, 0.231),
      (0.205, 0.369, 0.766, 0.223),
      (0.433, 0.345, 0.724, 0.209),
      (0.597, 0.287, 0.693, 0.153),
    ]
  )

  def point(z, t, off=0):
    width, y, r = canopy(z)
    return ((width + off) * cos(t), y + (r + off) * sin(t), z)

  cuts = steps(60, 0, 2 * pi)[:-1]
  stations = steps(96, -0.984, 0.597)
  glass = solid('Shell', [[point(z, t) for t in cuts] for z in stations], m['glass'], p)
  glass.data.materials.append(m['graphite'])
  glass.data.materials.append(m['pearl'])
  for face in list(glass.data.polygons)[2:]:
    i, j = divmod(face.index - 2, len(cuts))
    if stations[i] > (-0.31 if sport else -0.188) and 0.756 < cuts[j] < 2.349:
      face.material_index = 1 if sport else 2
  for s, k in HANDS:
    rim = []
    for z in steps(72, -0.785, 0.458):
      x, y, u = point(z, -0.33, 0.005)
      rim.append((s * x, y, u))
    rail('Gutter' + k, rim, 0.011, m['seal'], p)
    rail(
      'Corner' + k,
      [
        (s * x, y, z)
        for x, y, z in [point(-0.536 + 0.296 * t, 0.013 + 1.049 * t, 0.004) for t in steps(32)]
      ],
      0.013,
      m['gasket'],
      p,
    )
    rail(
      'Jamb' + k,
      [
        (s * x, y, z)
        for x, y, z in [point(0.392 - 0.094 * t, -0.392 + 1.463 * t, 0.006) for t in steps(37)]
      ],
      0.016,
      m['coat'],
      p,
    )
    rail(
      'Stalk' + k,
      [(s * 0.338, 0.622, -0.604), (s * 0.406, 0.688, -0.673), (s * 0.434, 0.754, -0.72)],
      0.016,
      m['carbon'],
      p,
    )
    pod(
      'Mirror' + k,
      [
        (-0.817, 0.447 * s, 0.038, 0.768, 0.029),
        (-0.781, 0.448 * s, 0.081, 0.777, 0.04),
        (-0.677, 0.446 * s, 0.083, 0.786, 0.041),
      ],
      m['pearl'],
      p,
      0.54,
      22,
    )
    block('MirrorFace' + k, (s * 0.446, 0.786, -0.676), (0.131, 0.057, 0.009), m['spine'], p, 0.004)
  rail(
    'Header',
    [point(-0.271 - 0.086 * sin(t), t, 0.009) for t in steps(42, 0.801, pi - 0.801)],
    0.018,
    m['graphite'],
    p,
  )
  pod(
    'Cowl',
    [
      (-0.106, 0, 0.083, 0.982, 0.039),
      (0.044, 0, 0.111, 0.987, 0.06),
      (0.323, 0, 0.116, 0.972, 0.064),
      (0.6, 0, 0.133, 0.941, 0.046),
      (0.991, 0, 0.147, 0.843, 0.052),
    ],
    m['pearl'],
    p,
    0.57,
  )
  block('AirBox', (0, 0.998, -0.108), (0.146, 0.053, 0.017), m['gasket'], p, 0.008)
  block('AirDiv', (0, 0.997, -0.119), (0.007, 0.052, 0.004), m['spine'], p, 0.001)
  for s, k in HANDS:
    rail('Radio' + k, [(s * 0.061, 1.006, 0.274), (s * 0.066, 1.049, 0.282)], 0.0022, m['dark'], p)
  pod(
    'Spine',
    [
      (0.288, 0, 0.304, 0.762, 0.191),
      (0.539, 0, 0.368, 0.692, 0.208),
      (0.845, 0, 0.407, 0.651, 0.165),
      (1.16, 0, 0.369, 0.563, 0.139),
      (1.798, 0, 0.322, 0.503, 0.086),
      (2.104, 0, 0.211, 0.453, 0.056),
    ],
    m['pearl'],
    p,
    0.72,
  )
  fin(
    'Shark',
    0,
    0.029,
    [
      (0.753, 0.355),
      (0.959, 0.355),
      (1.038, 0.499),
      (1.049, 0.76),
      (1.05, 1.913),
      (0.812, 2.023),
      (0.398, 2.127),
      (0.456, 1.316),
    ],
    m['pearl'],
    p,
    0.004,
  )
  for s, k in HANDS:
    fin(
      'Slash' + k,
      s * 0.015,
      0.003,
      [(0.542, 1.694), (0.647, 1.733), (1.047, 1.771), (1.047, 1.84), (0.622, 1.813), (0.522, 1.782)],
      m['hot'],
      p,
      0.001,
    )
    for j in range(3):
      block(
        'Slot' + k + str(j),
        (s * 0.0158, 0.936 - j * 0.028, 0.913 + 0.119 * j),
        (0.004, 0.011, 0.404),
        m['carbon'],
        p,
        0.0014,
      )
    for j in range(2):
      # A dark scallop where the engine cover exposes the plumbing.
      block(
        'Cut' + k + str(j),
        (s * (0.208 + j * 0.085), 0.597, 1.223),
        (0.064, 0.074, 0.295),
        m['carbon'],
        p,
        0.024,
        (-0.16, 0, 0),
      )
  for x in (-0.093, 0.093):
    lathe(
      'Outlet' + str(x),
      [(1.842, 0.046), (1.909, 0.044), (2.096, 0.042), (2.097, 0.051), (2.082, 0.055), (1.873, 0.057)],
      m['graphite'],
      p,
      2,
      (x, 0.438, 0),
      48,
    )
    block('Depth' + str(x), (x, 0.438, 2.036), (0.072, 0.072, 0.016), m['gasket'], p, 0.007)


def finish(spec, body, p, m, variant):
  final = variant not in ('bridge', 'scallop')
  if final:
    p['finished'] = True
  planes(p, m)
  sport = variant == 'bridge'
  helmet(p, m, sport)
  if sport:
    from .bridge import duct
  else:
    from .scallop import duct
  duct(p, m)
  from .cockpit import seat

  seat(spec, body, m, sport or variant != 'clamshell')
  if final:
    from .finish import panels, dress
    from .inside import shroud

    dress(p, m, variant != 'clamshell')
    if variant in ('vortex', 'delta', 'fillet', 'sweep', 'shield', 'hooded'):
      from .returns import decorate

      decorate(p, m, variant != 'vortex')
    shroud(body, m, variant, spec)
    panels(p)
