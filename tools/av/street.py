"""Street-car tooling. Vehicle-specific sections run from nose to tail.
All points are in the artist's road frame. The body mount restores chassis space.
"""

from math import cos, sin, tau, pi, copysign
from kit import block, rail, sheet, lathe
from surface import curve, steps, mix, well
from arches import HANDS, canopy
from welting import bead


def hull(spec, p, m, stations, *, floor=0.137, bow=0.109, flare=0.021, swage=0.51, waist=0.019, ridge=0.76):
  # Longitudinal stations specify outer half width, centre height, fender
  # crown and the crease where the upper surface meets the vertical panel.
  profile = curve(stations)
  wheels = spec['wheels']
  front, rear = (wheels[i]['center'][2] for i in (0, 2))
  radius = wheels[0]['radius']
  lip = radius + 0.046
  centre = radius + 0.021
  ends = stations[0][0], stations[-1][0]

  def tuck(z):
    return bow * (max(0, 1 - (z - ends[0]) / 0.411) ** 2 - max(0, 1 - (ends[1] - z) / 0.407) ** 2)

  def deck(h, u, z, lift=0):
    w, c, b, y = profile(z)
    # Low valley between the front fenders and a rolled shoulder. Avoid
    # a crease at the symmetry plane or a straight diagonal at the corners.
    flat = m.get('valley', 0) * max(0, min(1, (-z - 0.6) / 0.72))
    q = min(1, max(0, (u - flat) / (ridge - flat)))
    v = max(0, (u - ridge) / (1 - ridge))
    height = mix(c, b, q * q * (3 - 2 * q)) - (b - y) * (1 - (1 - v**2) ** 0.67)
    return h * w * u, height + lift, z + tuck(z) * u**4

  def panel(h, y, z, extra=0):
    w, _, _, edge = profile(z)
    a = max(0, min(1, (edge - y) / (edge - floor)))
    d = min(abs(z - front), abs(z - rear))
    distance = (d * d + max(0, y - centre) ** 2) ** 0.5 - lip
    shoulder = flare * max(0, 1 - abs(distance - 0.01) / 0.097) ** 2
    sill = waist * (y - swage) ** 2 * 3
    return h * (w + extra + shoulder + (a**0.5 - a) * 0.086 - a**4 * 0.063 - sill * a), y, z + tuck(z)

  def face(direction, x, y, off=0):
    end = ends[int(direction > 0)]
    w = profile(end)[0]
    u = abs(x) / w
    return x, y, end + tuck(end) * u**4 + direction * off

  for h, k in HANDS:
    zs = set(steps(148, *ends))
    for i, c in enumerate((front, rear)):
      samples = [c - lip - 0.023] + [c - lip * cos(a) for a in steps(76, 0, pi)] + [c + lip + 0.023]
      zs.update(samples)
      path = [panel(h, well(z, (c,), lip, floor, centre), z) for z in samples]
      if m.get('mould'):
        inner = [(h * 0.46, min(y, deck(h, 0.46 / profile(z)[0], z)[1] - 0.019), z) for _, y, z in path]
        sheet('Lining' + k + str(i), list(zip(path, inner)), m['gasket'], p, flip=h > 0)
        sheet(
          'Backing' + k + str(i),
          [[pt, (x, floor - 0.006, z)] for pt in inner for x, _, z in [pt]],
          m['gasket'],
          p,
          flip=h < 0,
        )
      else:
        sheet(
          'Lining' + k + str(i),
          [[pt, (h * 0.46, y, z)] for pt in path for _, y, z in [pt]],
          m['gasket'],
          p,
          flip=h > 0,
        )
      if m.get('closure') and not m.get('mould'):
        block(
          'Backwall' + k + str(i),
          (h * 0.447, (centre + lip + floor) / 2, c),
          (0.03, centre + lip - floor, 2 * lip + 0.105),
          m['gasket'],
          p,
          0.01,
        )
      rail('Hem' + k + str(i), path, 0.006, m['coat'], p)
    ordered = []
    for z in sorted(zs):
      if not ordered or z > ordered[-1] + 0.000036:
        ordered.append(z)
    skirt = []
    for z in ordered:
      start = well(z, (front, rear), lip, floor, centre)
      edge = profile(z)[-1]
      assert edge > start + 0.002, (k, z, edge, start)
      skirt.append([panel(h, y, z) for y in steps(26, start, edge)])
    sheet('Wing' + k, skirt, m['coat'], p, flip=h < 0)
    if 'opening' in m:
      # For an open roof carry the lip down into the tub. The belt line
      # stays intact without running painted bonnet metal through a seat.
      start, end, half = m['opening']
      for tag, a, b, inside in [
        ('Cowl', ends[0], start, 0),
        ('Shoulder', start, end, half),
        ('Shelf', end, ends[1], 0),
      ]:
        levels = [a] + [z for z in ordered if a < z < b] + [b]
        grid = [[deck(h, u, z) for u in steps(44, inside / profile(z)[0], 1)] for z in levels]
        sheet(tag + k, grid, m['coat'], p, flip=h > 0)
        if inside:
          rim = [row[0] for row in grid]
          rail('SillSeal' + k, rim, 0.018, m['seal'], p)
          sheet('InnerDoor' + k, [[(x, 0.221, z), (x, y, z)] for x, y, z in rim], m['seat'], p, flip=h > 0)
    else:
      sheet('Shoulder' + k, [[deck(h, u, z) for u in steps(44)] for z in ordered], m['coat'], p, flip=h > 0)
    for i, z in enumerate(ends):
      w, _, _, edge = profile(z)
      rows = []
      for v in steps(26):
        offset = abs(panel(h, mix(floor, edge, v), z)[0]) - w
        row = []
        for u in steps(44):
          x, y, q = deck(h, u, z)
          row.append((x + h * offset * u**4, mix(floor, y, v), q))
        rows.append(row)
      sheet('Apron' + k + str(i), rows, m['coat'], p, flip=(i == 0) == (h > 0))
  block(
    'Floor', (0, floor + 0.02, sum(ends) / 2), (0.888, 0.065, ends[1] - ends[0] - 0.2), m['seal'], p, 0.018
  )
  return panel, deck, face


def greenhouse(p, m, roof, foot, spans, cuts, gutter=0.015):
  a, b, c, d = cuts
  canopy(
    p,
    {**m, 'edging': bead},
    roof,
    foot,
    [],
    spans,
    [(a, b, 'glass'), (b, c, 'coat'), (c, d, 'glass')],
    railwidth=gutter,
  )


def lens(
  name,
  p,
  at,
  direction,
  x,
  y,
  w,
  h,
  material,
  *,
  exp=0.46,
  skew=0,
  lift=0.007,
  rim=None,
  bevel=0.012,
  slope=0,
):
  # Sample a superellipse radially, using a concentric perimeter. The edge
  # can follow a rising belt line or lean across the nose independently.
  def power(u):
    return copysign(abs(u) ** exp, u)

  def pt(a, r):
    dx, dy = power(cos(a)) * r, power(sin(a)) * r
    return at(direction, x + w * dx + slope * dy, y + h * dy + skew * dx, lift + bevel * (1 - r**3))

  grid = [[pt(a, r) for a in steps(64, 0, tau)[:-1]] for r in steps(12, 0.003, 1)]
  sheet(name, grid, material, p, wrap=True, flip=direction > 0)
  if rim:
    rail(name + 'Bezel', grid[-1] + grid[-1][:1], rim[0], rim[1], p)


def barrel(label, p, m, x, y, z, r):
  lathe(
    label,
    [
      (-0.115, r),
      (-0.011, r + 0.004),
      (0.002, r),
      (0.004, r - 0.004),
      (-0.081, r - 0.005),
      (-0.084, 0.001),
    ],
    m['dark'],
    p,
    axis=2,
    center=(x, y, z),
  )
  lathe(
    label + 'Shade',
    [(-0.016, 0.001), (-0.016, r - 0.004), (-0.012, r - 0.004), (-0.012, 0.001)],
    m['gasket'],
    p,
    axis=2,
    center=(x, y, z),
  )


def registration(p, m, end, y):
  block('PlatePad', (0, y, end - 0.018), (0.433, 0.202, 0.047), m['seal'], p, 0.021)
  block('Registration', (0, y, end + 0.005), (0.352, 0.158, 0.009), m['disc'], p, 0.004)


def bumper(p, m, sign, length, width, wrap, sections):
  # Full wraparound beam. Bands follow the transverse profile even at
  # the corners, so trim and recessed lamps do not float in front of it.
  profile = curve([(y, inset) for y, inset, _ in sections])

  def at(direction, x, y, off):
    pocket = 0
    if sign > 0 and m.get('platePocket'):
      pocket = (
        0.048 * min(1, max(0, (0.27 - abs(x)) / 0.056)) * min(1, max(0, (0.147 - abs(y - 0.441)) / 0.039))
      )
    side = abs(x)
    if sign > 0 and m.get('shelf'):
      # Nearly planar section behind the plate, blended into the corners.
      shoulder = 0.291 if m['shelf'] == 'curve' else 0.364
      side = width * max(0, side - shoulder) / (width - shoulder)
    return x, y, sign * (length - profile(y)[0] - wrap * (side / width) ** 4 - pocket + off)

  trim = m.get('stopAt') if sign < 0 else None

  def depth(y):
    if trim == 'short':
      return 0.074
    if trim == 'bias':
      return 0.041 + 0.11 * max(0, 1 - (y - 0.13) / 0.382)
    return 0.218

  for i, ((start, _, key), (end, _, _)) in enumerate(zip(sections, sections[1:])):
    grid = [[at(sign, x, y, 0) for x in steps(80, -width, width)] for y in steps(5, start, end)]
    sheet('Valance' + str(sign) + 'Line' + str(i), grid, m[key], p, flip=sign < 0)
  for high in [0, -1]:
    y = sections[high][0]
    sheet(
      'BeamLip' + str(sign) + str(high),
      [
        [at(sign, x, y, 0) for x in steps(80, -width, width)],
        [
          at(sign, x * (1 - 0.052 / width if trim else 0.975), y, -depth(y) if trim else -0.214)
          for x in steps(80, -width, width)
        ],
      ],
      m['coat' if high else 'seal'],
      p,
      flip=(sign < 0) == (high != 0),
    )
  for h, k in HANDS:
    x = width * h
    ys = steps(60, sections[0][0], sections[-1][0])
    if m.get('round'):
      # Tangent returns join the bumper to the quarter-panel ahead of
      # the wheel arch. Continue the horizontal insert around the corner.
      for j, ((low, _, shader), (high, _, _)) in enumerate(zip(sections, sections[1:])):
        rows = []
        for y in steps(6, low, high):
          a, b, c = at(sign, x, y, 0)
          rows.append(
            [(a + h * (0.015 * sin(pi * t) - 0.052 * t * t), b, c - sign * depth(y) * t) for t in steps(12)]
          )
        sheet('Corner' + str(sign) + k + str(j), rows, m[shader], p, flip=h != sign)
    else:
      sheet(
        'Wrap' + str(sign) + k,
        [
          [
            at(sign, x, y, 0),
            at(sign, x * (1 - 0.052 / width if trim else 0.975), y, -depth(y) if trim else -0.214),
          ]
          for y in ys
        ],
        m['coat'],
        p,
        flip=h != sign,
      )
  return at


def stitch(name, panel, p, m, h, path, r=0.0027, shader='gasket', lift=0.002):
  line = []
  for (y, z), (b, c) in zip(path, path[1:]):
    for t in steps(max(2, round(((y - b) ** 2 + (z - c) ** 2) ** 0.5 / 0.023)))[:-1]:
      line.append(panel(h, mix(y, b, t), mix(z, c, t), lift))
  line.append(panel(h, *path[-1], lift))
  rail(name, line, r, m[shader], p, steps=8)


def mirrors(p, m, h, k, x, y, z, scale, finish='coat'):
  block(
    'Arm' + k, (h * (x - 0.101), y - 0.036, z), (0.147, 0.055, 0.101), m['seal'], p, 0.023, (0, 0.26 * h, 0)
  )
  block(
    'MirrorShell' + k,
    (h * x, y, z),
    (0.195 * scale, 0.116 * scale, 0.142 * scale),
    m[finish],
    p,
    0.046 * scale,
    (0, 0.18 * h, 0),
  )
  for j in range(2):
    block(
      'MirrorFace' + k + str(j),
      (h * (x + 0.009), y, z + 0.061 * scale + j * 0.004),
      ((0.159 - j * 0.017) * scale, (0.091 - 0.015 * j) * scale, 0.02),
      m['foil' if j else 'seal'],
      p,
      0.009,
      (0, 0.18 * h, 0),
    )


def wiper(p, m, tag, tip, elbow, foot):
  rail('WiperArm' + tag, [foot, elbow], 0.005, m['seal'], p)
  d = [(a - b) for a, b in zip(tip, elbow)]
  rail(
    'WiperRubber' + tag, [tip, elbow, tuple(b - 0.83 * a for a, b in zip(d, elbow))], 0.009, m['gasket'], p
  )


class Surround:
  continuous = True

  def __init__(self, lean, finish):
    self.lean = lean
    self.finish = finish

  def side(self, p, m, x, s, k):
    spine = [
      (x - s * dx, y, z * self.lean)
      for dx, y, z in [
        (0.206, 0.147, 0.217),
        (0.19, 0.147, -0.122),
        (0.151, 0.061, -0.339),
        (0.107, -0.077, -0.551),
        (0.047, -0.253, -0.802),
        (0.032, -0.385, -0.934),
      ]
    ]
    rail('Stanchion' + k, spine, 0.038, m[self.finish], p, steps=20)
    rail('InnerEdge' + k, [(u - s * 0.029, v - 0.012, z + 0.021) for u, v, z in spine], 0.009, m['seal'], p)
    rail('Weather' + k, [(u - s * 0.01, v - 0.027, z + 0.023) for u, v, z in spine], 0.004, m['trim'], p)
    block('Cap' + k, (x - 0.054 * s, -0.326, -0.788), (0.154, 0.118, 0.284), m[self.finish], p, 0.044)


def column(group, distance, drop):
  upright = next(q for q in group.children if q.name == 'Column')
  upright.location.y = distance
  upright.location.z = -drop


def silencer(p, m, x, y, z, r):
  barrel('Exhaust', p, m, x, y, z, r)
  block('RearFloor', (0, 0.197, z - 0.302), (1.279, 0.14, 0.47), m['liner'], p, 0.056)
  block('Box', (x, y + 0.065, z - 0.171), (0.233, 0.152, 0.183), m['dark'], p, 0.062)
  lathe(
    'Flange',
    [(-0.09, r * 0.92), (-0.068, r * 1.27), (-0.052, r * 1.27), (-0.045, r * 0.96)],
    m['trim'],
    p,
    axis=2,
    center=(x, y, z),
  )


def turnback(p, m, h, k, at, panel, start, ending, corner, low, high, amber):
  # Tangent joins from a transverse light to the quarter panel. Extrude
  # the upper and lower rims to the return instead of joining point lights.
  def path(y, t, offset):
    a = at(1, h * start, y, 0.024)
    b = at(1, h * (start + 0.08), y, 0.031)
    x, _, z = panel(h, y, corner, 0.013)
    out = panel(h, y, ending + abs((y - (high + low) * 0.5) / (high - low)) ** 2 * 0.107, 0.01)
    zz = min(z, out[-1] + 0.048)
    f = curve(
      [
        (0, abs(a[0]), a[2]),
        (0.31, abs(b[0]), b[2]),
        (0.635, abs(x) + 0.012, z),
        (0.83, abs(out[0]) + 0.003, zz),
        (1, abs(out[0]), out[2]),
      ]
    )
    width, d = f(t)
    return h * (width + offset * t), y, d + offset * (1 - t)

  rows = (
    [
      (0, 0.065, 'gasket'),
      (0.065, 0.501, 'lacquer'),
      (0.501, 0.544, 'seal'),
      (0.544, 0.931, 'signal'),
      (0.931, 1, 'gasket'),
    ]
    if amber
    else [(0, 0.1, 'seal'), (0.1, 0.86, 'lacquer'), (0.86, 1, 'seal')]
  )
  for j, (a, b, mat) in enumerate(rows):
    sheet(
      'ReturnLens' + k + str(j),
      [[path(mix(low, high, q), t, 0) for t in steps(31)] for q in steps(6, a, b)],
      m[mat],
      p,
      flip=h < 0,
    )
  for j, q in enumerate([0, 0.257, 0.735, 1]):
    rail(
      'Vane' + k + str(j),
      [path(mix(low, high, q), t, 0.002) for t in steps(30)],
      0.002,
      m['seal' if j in (0, 3) else 'lacquer'],
      p,
    )
  for j, y in enumerate([low, high]):
    sheet(
      'Roll' + k + str(j),
      [[path(y, t, r) for t in steps(31)] for r in [0, -0.046]],
      m['seal'],
      p,
      flip=(h < 0) == bool(j),
    )
  sheet(
    'Tab' + k, [[path(y, 1, r) for r in [-0.027, 0]] for y in steps(8, low, high)], m['seal'], p, flip=h > 0
  )


def overhang(spec, p, wide):
  """Blend the exposed skin to the physical end planes and roof datum.
  The camera, running gear, wells, driver and cabin are separate objects.
  """
  import bpy

  bpy.context.view_layer.update()
  shell = [
    (o.data, p.matrix_world.inverted() @ o.matrix_world) for o in p.children_recursive if o.type == 'MESH'
  ]
  limits = [o @ v.co for data, o in shell for v in data.vertices]
  nose = max(q.y for q in limits)
  back = max(-q.y for q in limits)
  roof = max(q.z for q in limits)
  length = spec['halfLength']

  def tuck(q, a, b, reach):
    t = max(0, (q - a + reach) / reach)
    return q + (b - a) * t * t * (3 - 2 * t)

  reach = 0.414 if wide else 0.176
  for data, transform in shell:
    inv = transform.inverted()
    for v in data.vertices:
      q = transform @ v.co
      if q.y > nose - reach:
        q.y = tuck(q.y, nose, length, reach)
      elif q.y < reach - back:
        q.y = -tuck(-q.y, back, length, reach)
      elif q.z < roof - 0.306:
        continue
      q.z = tuck(q.z, roof, spec['height'], 0.306 if wide else 0.121)
      v.co = inv @ q
    data.update()
