"""Plate arches, rolled door edges and sculpted side intakes."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth

from .skin import BACK, FRONT, chute, line, port, seam


def panel(name, s, low, high, front, back, mat, node, *, free=False, count=18):
  # Boundary heights use the local shoulder and sill at the interpolated
  # longitudinal station. The two door edges follow their own shut lines.
  rows = []
  for u in samples(0, 1, count):
    row = []
    for t in (
      samples(0, 0.69, 17)[:-1]
      + samples(0.69, 0.93, 16)[:-1]
      + [0.93, 0.961, 0.982, 0.994, 0.999, 1]
    ):
      z = 0
      for _ in range(4):
        y = mix(low(z), high(z), t)
        z = mix(front(y), back(y), u)
      row.append(port(s, mix(low(z), high(z), t), z, free))
    rows.append(row)
  sheet(name, rows, mat, node, flip=s < 0)
  return rows


def arch(s, lab, front, node, m):
  zc = -1.265 if front else 1.265
  cy = 0.301 if front else 0.319
  rw = 0.352 if front else 0.36
  rh = 0.355 if front else 0.368
  prefix = ('Fore' if front else 'Aft') + lab
  path = []
  for a in samples(-pi / 2, pi / 2, 56):
    z = zc + rw * sin(a)
    y = cy + rh * cos(a)
    path.append((z, y))
  rows = []
  for z, y in path:
    crown = line(z)[1]
    rows.append(
      [
        port(s, mix(y, crown, t), z)
        for t in samples(0, 0.85, 17)[:-1] + [0.85, 0.915, 0.956, 0.981, 0.993, 0.999, 1]
      ]
    )
  sheet('Upper' + prefix, rows, m['coat'], node, flip=s < 0)
  lower = [(path[0][0], line(path[0][0])[2])] + path + [(path[-1][0], line(path[-1][0])[2])]
  folded = []
  well = []
  for z, y in lower:
    x = port(1, y, z)[0]
    dy = max(0, (y - cy) / rh)
    dz = (z - zc) / rw
    folded.append(
      [
        (s * (x + dx), y + dy * h, z + dz * h)
        for dx, h in [
          (-0.021, 0.008),
          (-0.004, 0.0005),
          (0.0006, 0.0007),
          (0.0018, 0.002),
          (0.0019, 0.004),
          (0.0004, 0.008),
          (-0.001, 0.011),
        ]
      ]
    )
    well.append(
      [
        (s * (x - 0.02), y + dy * 0.008, z + dz * 0.008),
        (s * 0.64, y + dy * 0.006, z + dz * 0.006),
        (s * 0.462, y, z),
      ]
    )
  sheet('Lip' + prefix, folded, m['coat'], node, flip=s < 0)
  sheet('Mat' + prefix, well, m['liner'], node, flip=s > 0)
  strip = [[(s * 0.462, line(z)[2], z), (s * 0.462, y, z)] for z, y in path]
  sheet('Liner' + prefix, strip, m['soot'], node, flip=s < 0)
  return zc - rw, zc + rw


def pressed_door(s, lab, door, m):
  # Longitudinal samples at the return lips keep the reflection line
  # travelling around the opening as the panel swings out.
  def columns(z):
    lo, hi = chute(z)
    _, cap, base = line(z)
    return (
      samples(base, lo, 6)[:-1]
      + [
        lo + (hi - lo) * t
        for t in (
          0,
          0.018,
          0.043,
          0.075,
          0.106,
          0.13,
          0.15,
          0.21,
          0.38,
          0.55,
          0.7,
          0.82,
          0.9,
          0.917,
          0.938,
          0.959,
          0.979,
          0.991,
        )
      ]
      + [hi + (cap - hi) * t for t in (0, 0.117, 0.31, 0.58, 0.789, 0.912, 0.973, 0.994, 1)]
    )

  rows = []
  for u in samples(0, 1, 48):
    row = []
    for k in range(len(columns(0))):
      y = columns(0)[k]
      for _ in range(4):
        z = mix(seam(y, True), seam(y, False), u)
        y = columns(z)[k]
      row.append(port(s, y, z))
    rows.append(row)
  sheet('ValveDoor' + lab, rows, m['coat'], door, flip=s < 0)
  for j, edge in enumerate(
    [rows[0], rows[-1], [row[0] for row in rows], [row[-1] for row in rows]]
  ):
    inset = 0.705 if j != 1 else 0.698
    sheet(
      f'Hem{lab}{j}',
      [[p, (s * inset, p[1], p[2])] for p in edge],
      m['coat'] if j != 3 else m['gloss'],
      door,
      flip=(s > 0) == (j in (1, 2)),
    )
    if j != 3:
      rail(f'Jamb{lab}{j}', edge, 0.0034, m['gasket'], door, steps=7)
  # A concealed handle in the black pillar. The small round lock sits
  # in the painted shoulder slightly ahead of the shut line.
  x, y, z = port(s, 0.728, 0.445)
  for j, (r, mat) in enumerate(((0.014, 'dark'), (0.011, 'foil'), (0.004, 'black'))):
    lathe(
      f'Lock{lab}{j}',
      [
        (s * d, rr)
        for d, rr in [
          (-0.005, 0.0003),
          (-0.005, r),
          (0.002 + j * 0.0012, r),
          (0.002 + j * 0.0012, 0.0003),
        ]
      ],
      m[mat],
      door,
      center=(x, y, z),
      steps=20,
    )
  mount('PullPoint' + lab, (s * 0.799, 0.827, 0.418), door)


def intake(s, lab, back, parent, m):
  node = mount('Intake' + lab, parent=parent)
  base = lambda z: line(z)[2]
  top = lambda z: line(z)[1]
  lo = lambda z: chute(z)[0]
  hi = lambda z: chute(z)[1]
  fixed = lambda y: back
  start = lambda y: seam(y, False)
  end = lambda y: 0.712 + 0.045 * smooth((y - 0.383) / 0.295)
  panel('UpperDuct' + lab, s, hi, top, start, fixed, m['coat'], node, free=True)
  panel('LowerDuct' + lab, s, base, lo, start, fixed, m['coat'], node, free=True)
  panel('Pillar' + lab, s, lo, hi, end, fixed, m['coat'], node, free=True, count=10)
  wall = []
  mouth = []
  for t in samples(0, 1, 42):
    y = mix(lo(0.59), hi(0.599), t)
    z = seam(y, False)
    v = mix(lo(z), hi(z), t)
    a = port(s, v, z)
    zb = end(y) - 0.006 - 0.039 * (1 - smooth(t / 0.31)) - 0.016 * smooth((t - 0.82) / 0.18)
    b = port(s, mix(lo(zb), hi(zb), t), end(y), True)
    outer = (b[0], b[1], zb)
    mouth.append(outer)
    x, y, z0 = a
    spread = smooth(t / 0.13) * smooth((1 - t) / 0.13)
    c = abs(x) - 0.034 * spread - 0.061 * (1 - spread)
    q = (s * c, mix(y, b[1], 0.45), mix(z0, zb, 0.547))
    wall.append(
      [
        a,
        (x - s * 0.005 * spread, y, z0 + 0.019),
        q,
        (s * 0.706, b[1], zb + 0.032),
        (b[0] - s * 0.024, b[1], zb + 0.007),
        outer,
        b,
      ]
    )
  sheet('Channel' + lab, [r[:3] for r in wall], m['coat'], node, flip=s > 0)
  sheet('Void' + lab, [r[2:6] for r in wall], m['soot'], node, flip=s > 0)
  sheet(
    'Baffle' + lab,
    [[(s * 0.705, 0.395, z), (s * 0.705, 0.674, z)] for z in [0.551, 0.706]],
    m['soot'],
    node,
    flip=s < 0,
  )
  sheet(
    'BackFace' + lab,
    [
      [(s * 0.727, 0.407, 0.605), (s * 0.73, 0.657, 0.623)],
      [(s * 0.798, 0.401, 0.671), (s * 0.81, 0.66, 0.728)],
    ],
    m['soot'],
    node,
    flip=s < 0,
  )
  block(
    'RearCavity' + lab, (s * 0.794, 0.533, 0.767), (0.149, 0.279, 0.034), m['soot'], node, 0.009
  )
  sheet('Turnback' + lab, [r[5:] for r in wall], m['coat'], node, flip=s > 0)
  for k in (0, -1):
    height = lo if k == 0 else hi
    ledge = []
    for z in samples(wall[k][0][2] - 0.002, wall[k][-1][2] + 0.004, 12):
      x = port(s, height(z), z, True)[0]
      y = height(z) + (0.005 if k == 0 else -0.005)
      ledge.append([(s * 0.699, y, z), (x, y, z)])
    # Return the recess onto both ledges, including behind the folded lip.
    y = 0.363 if k == 0 else 0.695
    block(
      'Seal' + lab + str(k), (s * 0.766, y, 0.641), (0.143, 0.022, 0.238), m['soot'], node, 0.006
    )
    sheet('Ramp' + lab + str(k), ledge, m['coat'], node, flip=(s > 0) == (k == 0))
  rail('Snout' + lab, mouth, 0.0048, m['coat'], node)
  for j in range(4):
    z = 0.643 + j * 0.022
    rail(
      'Strainer' + lab + str(j),
      [(s * (0.748 + j * 0.017), y, z + 0.032 * t) for t, y in enumerate([0.407, 0.655])],
      0.004,
      m['black'],
      node,
      steps=6,
    )


def build(waist, doors, m):
  for lab, s in [('L', -1), ('R', 1)]:
    base = lambda z: line(z)[2]
    top = lambda z: line(z)[1]
    fixed = lambda z: lambda y: z
    fore = mount('Fender' + lab, parent=waist)
    haunch = mount('Haunch' + lab, parent=waist)
    a, b = arch(s, lab, True, fore, m)
    c, d = arch(s, lab, False, haunch, m)
    panel('FrontCorner' + lab, s, base, top, fixed(FRONT), fixed(a), m['coat'], fore)
    panel('Kick' + lab, s, base, top, fixed(b), lambda y: seam(y, True), m['coat'], fore)
    pressed_door(s, lab, doors[lab], m)
    intake(s, lab, c, haunch, m)
    panel('QuarterTip' + lab, s, base, top, fixed(d), fixed(BACK), m['coat'], haunch)
    sill = mount('Sill' + lab, parent=waist)
    rows = []
    for z in samples(b, c, 40):
      x = port(1, 0.247, z, True)[0]
      rows.append(
        [
          (s * (x + u), v, z)
          for u, v in [
            (-0.142, 0.147),
            (-0.009, 0.148),
            (0.006, 0.155),
            (0.014, 0.172),
            (0.012, 0.199),
            (0.008, 0.212),
            (0.005, 0.222),
            (-0.001, 0.234),
            (-0.007, 0.25),
            (-0.119, 0.248),
          ]
        ]
      )
    closed('Tuck' + lab, rows, m['coat'], sill)
    rail('Stripe' + lab, [r[6] for r in rows], 0.0029, m['seal'], sill)
    x, y, z = port(s, 0.631, -0.862)
    block(
      'SideRepeat' + lab,
      (x, y, z),
      (0.015, 0.032, 0.068),
      m['marker'],
      fore,
      0.007,
      (0, s * 0.071, 0),
    )
    if s < 0:
      fuel = mount('Fuel', parent=haunch)
      path = [port(-1, 0.755 + 0.05 * v, 0.867 + 0.092 * u, True) for u, v in oval(40, 0.46)]
      rail('LidSeal', path + path[:1], 0.0029, m['seal'], fuel)
