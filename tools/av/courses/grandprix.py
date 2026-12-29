"""Open concrete terraces, timing booth, field lighting and corner workers' post."""

from forms import Part

stone = 0xA69F94
soot = 0x464A4A
tread = 0xBEB8A6
basalt = 0x707678
zinc = 0x929FA6
paint = 0xDBD9C8
guard = 0x333F42
russet = 0xA7462E
rubber = 0x1F2629
amber = 0xF5B762


def terrace():
  p, q, end = Part('Tier'), Part('Aisle'), Part('Gable')

  def step(x, y, v, h, color, shade):
    p.plate((x, y, -3.2), (x, y, 3.2), (v, h, 3.2), (v, h, -3.2), color, shade)

  step(0, -6, 0, 1.56, basalt, [0.27, 0.27, 0.84, 0.84])
  step(-0.025, 1.56, -0.025, 1.71, tread, 1)
  step(-0.025, 1.71, 1.64, 1.71, stone, [1, 1, 0.61, 0.61])
  for i in range(14):
    x = 1.64 + i * 0.82
    h = 2.125 + i * 0.415
    step(x, h - 0.415, x, h - 0.059, stone, [0.52, 0.52, 0.82, 0.82])
    step(x, h - 0.059, x - 0.016, h, tread, 0.94)
    step(x - 0.016, h, x + 0.82, h, tread, [0.94, 0.94, 0.63, 0.63])
    p.cuboid((x + 0.797, h + 0.023, 0), (0.045, 0.043, 6.286), basalt)
    q.cuboid((x - 0.215, h - 0.292, 0), (0.434, 0.201, 1.42), tread)
    q.cuboid((x - 0.414, h - 0.182, 0), (0.053, 0.021, 1.42), amber)
    if i % 2 == 0:
      for z in (-0.73, 0.73):
        q.rod((x, h - 0.14, z), (x, h + 1, z), 0.035, 0.033, zinc, 6)
        q.rod((x, h + 1, z), (x + 1.64, h + 1.83, z), 0.032, 0.032, paint, 6)
  for z in (-0.73, 0.73):
    q.rod((13.12, 7.48, z), (13.12, 8.94, z), 0.035, 0.033, zinc, 6)
  step(13.12, 7.52, 14.58, 7.52, stone, 0.85)
  step(14.58, 7.52, 14.58, -7, basalt, [1, 1, 0.23, 0.23])
  step(14.58, 7.52, 14.58, 8.02, stone, 1)
  step(14.58, 8.02, 14.58, 8.12, russet, 1)
  for x, h in [(0.11, 1.71), (14.46, 7.52)]:
    for z in (-3.16, 0):
      p.rod((x, h, z), (x, h + 1.09, z), 0.033, 0.035, guard, 6)
    for y in (0.52, 1.09):
      p.rod((x, h + y, -3.2), (x, h + y, 3.2), 0.027, 0.032, zinc, 6)
  end.plate(
    (0, -6, 0), (0, 1.86, 0), (14.58, 8.58, 0), (14.58, -6, 0), basalt, [0.22, 0.92, 1, 0.23]
  )
  for x in (0.24, 7.1, 14.26):
    h = 1.83 + 0.459 * x
    end.cuboid((x, (h - 5.9) * 0.5, 0), (0.36, h + 5.9, 0.22), stone)
  end.cuboid((7.28, -0.1, 0), (14.56, 0.35, 0.24), stone)
  end.rod((0, 1.94, 0), (14.67, 8.73, 0), 0.13, 0.13, stone, 7)
  return p, q, end


def commentary():
  p, g, l = Part('Lookout'), Part('BayGlass'), Part('Louvre')
  for z in (-2.18, 2.18):
    for x in (-1.5, 1.5):
      p.cuboid((x, -3.17, z), (0.24, 6.53, 0.3), basalt)
      p.cuboid((x, -6.26, z), (0.61, 0.49, 0.62), stone)
    p.rod((-1.5, -3.06, z), (1.5, -0.3, z), 0.081, 0.073, guard)
  p.cuboid((0, -0.11, 0), (4.51, 0.23, 5.98), soot)
  p.cuboid((0, 0.53, 0), (3.92, 1.08, 5.58), paint)
  p.cuboid((0, 0.83, 0), (4, 0.13, 5.64), russet)
  p.cuboid((0, 1.01, 0), (4.08, 0.124, 5.77), zinc)
  p.cuboid((1.9, 1.82, 0), (0.105, 1.68, 5.52), stone)
  for z in (-2.748, 2.748):
    g.plate(
      (-1.94, 1.04, z),
      (1.94, 1.04, z),
      (1.94, 2.61, z),
      (-2.22, 2.61, z),
      0x426277,
      [0.56, 0.35, 0.86, 1],
    )
    for x in (-1, 0, 1):
      p.cuboid((x, 1.82, z), (0.054, 1.59, 0.096), paint)
    p.rod((1.89, 2.64, z), (2.24, 3.55, z), 0.058, 0.043, zinc)
  for j in range(7):
    z = -2.745 + j * 0.915
    p.rod((-1.965, 1.02, z), (-2.245, 2.61, z), 0.042, 0.046, guard, 5)
    if j < 6:
      g.plate(
        (-1.94, 1.04, z),
        (-1.94, 1.04, z + 0.915),
        (-2.22, 2.62, z + 0.915),
        (-2.22, 2.62, z),
        0x4A6880,
        [0.37, 0.34, 0.99, 0.81],
      )
      l.cuboid((-2.244, 2.603, z + 0.46), (0.042, 0.066, 0.61), 0xFBE6C3)
  for x, y, w, h, c in [
    (0, 2.76, 5.46, 0.28, soot),
    (-0.09, 2.93, 5.7, 0.22, paint),
    (0.01, 3.13, 5.38, 0.22, russet),
  ]:
    p.cuboid((x, y, 0), (w, h, 6.19), c)
  p.rod((0.92, 3.11, -1.89), (0.92, 6.89, -1.89), 0.088, 0.028, zinc, 7, caps=True)
  for y in (5.9, 6.63):
    p.rod((0.56, y, -1.89), (1.34, y, -1.89), 0.028, 0.032, soot, 6)
  return p, g, l


def corner():
  p, g, l = Part('Post'), Part('Screen'), Part('TaskLight')
  p.cuboid((0, -1.31, 0), (2.91, 3.21, 4.39), basalt)
  p.cuboid((0, 0.37, 0), (3.17, 0.21, 4.73), tread)
  for z in (-2.09, 2.09):
    for x in (-1.28, 1.28):
      p.cuboid((x, 1.64, z), (0.12, 2.52, 0.15), paint)
    p.cuboid((0, 0.981, z), (2.59, 1.01, 0.072), zinc)
    g.plate(
      (-1.26, 1.48, z),
      (1.27, 1.48, z),
      (1.27, 2.76, z),
      (-1.26, 2.76, z),
      0x354958,
      [0.83, 0.62, 0.24, 0.38],
    )
    p.cuboid((-1.46, 0.53, z * 0.796), (0.36, 0.13, 0.75), soot)
    p.cuboid((-1.52, 0.947, z * 0.796), (0.08, 0.74, 0.023), zinc)
    for t in (-0.17, 0.17):
      p.rod(
        (-1.494, 0.58, z * 0.796 + t),
        (-1.494, 1.12, z * 0.796 + t),
        0.101,
        0.101,
        0xBB3828,
        7,
        caps=True,
      )
      p.rod((-1.494, 1.12, z * 0.796 + t), (-1.494, 1.22, z * 0.796 + t), 0.04, 0.049, soot, 5)
  p.cuboid((1.29, 1.52, 0), (0.09, 2.42, 4.19), guard)
  p.cuboid((-1.29, 0.87, 0), (0.132, 0.87, 4.18), paint)
  p.cuboid((-1.29, 1.36, 0), (0.45, 0.13, 4.18), russet)
  for k in range(7):
    z = -1.4 + 0.106 * k
    p.rod((-1.11, 1.42, z), (-0.92, 2.19, z), 0.036, 0.041, tread, 5)
    p.cuboid((-0.98, 1.93, z), (0.19, 0.44, 0.091), [0xDA3321, 0x334EB3, 0x239561, 0xE7B836][k % 4])
  p.cuboid((0, 2.83, 0), (3.58, 0.17, 4.96), guard)
  p.cuboid((0, 2.968, 0), (3.59, 0.17, 4.97), zinc)
  p.cuboid((-1.7, 2.87, 0), (0.294, 0.22, 5), russet)
  l.cuboid((-1.61, 2.713, 0), (0.11, 0.088, 2.38), 0xFFF0D5)
  return p, g, l


def poles():
  p, l = Part('Mast'), Part('Reflectors')
  p.cuboid((0, -0.78, 0), (1.29, 2.64, 1.29), basalt)
  p.rod((0, 0.42, 0), (0, 13.8, 0), 0.245, 0.125, zinc, 8)
  p.rod((0, 0, 0), (0, 0.94, 0), 0.35, 0.31, guard, 8, caps=True)
  for y in (12.72, 13.49):
    p.cuboid((0, y, 0), (0.33, 0.2, 2.82), guard)
    for z in (-0.94, 0, 0.94):
      p.cuboid((-0.29, y + 0.13, z), (0.36, 0.45, 0.742), basalt)
      p.plate(
        (-0.36, y + 0.38, z - 0.396),
        (-0.36, y + 0.38, z + 0.396),
        (-0.79, y + 0.18, z + 0.396),
        (-0.79, y + 0.18, z - 0.396),
        soot,
      )
      l.plate(
        (-0.468, y - 0.14, z - 0.323),
        (-0.468, y - 0.14, z + 0.323),
        (-0.772, y + 0.18, z + 0.323),
        (-0.772, y + 0.18, z - 0.323),
        0xFFF4DE,
      )
  return p, l


def components():
  yield terrace(), (0, 0, 0)
  yield commentary(), (0, 0, 10)
  yield corner(), (0, 0, -10)
  yield poles(), (-6, 0, 0)


def exhibit(place):
  for i in (-1, 0, 1):
    place('Tier', 0, 0, 6.4 * i)
  place('Aisle')
  place('Gable', 0, 0, 9.6)
  place('Lookout BayGlass Louvre', 11.42, 8.72, -4.9)
  place('Post Screen TaskLight', -6.43, 1.68, 5.41)
  place('Mast Reflectors', -3.21, 1.67, -9.1)
  return (-34, -44, 19.3), (2, -1, 4.1)
