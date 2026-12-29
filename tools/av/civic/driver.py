"""Left-seat driver. The forearms and cuffs meet at measured wrist joints."""

from math import cos, sin, sqrt, tau

from kit import material, mount, rail, sheet
from mathutils import Matrix, Vector

from .dashboard import RADIUS, TILT, WHEEL
from .forms import ellipse, span
from .sides import SIDES


def elbow(a, b, h):
  reach = b - a
  d = reach.length
  reach.normalize()
  out = Vector((h * 0.29, -1, 0.11))
  out = (out - reach * reach.dot(out)).normalized()
  length = (0.302**2 - 0.276**2 + d * d) / (2 * d)
  return a + reach * length + out * sqrt(0.302**2 - length * length)


def sleeve(label, a, b, parent, upper, m):
  joint = mount(label, a, parent)
  along = b - a
  x = along.normalized().orthogonal().normalized()
  y = along.normalized().cross(x)

  def slice_at(t, r, squash=1):
    return [along * t + x * (r * cos(v)) + y * (r * squash * sin(v)) for v in span(0, tau, 24)[:-1]]

  sizes = (
    [
      (-0.069, 0.029),
      (-0.02, 0.061),
      (0.085, 0.073),
      (0.23, 0.067),
      (0.39, 0.065),
      (0.51, 0.064),
      (0.69, 0.058),
      (0.84, 0.060),
      (0.89, 0.055),
      (0.93, 0.061),
      (1.05, 0.049),
    ]
    if upper
    else [
      (-0.11, 0.035),
      (-0.02, 0.054),
      (0.07, 0.061),
      (0.15, 0.057),
      (0.2, 0.060),
      (0.30, 0.058),
      (0.46, 0.053),
      (0.70, 0.045),
      (0.74, 0.048),
      (0.8, 0.043),
      (0.87, 0.039),
      (0.91, 0.041),
      (0.94, 0.034),
    ]
  )
  sheet(label + 'Cloth', [slice_at(t, r, 0.94) for t, r in sizes], m['fabric'], joint, wrap=True)
  if not upper:
    sheet(
      label + 'Cuff',
      [
        slice_at(t, r)
        for t, r in [
          (0.84, 0.042),
          (0.865, 0.044),
          (0.93, 0.041),
          (1.04, 0.037),
          (1.055, 0.034),
          (1.05, 0.024),
        ]
      ],
      m['weave'],
      joint,
      wrap=True,
    )
    sheet(
      label + 'Stitch',
      [slice_at(t, r) for t, r in [(0.915, 0.0428), (0.922, 0.0428)]],
      m['thread'],
      joint,
      wrap=True,
    )
  rail(
    label + 'Seam', [along * t + x * r for t, r in sizes[1:-1]], 0.00135, m['weave'], joint, steps=6
  )


def grip(h, tag, shaft, m):
  hand = mount('Grip' + tag, parent=shaft)
  wrist = (h * 0.191, -0.009, 0.072)
  mount('Wrist' + tag, wrist, hand)
  # Taper the hand from cuff through the thenar pad to the knuckles.
  rows = []
  for y, x, z, rx, rz in [
    (-0.022, 0.193, 0.069, 0.022, 0.019),
    (-0.003, 0.190, 0.065, 0.031, 0.022),
    (0.008, 0.185, 0.054, 0.032, 0.023),
    (0.021, 0.181, 0.041, 0.033, 0.025),
    (0.040, 0.175, 0.032, 0.035, 0.024),
    (0.055, 0.172, 0.026, 0.034, 0.022),
    (0.073, 0.164, 0.024, 0.031, 0.018),
    (0.086, 0.159, 0.022, 0.021, 0.014),
    (0.091, 0.155, 0.018, 0.012, 0.009),
  ]:
    rows.append([(h * (x + rx * cos(a)), y, z + rz * sin(a)) for a in span(0, tau, 26)[:-1]])
  sheet('Palm' + tag, rows, m['leather'], hand, wrap=True, flip=h > 0)
  ellipse('KnucklePad' + tag, (h * 0.157, 0.083, 0.018), (0.022, 0.012, 0.014), m['leather'], hand)
  for i in range(3):
    y = 0.043 + 0.009 * i
    rail(
      'Crease' + tag + str(i),
      [
        (h * (0.158 + 0.030 * t), y + 0.002 * t, 0.055 - 0.004 * i - 0.004 * (2 * t - 1) ** 2)
        for t in span(0, 1, 8)
      ],
      0.0016,
      m['weave'],
      hand,
      steps=6,
    )
  ellipse('Gauntlet' + tag, wrist, (0.032, 0.030, 0.023), m['weave'], hand)
  # Four fingers curl around the actual section of the wheel. A piped
  # seam along the back of each digit separates adjacent fingers.
  for j, theta in enumerate([0.543, 0.424, 0.309, 0.197]):
    r = 0.0097 - 0.00053 * j
    sweep = span(-1.19, 2.68 - 0.071 * j, 13)
    path = []
    seam = []
    for angle in sweep:
      radius = RADIUS + 0.0248 * cos(angle)
      x, y, z = h * radius * cos(theta), radius * sin(theta), -0.0248 * sin(angle)
      path.append((x, y, z))
      seam.append((x + h * r * 0.85 * cos(angle), y + r * 0.19, z - r * 0.87 * sin(angle)))
    label = tag + str(j)
    rail('Finger' + label, path, r, m['leather'], hand, steps=13)
    ellipse('FingerEnd' + label, path[-1], (r, r, r), m['leather'], hand, steps=14, rings=8)
    ellipse(
      'Knuckle' + label, path[1], (r * 1.1, r, r * 1.14), m['leather'], hand, steps=14, rings=8
    )
    rail('FingerSeam' + label, seam, 0.00095, m['weave'], hand, steps=5)
  thumb = [
    (h * 0.162, 0.042, 0.032),
    (h * 0.144, 0.053, 0.030),
    (h * 0.136, 0.065, 0.024),
    (h * 0.128, 0.078, 0.018),
    (h * 0.123, 0.088, 0.012),
  ]
  rail('Thumb' + tag, thumb, 0.0123, m['leather'], hand, steps=14)
  ellipse('Tip' + tag, thumb[-1], (0.012, 0.011, 0.012), m['leather'], hand, steps=18, rings=10)
  rail(
    'Piping' + tag,
    [
      (h * 0.180, 0.087, 0.039),
      (h * 0.189, 0.063, 0.046),
      (h * 0.194, 0.035, 0.045),
      (h * 0.199, 0.010, 0.072),
    ],
    0.0018,
    m['thread'],
    hand,
    steps=7,
  )
  return Vector(wrist)


def occupant(cabin, m):
  driver = mount('Occupant', parent=cabin)
  shaft = mount('ArmHub', WHEEL, driver)
  shaft.rotation_euler.x = TILT
  m['skin'] = material('Complexion', 0x986444, 0.735)
  m['hair'] = material('Hair', 0x1C1613, 0.919)
  bust = mount('DriverBody', parent=driver)
  ellipse('Jacket', (0, -0.428, 0.082), (0.189, 0.303, 0.112), m['fabric'], bust)
  ellipse('Yoke', (0, -0.247, 0.092), (0.225, 0.117, 0.094), m['fabric'], bust)
  ellipse('Collar', (0, -0.154, 0.063), (0.113, 0.050, 0.092), m['weave'], bust)
  ellipse('Neck', (0, -0.111, 0.060), (0.068, 0.089, 0.061), m['skin'], bust)
  head = mount('HeadTurn', parent=bust)
  ellipse('Head', (0, -0.012, 0.060), (0.086, 0.113, 0.098), m['skin'], head, steps=36, rings=26)
  ellipse('Jaw', (0, -0.059, 0.031), (0.070, 0.067, 0.076), m['skin'], head)
  ellipse('Hair', (0, 0.026, 0.082), (0.094, 0.098, 0.097), m['hair'], head, steps=34, rings=23)
  ellipse('Nape', (0, -0.013, 0.118), (0.082, 0.086, 0.061), m['hair'], head)
  ellipse('Nose', (0, -0.018, -0.039), (0.014, 0.019, 0.016), m['skin'], head, steps=17, rings=10)
  for h, tag in SIDES:
    ellipse(
      'Ear' + tag,
      (h * 0.085, -0.020, 0.056),
      (0.013, 0.024, 0.014),
      m['skin'],
      head,
      steps=16,
      rings=9,
    )
    ellipse(
      'ThighDriver' + tag, (h * 0.115, -0.66, -0.107), (0.097, 0.089, 0.230), m['weave'], bust
    )
    wrist = Vector(WHEEL) + Matrix.Rotation(TILT, 3, 'X') @ grip(h, tag, shaft, m)
    a = Vector((0.185 * h, -0.223, 0.067))
    joint = elbow(a, wrist, h)
    sleeve('Sleeve' + tag, a, joint, driver, True, m)
    sleeve('Forearm' + tag, joint, wrist, driver, False, m)
  # Only the head and body behind the eye are hidden in first person.
  strap = [
    (-0.276, -0.157, 0.200),
    (-0.146, -0.166, -0.008),
    (-0.087, -0.268, -0.016),
    (0.068, -0.460, -0.028),
    (0.211, -0.637, 0.011),
  ]
  sheet(
    'Seatbelt',
    [[(x + dx, y + dy, z) for dx, dy in [(-0.017, -0.014), (0.017, 0.014)]] for x, y, z in strap],
    m['weave'],
    bust,
    flip=True,
  )
  mount('LeverTarget', (0.352, -0.606, -0.324), cabin)
