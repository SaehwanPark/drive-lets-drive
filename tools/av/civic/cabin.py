"""Seat bolsters, hinged inner doors, headlining and six-speed selector."""

from math import cos, sin, tau

from kit import block, lathe, material, mount, rail, sheet

from .forms import ellipse, grid, mix, span
from .roof import HEADER, HINGE, capping, post, ridge, screen
from .sides import COWL, SIDES, A, B, belt


def lining(floor, m):
  grid(
    'Headliner',
    lambda x, z: capping(x, z, -0.020),
    span(-1, 1, 42),
    span(HEADER, HINGE, 44),
    m['fabric'],
    floor,
    (0, -1, 0),
  )
  grid(
    'HeaderLining',
    lambda x, t: (screen(x, t)[0], screen(x, t)[1] - 0.014, screen(x, t)[2] + 0.012),
    span(-1, 1, 38),
    span(0.987, 1, 6),
    m['trim'],
    floor,
    (0, -1, 1),
  )
  grid(
    'HeaderReturn',
    lambda x, t: tuple(mix(a, b, t) for a, b in zip(capping(x, HEADER, -0.020), screen(x, 0.998))),
    span(-1, 1, 38),
    [0, 1],
    m['seal'],
    floor,
    (0, -1, 1),
  )
  for h, tag in SIDES:
    block(
      'Visor' + tag,
      (0.345 * h, 1.344, 0.062),
      (0.380, 0.015, 0.132),
      m['fabric'],
      floor,
      0.006,
      angles=(-0.095, 0, 0),
    )
    rail(
      'CeilingRail' + tag,
      [capping(h * 0.97, z, -0.036) for z in span(HEADER, HINGE, 42)],
      0.023,
      m['trim'],
      floor,
    )
    grid(
      'PillarLining' + tag,
      lambda u, t, h=h: post(ridge(t) + u * mix(A - COWL, 0.055, t), t, h, -0.030 + 0.025 * u**3),
      span(0, 1, 8),
      span(0, 1, 32),
      m['trim'],
      floor,
      (-h, -0.3, 0),
    )
    grid(
      'RearPillar' + tag,
      lambda u, t, h=h: post(mix(1.414 - 0.106 * t, ridge(t, True), u), t, h, -0.029),
      span(0, 1, 12),
      span(0, 1, 26),
      m['fabric'],
      floor,
      (-h, -0.3, 0),
    )
    rail(
      'RoofGrab' + tag,
      [
        (h * 0.614, 1.308, 0.63),
        (h * 0.597, 1.293, 0.678),
        (h * 0.597, 1.293, 0.832),
        (h * 0.614, 1.308, 0.866),
      ],
      0.009,
      m['trim'],
      floor,
    )
  block('DomeBase', (0, 1.379, 0.556), (0.138, 0.030, 0.123), m['trim'], floor, 0.013)
  block('DomeLens', (0, 1.362, 0.556), (0.109, 0.012, 0.087), m['reflector'], floor, 0.005)

  # Close the lower windscreen up to the defroster shelf.
  def deck(u, v):
    x, y, z = screen(u, 0.006)
    return (x * (1 - v * 0.046), y - 0.003 + v * 0.047, z + 0.22 * v)

  grid('CowlTray', deck, span(-1, 1, 46), span(0, 1, 8), m['seal'], floor, (0, 1, 0))

  # Fold the demister shelf down behind the fascia. Without the return
  # the gap at its back edge exposes the road through the dashboard.
  def turn(u, v):
    x, y, z = deck(u, 1)
    return x, y - 0.091 * v, z + 0.038 * v

  grid('CowlTurn', turn, span(-1, 1, 46), [0, 1], m['seal'], floor, (0, 0.4, 1))
  block('Carpet', (0, 0.241, -0.031), (1.529, 0.046, 1.758), m['liner'], floor, 0.014)
  block('CrossMember', (0, 0.495, -0.792), (1.522, 0.514, 0.201), m['liner'], floor, 0.052)
  block('Tunnel', (0, 0.313, -0.066), (0.189, 0.20, 1.30), m['seal'], floor, 0.069)
  for h, tag in SIDES:
    block(
      'Threshold' + tag, (h * 0.733, 0.231, -0.134), (0.114, 0.052, 1.496), m['seal'], floor, 0.015
    )
    # The lower card steps inboard around the rear tub. Leave clearance
    # through the full tread width, including the far side of the wheel.
    block(
      'QuarterTrim' + tag,
      (h * 0.759, 0.562, 0.690),
      (0.117, 0.602, 0.310),
      m['leather'],
      floor,
      0.046,
    )
    block(
      'RearElbow' + tag,
      (h * 0.723, 0.802, 1.178),
      (0.157, 0.138, 0.774),
      m['leather'],
      floor,
      0.047,
    )
    block(
      'TubTrim' + tag, (h * 0.585, 0.564, 1.188), (0.102, 0.429, 0.759), m['liner'], floor, 0.044
    )


def door(h, tag, p, m):
  z = (A + B) / 2
  block('Lining' + tag, (h * 0.795, 0.538, z), (0.093, 0.57, B - A - 0.036), m['leather'], p, 0.039)
  block('Insert' + tag, (h * 0.750, 0.645, z), (0.040, 0.230, 1.07), m['fabric'], p, 0.018)
  rail(
    'DoorPad' + tag,
    [(h * 0.787, belt(t) - 0.043, t) for t in span(A + 0.029, B - 0.023, 28)],
    0.038,
    m['leather'],
    p,
    steps=14,
  )
  rail(
    'TopWipe' + tag,
    [(h * 0.802, belt(t) - 0.006, t) for t in span(A + 0.009, B - 0.011, 28)],
    0.011,
    m['seal'],
    p,
  )
  for title, y in [('Above', 0.735), ('Below', 0.551)]:
    rail(
      title + 'Thread' + tag,
      [(h * 0.729, y + 0.012 * sin(t * 3), t) for t in span(-0.612, 0.327, 20)],
      0.0018,
      m['thread'],
      p,
      steps=6,
    )
  block('Elbow' + tag, (h * 0.716, 0.547, -0.106), (0.134, 0.084, 0.654), m['trim'], p, 0.036)
  block('HandleBed' + tag, (h * 0.722, 0.710, -0.531), (0.026, 0.068, 0.156), m['seal'], p, 0.012)
  block('Hook' + tag, (h * 0.706, 0.707, -0.512), (0.014, 0.020, 0.092), m['dark'], p, 0.006)
  rail(
    'Grab' + tag,
    [
      (h * 0.738, 0.578, -0.320),
      (h * 0.680, 0.583, -0.297),
      (h * 0.681, 0.584, -0.107),
      (h * 0.704, 0.572, -0.069),
    ],
    0.016,
    m['seal'],
    p,
  )
  block('MapBin' + tag, (h * 0.715, 0.356, -0.143), (0.074, 0.119, 0.736), m['seal'], p, 0.031)
  for i in range(2):
    block(
      'RockerSwitch' + tag + str(i),
      (h * (0.681 + 0.027 * i), 0.588, -0.360),
      (0.020, 0.014, 0.052),
      m['seal'],
      p,
      0.005,
    )
  lathe(
    'Woofer' + tag,
    [
      (h * 0.753, 0.025),
      (h * 0.731, 0.087),
      (h * 0.719, 0.089),
      (h * 0.715, 0.083),
      (h * 0.726, 0.075),
      (h * 0.727, 0.006),
    ],
    m['trim'],
    p,
    center=(0, 0.420, -0.644),
    steps=46,
  )
  ellipse('Grille' + tag, (h * 0.725, 0.420, -0.644), (0.006, 0.077, 0.077), m['seal'], p)


def seat(h, tag, floor, m):
  p = mount('FrontSeat' + tag, (0.352 * h, 0, 0), floor)
  for k in [-1, 1]:
    block(
      'Track' + tag + str(k), (0.173 * k, 0.303, 0.097), (0.034, 0.058, 0.539), m['dark'], p, 0.011
    )
  block('SeatTray' + tag, (0, 0.368, 0.096), (0.480, 0.094, 0.497), m['seal'], p, 0.046)
  block(
    'Cushion' + tag,
    (0, 0.453, 0.106),
    (0.416, 0.112, 0.498),
    m['fabric'],
    p,
    0.049,
    angles=(0.095, 0, 0),
  )
  block(
    'Backrest' + tag,
    (0, 0.763, 0.406),
    (0.431, 0.533, 0.132),
    m['fabric'],
    p,
    0.063,
    angles=(0.17, 0, 0),
  )
  block(
    'SeatBack' + tag,
    (0, 0.764, 0.459),
    (0.432, 0.518, 0.106),
    m['leather'],
    p,
    0.049,
    angles=(0.17, 0, 0),
  )
  block(
    'Pocket' + tag,
    (0, 0.678, 0.510),
    (0.335, 0.221, 0.044),
    m['weave'],
    p,
    0.021,
    angles=(0.17, 0, 0),
  )
  rail('PocketHem' + tag, [(x, 0.777, 0.549) for x in span(-0.15, 0.15, 16)], 0.004, m['trim'], p)
  for side in [-1, 1]:
    suffix = tag + str(side)
    ellipse('Thigh' + suffix, (side * 0.202, 0.491, 0.125), (0.059, 0.075, 0.263), m['leather'], p)
    stations = [
      (0.477, 0.171, 0.041, 0.118),
      (0.541, 0.202, 0.058, 0.148),
      (0.654, 0.207, 0.051, 0.161),
      (0.811, 0.198, 0.048, 0.143),
      (0.933, 0.193, 0.037, 0.104),
      (0.973, 0.186, 0.028, 0.090),
      (0.993, 0.172, 0.021, 0.066),
      (1.001, 0.166, 0.011, 0.046),
      (1.002, 0.161, 0.008, 0.022),
    ]
    rows = [
      [
        (side * (x + dx * cos(a)), y, 0.386 + 0.177 * (y - 0.8) + depth * sin(a))
        for a in span(0, tau, 30)[:-1]
      ]
      for y, x, dx, depth in stations
    ]
    sheet('FlankPad' + suffix, rows, m['leather'], p, wrap=True, flip=(side > 0))
    rail(
      'Upholstery' + suffix,
      [
        (side * (x - 0.01), y, 0.386 + 0.177 * (y - 0.8) - depth)
        for y, x, _, depth in stations[:-1]
      ],
      0.0025,
      m['thread'],
      p,
    )
    rail(
      'Post' + suffix,
      [(side * 0.073, 1.002, 0.456), (side * 0.073, 1.130, 0.477)],
      0.006,
      m['zinc'],
      p,
    )
  block(
    'HeadRest' + tag,
    (0, 1.128, 0.465),
    (0.244, 0.170, 0.146),
    m['fabric'],
    p,
    0.069,
    angles=(0.12, 0, 0),
  )
  for i in range(5):
    rail(
      'Quilt' + tag + str(i),
      [(-0.157 + 0.078 * i, y, 0.337 + 0.174 * (y - 0.763)) for y in span(0.565, 0.969, 12)],
      0.0023,
      m['weave'],
      p,
      steps=6,
    )
  block('Catch' + tag, (-h * 0.268, 0.485, 0.281), (0.045, 0.070, 0.056), m['seal'], p, 0.011)
  block('Release' + tag, (-h * 0.268, 0.521, 0.281), (0.035, 0.009, 0.047), m['needle'], p, 0.003)
  rail(
    'Belt' + tag,
    [(h * 0.365, 1.112, 0.553), (h * 0.357, 1.064, 0.539), (h * 0.348, 0.373, 0.470)],
    0.017,
    m['weave'],
    p,
    steps=8,
  )


def selector(floor, m):
  p = mount('Transmission', (0, 0.403, -0.186), floor)
  block('ShiftFrame', (0, 0.027, 0), (0.211, 0.106, 0.317), m['trim'], p, 0.037)
  lathe(
    'BootFolds',
    [
      (0.062, 0.073),
      (0.087, 0.076),
      (0.094, 0.061),
      (0.106, 0.064),
      (0.116, 0.051),
      (0.125, 0.054),
      (0.132, 0.041),
      (0.145, 0.044),
      (0.154, 0.020),
      (0.072, 0.010),
    ],
    m['seal'],
    p,
    axis=1,
    steps=44,
  )
  rail('Stem', [(0, 0.135, 0), (0, 0.231, 0.020)], 0.010, m['zinc'], p)
  ellipse('Knob', (0, 0.239, 0.022), (0.037, 0.045, 0.036), m['leather'], p)
  ellipse('SelectorTop', (0, 0.278, 0.022), (0.024, 0.007, 0.024), m['dark'], p)
  for j in range(3):
    rail(
      'GateSlot' + str(j),
      [(0.011 * (j - 1), 0.284, t) for t in [0.010, 0.034]],
      0.00081,
      m['letter'],
      p,
      steps=6,
    )
  rail(
    'GateLine', [(-0.012, 0.284, 0.022), (0.012, 0.284, 0.022)], 0.00082, m['letter'], p, steps=6
  )
  rail('ParkLever', [(-0.045, 0.049, 0.477), (-0.045, 0.125, 0.205)], 0.020, m['seal'], p, steps=16)


def upholstery(floor, doors, m):
  m['thread'] = material('Thread', 0x96A4A8, 0.818)
  m['weave'] = material('Weave', 0x292C38, 0.833)
  lining(floor, m)
  for h, tag in SIDES:
    door(h, tag, doors[tag], m)
    seat(h, tag, floor, m)
  block('Bench', (0, 0.445, 0.917), (1.251, 0.158, 0.528), m['fabric'], floor, 0.074)
  block(
    'RearBacks',
    (0, 0.689, 1.255),
    (1.275, 0.451, 0.179),
    m['leather'],
    floor,
    0.086,
    angles=(0.244, 0, 0),
  )
  block('Shelf', (0, 0.871, 1.567), (1.434, 0.056, 0.527), m['liner'], floor, 0.021)
  block('GateTrim', (0, 0.659, 1.875), (1.392, 0.494, 0.069), m['liner'], floor, 0.025)
  for h, tag in SIDES:
    block(
      'RearSquab' + tag,
      (h * 0.314, 0.692, 1.202),
      (0.477, 0.356, 0.097),
      m['fabric'],
      floor,
      0.037,
      angles=(0.247, 0, 0),
    )
    strap = [
      (h * 0.741, 1.015, 1.523),
      (h * 0.688, 0.917, 1.281),
      (h * 0.539, 0.851, 1.157),
      (h * 0.329, 0.687, 1.101),
      (h * 0.140, 0.534, 1.060),
    ]
    sheet(
      'Sash' + tag,
      [[(x - h * delta, y + delta, z) for delta in [-0.015, 0.015]] for x, y, z in strap],
      m['weave'],
      floor,
      flip=h < 0,
    )
  selector(floor, m)
