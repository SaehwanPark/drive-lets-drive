"""Continuous glass line from the scuttle to the upper hatch."""

from math import pi, sin

from kit import mesh, mount, rail

from .forms import bead, ellipse, grid, mix, pad, profile, span, stamping
from .sides import COWL, NOSE, SIDES, TAIL, A, B, belt, upper

# Keep the leading bow above the Chestnut signal sight line at the fixed
# driver eye. The crown, axle positions and both ends of the car stay put.
HEADER, HINGE = -0.013, 1.445
crown = profile(
  (HEADER, 1.376), (0.143, 1.403), (0.444, 1.423), (0.842, 1.417), (1.238, 1.392), (HINGE, 1.360)
)
half = profile((HEADER, 0.636), (0.205, 0.675), (0.72, 0.682), (1.15, 0.665), (HINGE, 0.622))


def bow(u):
  return max(0, 1 - u * u)


def eave(z):
  return crown(z) - 0.047


def capping(u, z, drop=0):
  t = (z - HEADER) / (HINGE - HEADER)
  return (
    half(z) * u,
    crown(z) - 0.047 * (0.40 * u**2 + 0.60 * u**6) + drop,
    z + mix(-0.068, 0.044, t) * bow(u),
  )


def ridge(t, back=False):
  if back:
    return mix(TAIL, HINGE, t) + 0.026 * sin(pi * t)
  return mix(COWL, HEADER, t) - 0.065 * sin(pi * t)


def post(z, t, h, offset=0):
  x = mix(upper(z), half(z), t) + 0.028 * sin(pi * t)
  return h * (x + offset), mix(belt(z), eave(z), t), z


def rear_bow(u):
  return max(0, 1 - u**4) ** 0.54


def screen(u, t, d=0, back=False):
  z = ridge(t, back)
  x, y, _ = post(z, t, 1)
  direction = 1 if back else -1
  lift = mix(0.026 if back else 0.030, 0.047 * (1 + 0.6 * u**2 + 0.6 * u**4), t)
  if back:
    depth = mix(0.298 * rear_bow(u), 0.044 * bow(u), t)
  else:
    depth = mix(0.087, 0.068, t) * bow(u)
  return x * u, y + lift * bow(u) + d * 0.57, z + direction * (depth + d * 0.82)


def bonnet(u, z, d=0):
  t = (z - NOSE) / (COWL - NOSE)
  # Long highlights split into two ridges which fan towards the scuttle.
  q = (abs(u) - mix(0.417, 0.683, t)) / 0.073
  flute = 0.0125 * max(0, 1 - q * q) ** 2 * sin(t * pi) ** 0.7
  return (
    u * upper(z),
    belt(z) + bow(u) * mix(0.022, 0.030, t) + flute + d,
    z - (0.209 * (1 - t) * (1 - u**4) ** 0.54 + 0.087 * t * bow(u)),
  )


def foredeck(m, parent):
  p = mount('Bonnet', parent=parent)
  grid('Hood', bonnet, span(-1, 1, 98), span(NOSE, COWL, 35), m['coat'], p, (0, 1, 0))
  for h, tag in SIDES:
    path = [bonnet(h * mix(0.444, 0.915, t), mix(NOSE, COWL, t)) for t in span(0, 1, 44)]
    rail('HoodGap' + tag, path, 0.0028, m['gasket'], p)
    ellipse(
      'Washer' + tag,
      bonnet(0.47 * h, -1.125, 0.002),
      (0.015, 0.005, 0.013),
      m['seal'],
      p,
      steps=16,
      rings=8,
    )
  rail('ScuttleLine', [bonnet(u, COWL) for u in span(-1, 1, 60)], 0.006, m['seal'], p)


def window(name, fn, normal, mat, parent, m, outer, aperture, seal, corner, n, reveal):
  stamping(
    name + 'Border',
    fn,
    [(outer, 0, 0), (aperture, corner, 0), (seal, corner, -reveal)],
    m['gloss'],
    parent,
    normal,
    n,
  )
  if name.startswith('DoorGlass'):
    stamping(
      name + 'Return',
      fn,
      [(outer, 0, -0.005), (aperture, corner, -0.006), (seal, corner, -reveal)],
      m['seal'],
      parent,
      tuple(-value for value in normal),
      n,
    )
  pad(name, fn, seal, corner, -reveal, mat, parent, normal, n)
  bead(name + 'Bead', fn, aperture, corner, -0.001, 0.004, m['seal'], parent, n)


def quarter(h, tag, door, fixed, m):
  def split(t):
    return B + 0.075 * t

  def inner(t):
    return ridge(t) + mix(A - COWL, 0.055, t)

  def trailing(t):
    return mix(1.420, 1.298, t) + 0.051 * sin(pi * t)

  def panel(first, last):
    return lambda u, t, d=0: post(mix(first(t), last(t), u), t, h, d)

  across, heights = span(0, 1, 12), span(0, 1, 36)
  normal = (h, 0.35, 0)
  grid('FrontPost' + tag, panel(ridge, inner), across, heights, m['coat'], fixed, normal)
  grid(
    'Sail' + tag,
    panel(trailing, lambda t: ridge(t, True)),
    across,
    heights,
    m['coat'],
    fixed,
    normal,
  )
  grid(
    'Pillar' + tag,
    panel(lambda t: split(t) - 0.026, lambda t: split(t) + 0.029),
    across,
    heights,
    m['seal'],
    fixed,
    normal,
  )
  for suffix, a, b, part, glass in [
    ('Door', inner, lambda t: split(t) - 0.026, door, m['sideglass']),
    ('Quarter', lambda t: split(t) + 0.029, trailing, fixed, m['rear']),
  ]:
    fn = panel(a, b)
    window(
      suffix + 'Glass' + tag,
      fn,
      normal,
      glass,
      part,
      m,
      (0, 1, 0, 1),
      (0.014, 0.983, 0.031, 0.943),
      (0.024, 0.976, 0.047, 0.928),
      8 if suffix == 'Door' else 6,
      24,
      0.008,
    )
    for name, y, radius, mat in [('Drip', 0.983, 0.011, 'coat'), ('Wipe', 0.012, 0.009, 'seal')]:
      rail(suffix + name + tag, [fn(t, y, 0.003) for t in span(0, 1, 38)], radius, m[mat], part)
  rail('Cant' + tag, [capping(h, z) for z in span(HEADER, HINGE, 56)], 0.013, m['coat'], fixed)


def upper_hatch(m, hatch):
  rear = lambda u, t, d=0: screen(u, t, d, True)
  window(
    'Liftback',
    rear,
    (0, 0.5, 1),
    m['rear'],
    hatch,
    m,
    (-1, 1, 0, 1),
    (-0.906, 0.906, 0.068, 0.920),
    (-0.871, 0.871, 0.108, 0.887),
    7,
    34,
    0.005,
  )
  for i in range(9):
    t = 0.181 + 0.074 * i
    rail(
      'Heater' + str(i),
      [rear(u, t, -0.0043) for u in span(-0.811, 0.811, 24)],
      0.00052,
      m['heater'],
      hatch,
      steps=5,
    )
  ellipse(
    'RearPivot',
    rear(-0.042, 0.135, 0.012),
    (0.020, 0.014, 0.017),
    m['seal'],
    hatch,
    steps=20,
    rings=10,
  )
  rail(
    'GateArm',
    [rear(-0.042 - t * 0.303, 0.143 - 0.012 * t, 0.022) for t in span(0, 1, 9)],
    0.0051,
    m['seal'],
    hatch,
  )
  rail(
    'GateBlade', [rear(u, 0.138, 0.016) for u in span(-0.670, -0.157, 18)], 0.006, m['seal'], hatch
  )
  rail(
    'GateBladeCrown',
    [rear(u, 0.142, 0.025) for u in span(-0.637, -0.167, 18)],
    0.0021,
    m['trim'],
    hatch,
  )

  # The shallow overhang is folded down at its ends, clear of the glass.
  def wing(u, station):
    dz, dy = station
    x, y, z = capping(u, HINGE)
    return (x * 1.024, y + dy - 0.15 * dz - 0.023 * u**8, z + dz * (1 - 0.33 * u**4))

  profile = [
    (-0.036, 0.000),
    (-0.029, 0.005),
    (0.004, 0.009),
    (0.089, 0.014),
    (0.127, 0.011),
    (0.135, 0.007),
    (0.134, 0.002),
    (0.116, -0.007),
    (0.058, -0.022),
    (-0.015, -0.028),
    (-0.034, -0.009),
    (-0.036, 0.000),
  ]
  grid('RoofLip', wing, span(-1, 1, 52), profile, m['coat'], hatch, (0, 0.5, 1))
  for h, tag in SIDES:
    pts = [wing(h, p) for p in profile[:-1]]
    face = list(range(len(pts)))
    mesh('EndCap' + tag, pts, [face if h < 0 else face[::-1]], m['coat'], hatch)
  rail(
    'LipRubber',
    [wing(u, (0.065, -0.023)) for u in span(-0.927, 0.927, 38)],
    0.005,
    m['seal'],
    hatch,
  )


def greenhouse(m, parent, doors, hatch):
  fixed = mount('Greenhouse', parent=parent)
  grid('Canopy', capping, span(-1, 1, 40), span(HEADER, HINGE, 55), m['coat'], fixed, (0, 1, 0))
  window(
    'Windscreen',
    screen,
    (0, 1, -1),
    m['screen'],
    fixed,
    m,
    (-1, 1, 0, 1),
    (-0.964, 0.964, 0.049, 0.961),
    (-0.944, 0.944, 0.062, 0.947),
    11,
    36,
    0.004,
  )
  for h, tag in SIDES:
    quarter(h, tag, doors[tag], fixed, m)
    rail('GlassStile' + tag, [screen(h, t) for t in span(0, 1, 32)], 0.010, m['coat'], fixed)
    rail(
      'BacklightStile' + tag,
      [screen(h, t, 0, True) for t in span(0, 1, 32)],
      0.009,
      m['coat'],
      hatch,
    )
  upper_hatch(m, hatch)
