"""Draw the four shut lines through the same two folds as the front wings.
The transverse ordinate is a tooling height. Above the arch crown the crease and
belt heights vary with z, without pulling the openings out of round.
"""

from math import cos, pi, sin

from kit import block, mount, rail, sheet
from profiles import clamp, closed, oval, samples, smooth, stations

OX, OY, OZ = 0.849, 0.653, -0.824
NOSE, TAIL = -1.915, 1.999
# Crown of the shoulder, sill of the glass, window rebate, panel taper.
edges = stations(
  [
    (NOSE, 0.785, 0.826, 0.756, -0.063),
    (-1.737, 0.79, 0.87, 0.793, -0.021),
    (-1.384, 0.798, 0.906, 0.821, -0.004),
    (-1.05, 0.804, 0.917, 0.823, -0.001),
    (-0.816, 0.81, 0.926, 0.829, 0),
    (-0.03, 0.828, 0.95, 0.835, -0.004),
    (0.648, 0.844, 0.967, 0.833, 0.001),
    (1.28, 0.857, 0.979, 0.826, 0.006),
    (1.65, 0.864, 0.992, 0.823, 0.002),
    (1.885, 0.869, 1.002, 0.806, -0.023),
    (TAIL, 0.868, 1.007, 0.768, -0.071),
  ]
)
# The broad door face caves in above the returned skirt. The rib at .835
# breaks the soft gradient and runs through both door pulls.
section = stations(
  [
    (0.154, 0.835),
    (0.171, 0.852),
    (0.211, 0.864),
    (0.235, 0.865),
    (0.254, 0.869),
    (0.269, 0.88),
    (0.279, 0.877),
    (0.323, 0.861),
    (0.363, 0.8615),
    (0.444, 0.869),
    (0.606, 0.888),
    (0.754, 0.894),
    (0.8, 0.891),
    (0.821, 0.887),
    (0.831, 0.892),
    (0.835, 0.896),
    (0.839, 0.895),
    (0.858, 0.88),
    (0.894, 0.868),
    (0.925, 0.853),
    (0.947, 0.831),
  ]
)
LEVELS = [
  0.217,
  0.229,
  0.241,
  0.253,
  0.263,
  0.269,
  0.273,
  0.28,
  0.292,
  0.307,
  0.324,
  0.342,
  0.363,
  0.39,
  0.42,
  0.464,
  0.512,
  0.564,
  0.612,
  0.662,
  0.698,
  0.718,
  0.728,
  0.739,
  0.751,
  0.767,
  0.784,
  0.798,
  0.811,
  0.821,
  0.827,
  0.831,
  0.835,
  0.839,
  0.848,
  0.858,
  0.874,
  0.894,
  0.911,
  0.925,
  0.94,
  0.947,
]
ARCH = 0.389
HUB = 0.334


def skin(s, z, h, extra=0):
  fold, base, ledge, taper = edges(z)
  y = (
    h
    + (fold - 0.835) * clamp((h - 0.744) / 0.091)
    + (base - 0.947 - fold + 0.835) * clamp((h - 0.835) / 0.112)
  )
  fade = smooth((h - 0.859) / 0.088)
  dz = min(abs(z + 1.34), abs(z - 1.28))
  return_x = section(h)[0]
  arch = ((dz / 0.395) ** 2 + (max(0, h - HUB) / 0.392) ** 2) ** 0.5
  flare = 0.012 * (1 - smooth((arch - 1.022) / 0.321)) + 0.003 * (1 - smooth((arch - 1.02) / 0.052))
  flare += 0.0125 * (1 - smooth((dz - 0.24) / 0.343)) * smooth((h - 0.512) / 0.186)
  # Cap the protective rolled edge on the envelope. Keep the shut lines offset.
  x = min(0.92, return_x + taper + flare + (ledge - 0.831 - taper) * fade)
  rebate = (
    0.024
    * smooth((z - 1.307) / 0.202)
    * (1 - smooth((z - 1.73) / 0.222))
    * smooth((h - 0.642) / 0.074)
  )
  return s * (x + extra - rebate), y, z


def jamb(h):
  return -0.815 + 0.029 * smooth((0.823 - h) / 0.478) - 0.009 * smooth((h - 0.839) / 0.108)


def pillar(h):
  return 0.213 + 0.046 * smooth((h - 0.24) / 0.701)


def dogleg(h):
  return 0.784 + 0.481 * clamp((h - 0.223) / 0.724) ** 2.08


def mouth(s, p, m, left, tag):
  centre = -1.34 if left else 1.28
  before = (lambda _: NOSE) if left else (lambda h: dogleg(h) + 0.0028)
  after = (lambda h: jamb(h) - 0.0026) if left else (lambda _: TAIL)
  # Lower vertical tangent, then a circular lip. The returns bound the
  # wheelhouse behind the paint as far as full lock and jounce.
  bottom = 0.189 if left else 0.202
  cuts = [(y, ARCH) for y in (bottom, 0.219, 0.246, 0.269, 0.294, HUB)]
  cuts += [(HUB + ARCH * sin(a), ARCH * cos(a)) for a in samples(0, pi / 2, 34)[1:]]
  ceiling = HUB + ARCH
  for d, key in ((-1, 'Lead'), (1, 'Trail')):
    rows = []
    for h, gap in cuts + [(h, 0) for h in LEVELS if h > ceiling]:
      a, b = (before(h), centre - gap) if d < 0 else (centre + gap, after(h))
      rows.append([skin(s, z, h) for z in samples(a, b, 17)])
    sheet(key + tag, rows, m['coat'], p, flip=s > 0)
  sweep = [(centre - gap, h) for h, gap in cuts] + [(centre + gap, h) for h, gap in cuts[-2::-1]]
  sweep.reverse()

  def hoop(z, h, dr):
    return centre + (z - centre) * (1 + dr / ARCH), h + dr * max(0, h - HUB) / ARCH

  sheet(
    'Lip' + tag,
    [
      [skin(s, *hoop(z, h, dr), extra) for z, h in sweep]
      for dr, extra in ((0.001, -0.0002), (-0.002, -0.002), (-0.005, -0.006), (-0.004, -0.02))
    ],
    m['coat'],
    p,
    flip=s > 0,
  )
  rows = []
  for z, h in sweep:
    x, _, _ = skin(s, z, h)
    u, v = hoop(z, h, -0.004)
    inner = 0.473 if left else 0.615
    rows.append(
      [
        (s * (abs(x) - 0.014), v, u),
        (s * (abs(x) - 0.041), v, u),
        (s * (inner + 0.074), h, z),
        (s * inner, h, z),
      ]
    )
  sheet('FeltArch' + tag, rows, m['liner'], p, flip=s < 0)
  block(
    'Splashguard' + tag,
    (s * (inner - 0.015), 0.459, centre),
    (0.031, 0.58, 0.807),
    m['liner'],
    p,
    0.012,
  )
  for d, z in enumerate((centre - ARCH - 0.025, centre + ARCH + 0.025)):
    block(
      'LipReturn' + str(d) + tag,
      (s * (inner + 0.107), 0.253, z),
      (0.211, 0.045, 0.032),
      m['seal'],
      p,
      0.008,
    )


def skin_panel(s, side, frame, m, front):
  key = ('Fore' if front else 'Aft') + side
  a, b = (jamb, pillar) if front else (pillar, dogleg)
  offset = 0.0027

  def recess(z, h):
    dz = abs(z - b(0.804) + 0.14)
    width = 0.004 if front else 0.015
    return skin(
      s,
      z,
      h,
      -width * (1 - smooth((dz - 0.058) / 0.071)) * (1 - smooth((abs(h - 0.796) - 0.011) / 0.035)),
    )

  rows = [[recess(z, h) for z in samples(a(h) + offset, b(h) - offset, 36)] for h in LEVELS]
  sheet('DoorSkin' + key, rows, m['coat'], frame, flip=s > 0)
  for index, edge in enumerate((0, -1)):
    chain = [r[edge] for r in rows]
    sheet(
      'Shut' + str(index) + key,
      [chain, [(x - s * 0.034, y, z) for x, y, z in chain]],
      m['coat'],
      frame,
      flip=(index == 0) == (s > 0),
    )
    if front or index == 1:
      line = [skin(s, (a if index == 0 else b)(v), v, -0.002) for v in LEVELS]
      rail('ShutShadow' + str(index) + key, line, 0.0037, m['gasket'], frame, steps=7)
  sheet(
    'Hem' + key,
    [rows[0], [(x - s * 0.054, y + 0.004, z) for x, y, z in rows[0]]],
    m['coat'],
    frame,
    flip=s < 0,
  )
  sheet(
    'TopRoll' + key,
    [rows[-1], [(x - s * 0.085, y - 0.002, z) for x, y, z in rows[-1]]],
    m['coat'],
    frame,
    flip=s > 0,
  )
  handle_z = b(0.804) - 0.14
  x, y, z = skin(s, handle_z, 0.796)
  handle = mount(
    ('PullPoint' if front else 'AftPull') + side, (s * min(abs(x) + 0.011, 0.901), y, z), frame
  )
  closed(
    'GripWell' + key,
    [
      [(s * u, y0 * v, z0 * w) for v, w in oval(32)]
      for u, y0, z0 in (
        (-0.023, 0.038, 0.078),
        (-0.014, 0.043, 0.087),
        (-0.006, 0.038, 0.081),
        (-0.004, 0.032, 0.072),
      )
    ],
    m['dark'],
    handle,
  )
  closed(
    'Lift' + key,
    [
      [(s * (x0 + w * u), v * r + y0, z0) for u, v in oval(16, 0.67)]
      for z0, x0, y0, w, r in (
        (-0.104, -0.029, -0.001, 0.007, 0.008),
        (-0.094, -0.018, 0.001, 0.019, 0.015),
        (-0.081, -0.009, 0.003, 0.021, 0.016),
        (-0.063, 0.001, 0.002, 0.014, 0.014),
        (-0.026, 0.004, 0.001, 0.013, 0.014),
        (0.039, 0.005, 0.002, 0.013, 0.013),
        (0.057, 0.002, 0.003, 0.013, 0.014),
        (0.074, -0.013, 0.004, 0.021, 0.015),
        (0.086, -0.021, 0.004, 0.015, 0.013),
      )
    ],
    m['coat'],
    handle,
  )
  block(
    'GripCap' + key, (s * 0.008, 0.004, 0.067), (0.003, 0.024, 0.0035), m['seal'], handle, 0.001
  )
  if front:
    block(
      'TouchPad' + side, (s * 0.016, 0.003, 0.038), (0.003, 0.004, 0.019), m['dark'], handle, 0.001
    )


def floor(s, p, m, key):
  closed(
    'Rocker' + key,
    [
      [
        (s * x, y, z)
        for x, y in (
          (0.693, 0.179),
          (0.836, 0.15),
          (0.891, 0.153),
          (0.9, 0.162),
          (0.902, 0.191),
          (0.896, 0.208),
          (0.873, 0.216),
          (0.859, 0.229),
          (0.786, 0.246),
          (0.693, 0.235),
        )
      ]
      for z in [-0.946, -0.823, 0.337, 0.882]
    ],
    m['coat'],
    p,
    soft=False,
    bevel=0.003,
  )
  block('LowerBlade' + key, (s * 0.899, 0.164, -0.036), (0.012, 0.012, 1.805), m['gloss'], p, 0.004)
  rail(
    'EdgeRubber' + key, [skin(s, z, 0.219) for z in samples(-0.845, 0.822, 25)], 0.005, m['seal'], p
  )
  block('Step' + key, (s * 0.744, 0.222, -0.285), (0.182, 0.069, 1.119), m['liner'], p, 0.013)
  block('FootStrip' + key, (s * 0.795, 0.258, -0.263), (0.058, 0.006, 0.748), m['can'], p, 0.002)
  block('FootNotch' + key, (s * 0.8, 0.262, -0.263), (0.003, 0.002, 0.648), m['dark'], p)
  # The rear door is shut. The passenger opening ends at the exposed B post.
  block('BLock' + key, (s * 0.76, 0.584, 0.288), (0.142, 0.692, 0.108), m['liner'], p, 0.018)
  block('Latch' + key, (s * 0.823, 0.678, 0.224), (0.043, 0.036, 0.025), m['rim'], p, 0.008)
  block('HingePost' + key, (s * 0.718, 0.585, -0.853), (0.197, 0.7, 0.092), m['liner'], p, 0.014)


def press(s, key, cabin, coach, origin, m):
  x, y, z = origin
  hinge = mount('DoorHinge' + key, (s * OX - x, OY - y, OZ - z), cabin)
  frame = mount('DoorFrame' + key, (-s * OX, -OY, -OZ), hinge)
  wing = mount('Quarters' + key, parent=coach)
  mouth(s, wing, m, True, 'Front' + key)
  mouth(s, wing, m, False, 'Back' + key)
  skin_panel(s, key, frame, m, True)
  skin_panel(s, key, wing, m, False)
  floor(s, wing, m, key)
  return frame, hinge
