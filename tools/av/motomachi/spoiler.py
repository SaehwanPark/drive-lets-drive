"""Single moulded hoop, its mounting pads, stop strip and the rear hatch."""

from math import hypot

from kit import block, lathe, rail, sheet
from profiles import closed, mix, oval, samples, stations
from stencil import Ink

from .crown import END, surface
from .tooling import face


def arch(frame, m):
  # Transverse stations along the curved neutral line of the spar.
  # Section normals rotate from up at the centre to out at each foot.
  shape = stations(
    [
      (0, 0, 1.203, 2.136, 0.107, 0.019),
      (0.31, 0.32, 1.20, 2.132, 0.106, 0.02),
      (0.52, 0.547, 1.19, 2.124, 0.109, 0.021),
      (0.601, 0.63, 1.178, 2.114, 0.115, 0.024),
      (0.671, 0.686, 1.149, 2.102, 0.123, 0.028),
      (0.724, 0.719, 1.106, 2.084, 0.122, 0.032),
      (0.79, 0.738, 1.037, 2.051, 0.128, 0.035),
      (0.836, 0.741, 0.984, 2.012, 0.152, 0.042),
      (0.889, 0.742, 0.946, 1.964, 0.196, 0.054),
      (0.94, 0.739, 0.918, 1.939, 0.208, 0.064),
      (1, 0.738, 0.891, 1.941, 0.201, 0.066),
    ]
  )

  def section(t):
    s = -1 if t < 0 else 1
    q = abs(t)
    x, y, z, c, h = shape(q)
    a, b, *_ = shape(q - 0.002)
    d, e, *_ = shape(q + 0.002)
    length = hypot(d - a, e - b)
    px, py = (b - e) / length, (d - a) / length
    row = []
    for u, v in oval(44, 0.814):
      thick = h * (v * (1 - 0.25 * u) + (0.24 * u * u - 0.15) * (1 - q))
      rake = -0.018 * mix(0, 1, q**4)
      row.append((s * (x + px * thick), y + py * thick + rake * u, z + c * u))
    return row

  closed('Hoop', [section(t) for t in samples(-1, 1, 124)], m['coat'], frame)
  for key, s in [('L', -1), ('R', 1)]:
    closed(
      'WingGasket' + key,
      [
        [(s * (0.737 + u * w), h - 0.022 * v - 0.009 * u, z + v * c) for u, v in oval(42, 0.683)]
        for h, z, w, c in [
          (0.882, 1.947, 0.063, 0.193),
          (0.908, 1.945, 0.068, 0.196),
          (0.911, 1.942, 0.067, 0.195),
        ]
      ],
      m['seal'],
      frame,
    )


def stop(frame, m):
  for name, mat, width, height, depth in [
    ('Recess', 'gasket', 0.256, 0.023, -0.003),
    ('StopGarnish', 'lacquer', 0.237, 0.017, -0.007),
    ('StopBar', 'stop', 0.224, 0.011, -0.009),
  ]:
    sheet(
      name,
      [
        [
          face(False, width * u * k, 0.842 + height * v * k, depth + 0.003 * k)
          for u, v in oval(52, 0.373)
        ]
        for k in [1, 0.961, 0.81, 0.03]
      ],
      m[mat],
      frame,
      wrap=True,
    )
  for j in range(17):
    rail(
      'Separation' + str(j),
      [face(False, (j - 8) * 0.025, v, -0.0098) for v in [0.835, 0.851]],
      0.00068,
      m['garnet'],
      frame,
      steps=6,
    )


def mark(frame, m):
  # An original, folded P medallion on the deck.
  lathe(
    'Capsule',
    [(0.002, 0.002), (0.002, 0.043), (0.013, 0.041), (0.016, 0.036), (0.016, 0.001)],
    m['dark'],
    frame,
    axis=2,
    center=(0, 0.739, 2.253),
  )
  lathe(
    'CapsuleRim',
    [(0.017, 0.041), (0.018, 0.042), (0.02, 0.039), (0.018, 0.037)],
    m['foil'],
    frame,
    axis=2,
    center=(0, 0.739, 2.253),
  )
  p = Ink(2.274)
  p.text('P', -0.001, 0.738, 0.048, aspect=0.625, slope=0.161)
  p.apply('Parkway', m['foil'], frame)
  # Lettering is tangent to the curved panel above the right pair.
  g = Ink(0)
  g.text('GT', 0, 0, 0.032, aspect=0.79, slope=0.238, tracking=0.283)
  badge = g.apply('Grade', m['dark'], frame)
  from kit import local

  for v in badge.data.vertices:
    x, _, y = v.co
    v.co = local(face(False, 0.667 + x / 0.852, 0.828 + y, -0.0031))


def wipers(frame, m):
  for i in range(14):
    z = 0.717 + i * 0.064
    rail(
      'Heater' + str(i),
      [surface(u, z, 0.0027) for u in samples(-0.878, 0.878, 38)],
      0.00062,
      m['titanium'],
      frame,
      steps=6,
    )
  foot = surface(0.508, END - 0.019)
  block('PivotCover', foot, (0.047, 0.031, 0.043), m['rubber'], frame, 0.011)

  def at(u, z, h):
    x, y, t = surface(u, z)
    return x, y + h, t

  rail(
    'RearWiperArm',
    [foot, at(0.525, 1.644, 0.029), at(0.737, 1.372, 0.023)],
    0.008,
    m['seal'],
    frame,
  )
  for j, (lift, r) in enumerate([(0.006, 0.007), (0.018, 0.006)]):
    rail(
      'WiperBlade' + str(j),
      [at(0.698 + 0.04 * t, 1.393 + 0.213 * t, lift) for t in samples(-1, 1, 13)],
      r,
      m['temper'],
      frame,
    )
  for key, u, v, w in [('L', -0.929, -0.586, 0.022), ('R', 0.154, 0.404, 0.89)]:

    def base(a):
      return at(a, -0.714 + 0.017 * a * a, 0.006)

    root = base(u)
    block('ScreenPivot' + key, root, (0.035, 0.021, 0.032), m['gasket'], frame, 0.008)
    blade = [base(a) for a in samples(v, w, 24)]
    x, y, z = blade[len(blade) // 2]
    rail('ScreenWiper' + key, blade, 0.008, m['temper'], frame)
    rail('ScreenArm' + key, [root, (x, y + 0.008, z)], 0.009, m['seal'], frame)


def build(frame, m):
  arch(frame, m)
  stop(frame, m)
  mark(frame, m)
  wipers(frame, m)
