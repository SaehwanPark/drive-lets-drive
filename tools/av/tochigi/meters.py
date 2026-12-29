"""Early domestic six-gauge cluster. Revolutions are left of speed."""

from math import cos, radians, sin

from kit import block, lathe, material, mesh, mount
from profiles import samples
from stencil import Ink


def disk(node, key, x, y, r, m):
  lathe(
    'Rim' + key,
    [(-0.021, r), (-0.007, r), (-0.004, r - 0.002), (-0.006, r - 0.003), (-0.021, r - 0.003)],
    m['black'],
    node,
    axis=2,
    center=(x, y, 0),
    steps=64,
  )
  lathe(
    'Face' + key,
    [(-0.019, 0.0005), (-0.019, r - 0.001), (-0.012, r - 0.001), (-0.012, 0.0005)],
    m['card'],
    node,
    axis=2,
    center=(x, y, 0),
    steps=68,
  )


def gauge(node, m, tach):
  x = -0.063 if tach else 0.063
  label = 'EngineSpeed' if tach else 'RoadSpeed'
  disk(node, label, x, 0, 0.062, m)
  a = radians(226)
  turn = radians(259)
  ink = Ink(-0.0104)
  stripe = Ink(-0.011)

  def at(radius, i):
    angle = a - turn * i / 90
    return x + radius * cos(angle), radius * sin(angle)

  if tach:
    for i in samples(80, 90, 40):
      stripe.line(at(0.0569, i), at(0.051, i), 0.00143)
    stripe.apply('WarningBand', m['vermilion'], node)
  for i in range(91):
    full = i % 10 == 0
    half = i % 5 == 0
    ink.line(
      at(0.057, i),
      at(0.0505 if full else 0.0527 if half else 0.0542, i),
      0.0011 if half else 0.00064,
    )
    if full:
      u, v = at(0.0432, i)
      ink.text(
        str(i // 10 if tach else i * 2),
        u,
        v,
        0.00856 if tach else 0.00732,
        aspect=0.737 if tach else 0.602,
        slope=0.089,
        weight=0.124,
        tracking=0.293,
      )
  ink.text('X1000R/MIN' if tach else 'KM/H', x, -0.039, 0.00384, aspect=0.627)
  ink.apply('Silk' + label, m['scale'], node)
  p = mount(label, (x, 0, -0.007), node)
  p['start'] = a
  p['sweep'] = turn * (1 if tach else 320 / 180)
  p['limitFraction'] = 1 if tach else 180 / 320
  p['windowX'] = x * 1000
  p['windowY'] = -18.5
  p.rotation_euler.y = -a
  mesh(
    'Needle' + label,
    [(-0.01, -0.002, 0), (0.053, -0.00071, 0), (0.053, 0.00071, 0), (-0.01, 0.002, 0)],
    [(0, 1, 2, 3)],
    m['vermilion'],
    p,
  )
  lathe(
    'Pivot' + label,
    [(-0.001, 0.0003), (-0.001, 0.0059), (0.002, 0.0056), (0.003, 0.003), (0.003, 0.0003)],
    m['seat'],
    p,
    axis=2,
    steps=28,
  )
  block('Window' + label, (x, -0.0185, -0.0042), (0.048, 0.0192, 0.0032), m['gasket'], node, 0.0011)


def small(node, m, s, name, y, mark, unit, angle):
  x = s * 0.151
  disk(node, name, x, y, 0.0262, m)
  ink = Ink(-0.01)
  needle = Ink(-0.008)

  def at(r, a):
    a = radians(a if s > 0 else 180 - a)
    return x + r * cos(a), y + r * sin(a)

  for i in range(13):
    a = 40 + 100 * i / 12
    ink.line(
      at(0.023, a), at(0.0182 if i % 3 == 0 else 0.0204, a), 0.001 if i % 3 == 0 else 0.00071
    )
    if i % 6 == 0:
      u, v = at(0.0137, a)
      ink.text(mark[i // 6], u, v, 0.0042)
  ink.text(unit, x, y - 0.0121, 0.00441)
  ink.apply(name + 'Print', m['scale'], node)
  needle.line((x, y), at(0.022, angle), 0.0014)
  needle.apply(name + 'Datum', m['vermilion'], node)


def build(cabin, ref, m):
  m.update(
    card=material('GraphiteCard', 0x191715, 0.716, 0.02, 0x100E0E),
    scale=material('WarmIvory', 0xF6E7CA, 0.589, 0.024, 0xC75B26),
    vermilion=material('Tangerine', 0xEE3C1B, 0.411, 0.02, 0xEB2510),
  )
  dial = mount('DialMount', (0.344 - ref[0], 0.658 - ref[1], -0.654 - ref[2]), cabin)
  dial.rotation_euler.x = -0.19
  block('BackingPlate', (0, 0, -0.038), (0.384, 0.146, 0.035), m['gasket'], dial, 0.016)
  block('GearWindow', (0, -0.001, -0.0037), (0.019, 0.029, 0.0046), m['soot'], dial, 0.002)
  for rev in [True, False]:
    gauge(dial, m, rev)
  small(dial, m, -1, 'Coolant', 0.019, 'C/H', 'TEMP', 86)
  small(dial, m, -1, 'Pressure', -0.034, '048', 'OIL', 93)
  small(dial, m, 1, 'Petrol', 0.019, 'F/E', 'FUEL', 69)
  small(dial, m, 1, 'Voltage', -0.034, ['18', '12', '8'], 'V', 81)
