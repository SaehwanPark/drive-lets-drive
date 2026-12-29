"""Left filler, small side repeaters, straight pulls and paired wipers (B53,56)."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples

from .boot import slope
from .press import over, width
from .roof import foot, soffit


def handles(leaf, m, k, s):
  # Only the narrow bridge clears the hand stamping. The cylinder at the
  # rear, the small hinge and the trigger behind the shaft remain black.
  x = width(0.696, 0.407)
  y = 0.696
  closed(
    'Lift' + k,
    [
      [(s * (x + u * 0.012 * f + d), y + v * 0.013 * f, z) for u, v in oval(22, 0.557)]
      for z, f, d in (
        (0.308, 0.475, 0.006),
        (0.311, 0.926, 0.017),
        (0.321, 1, 0.031),
        (0.341, 0.858, 0.035),
        (0.449, 0.914, 0.042),
        (0.465, 1, 0.041),
        (0.49, 1, 0.023),
      )
    ],
    m['lug'],
    leaf,
  )
  closed(
    'Tumbler' + k,
    [
      [(s * (x + d), y + 0.023 * v * f, 0.476 + 0.028 * u * f) for u, v in oval(24, 0.796)]
      for d, f in ((-0.008, 1.03), (0.014, 1.042), (0.038, 0.913), (0.047, 0.824))
    ],
    m['seal'],
    leaf,
  )
  block(
    'Switch' + k,
    (s * (x + 0.026), y - 0.007, 0.438),
    (0.007, 0.012, 0.057),
    m['port'],
    leaf,
    0.0033,
  )
  block(
    'HingeCup' + k, (s * (x + 0.005), y, 0.318), (0.017, 0.037, 0.027), m['gasket'], leaf, 0.006
  )
  lathe(
    'Keyway' + k,
    [(s * d, r) for d, r in ((0.046, 0.004), (0.049, 0.004), (0.049, 0.011), (0.045, 0.011))],
    m['oxide'],
    leaf,
    center=(s * x, y, 0.477),
    steps=20,
  )
  mount('PullPoint' + k, (s * (x + 0.041), 0.696, 0.407), leaf)


def filler(c, m):
  def contour(u, v, r, d):
    a = over(-1, -0.892 + 0.103 * v * r, 0.541 + 0.193 * u * r)
    return a[0] - d * 0.55, a[1] + d * 0.84, a[2]

  ring = oval(44, 0.693)
  outline = [contour(u, v, 1, 0.0008) for u, v in ring]
  rail('FillerGap', outline + [outline[0]], 0.0027, m['seal'], c, steps=8)
  # Cap the gently domed panel with a rounded square patch rather than
  # stretching a circular flat disc across the high point of the wing.
  p = 0.693

  def arc(t):
    return (1 - 0.5 * abs(t) ** (2 / p)) ** (p / 2)

  sheet(
    'Filler',
    [
      [contour(u * arc(v), v * arc(u), 0.974, 0.0029) for u in samples(-1, 1, 22)]
      for v in samples(-1, 1, 22)
    ],
    m['coat'],
    c,
    flip=True,
  )


def repeater(c, m, k, s):
  # Recessed amber side unit ahead of the door and just below the belt.
  x = width(0.658, -0.861)
  for tag, d, h, w, f in [
    ('Back', 0.002, 0.048, 0.073, 'optic'),
    ('Flash', 0.008, 0.041, 0.069, 'gold'),
    ('Crystal', 0.012, 0.038, 0.065, 'orange'),
  ]:
    block(
      'Marker' + k + tag,
      (s * (x + d), 0.658, -0.861),
      (0.014, h, w),
      m[f],
      c,
      0.0057,
      angles=(0, -s * 0.146, 0),
    )
  for i in range(-4, 5):
    block(
      'Marker' + k + str(i),
      (s * (x + 0.019 - 0.001 * i), 0.658, -0.861 + 0.007 * i),
      (0.002, 0.031, 0.0021),
      m['orange'],
      c,
    )


def wipers(c, m, level):
  screen = soffit(level)
  # Both blades park toward the driver's side. The two spring arms sit
  # ahead of their blades as seen from outside.
  for k, x0, tip, bottom, yaw in [
    ('L', -0.229, -0.631, 0.044, 0.015),
    ('R', 0.219, -0.138, 0.083, -0.029),
  ]:
    px, py, pz = screen(x0 / screen(1, foot)[0], foot)
    pivot = (px, py + 0.011, pz - 0.035)
    lathe(
      'Rack' + k,
      [(-0.02, 0.004), (-0.019, 0.027), (0.004, 0.024), (0.022, 0.017), (0.022, 0.004)],
      m['seal'],
      c,
      axis=1,
      center=pivot,
      steps=18,
    )

    def w(t, d=0.0, bottom=bottom, yaw=yaw, tip=tip):
      z = foot + bottom + yaw * t
      u = (tip + 0.467 * t) / screen(1, z)[0]
      x, y, j = screen(u, z)
      return x, y + 0.004 + d, j - 0.004 - d * 0.76

    rail('Squeegee' + k, [w(t) for t in samples(0, 1, 38)], 0.0047, m['gasket'], c, steps=7)
    for i, (a, b) in enumerate(((0.046, 0.462), (0.533, 0.954))):
      rail(
        'Claw' + k + str(i),
        [w(a + (b - a) * u, 0.009 * (1 - (2 * u - 1) ** 2)) for u in samples(0, 1, 16)],
        0.0032,
        m['seal'],
        c,
        steps=7,
      )
    rail(
      'Spring' + k,
      [w(t, 0.009 + 0.008 * (1 - ((t - 0.5) / 0.29) ** 2)) for t in samples(0.213, 0.787, 22)],
      0.0042,
      m['lug'],
      c,
    )
    x, y, z = pivot
    rail(
      'Rod' + k,
      [(x, y + 0.016, z), (x - 0.026, y + 0.019, z + 0.013), w(0.786, 0.019), w(0.493, 0.018)],
      0.0061,
      m['lug'],
      c,
      steps=8,
    )
    block('Clip' + k, w(0.5, 0.019), (0.053, 0.016, 0.018), m['seal'], c, 0.005)
    a = -0.347 if k == 'L' else 0.347
    block(
      'Washer' + k,
      (a, slope(a, -0.796) + 0.003, -0.796),
      (0.023, 0.013, 0.033),
      m['seal'],
      c,
      0.005,
    )
