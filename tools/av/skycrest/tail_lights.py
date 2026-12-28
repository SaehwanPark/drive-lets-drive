"""Two annular rear lamps per side, a smoked turn signal and a fluted reverse lamp."""

from math import atan2, cos, hypot, sin, tau

from metal import patch
from optics import plate, polish
from quarters import aperture
from stations import AFT, RIDE, SIDES, ramp, span, suffix
from tail import HUB, PAIR, SIGNAL, lens_depth

RINGS = "64 Combination lamp"
REPEATER = "65 Rear turn signal"
REVERSE = "66 Backup lamp"


def ring(side, center):
  mark = (" inner" if center == PAIR[0] else " outer") + suffix(side)

  def point(x, y, d):
    u, h = center + x, HUB + y
    return side * u, h, lens_depth(u, h) + 3.5 - 0.000927 * (x * x + y * y) - d

  def turn(name, profile, material):
    polish(name + mark, profile, point, RINGS, material, flip=side < 0, steps=112)

  # The outer face stays smooth across the dark circular centre, so a
  # window reflection travels over all the rings. Six prisms are pressed
  # into the annulus on the inner face (Y14).
  profile = [(r, 0) for r in span(0, 69.1, 19)]
  profile.extend(
    [(70.2, 0.31), (70.9, 1.1), (71.25, 2.1), (71.2, 9), (70.5, 15), (68.5, 15), (68.5, 5)]
  )
  for a in span(68.5, 33.1, 6)[:-1]:
    profile.extend(
      [
        (a - 0.16, 4.3),
        (a - 0.71, 4.4),
        (a - 2.6, 5.23),
        (a - 4.1, 6.8),
        (a - 5.2, 7.3),
        (a - 5.67, 6.7),
      ]
    )
  profile.extend([(33.25, 5.5), (32.8, 4.2), (32, 4.1)])
  profile.extend((r, 4.1) for r in span(31, 0, 9))

  def divided(x, y, d):
    r = hypot(x, y)
    if 33.4 < r < 68.4 and d > 3.8:
      d += 0.217 * cos(97 * atan2(y, x))
    return point(x, y, d)

  polish("Combination glass" + mark, profile, divided, RINGS, "Ruby", flip=side < 0, steps=291)
  # Fine radial steps on the secondary lens break the direct sightline
  # to the illuminated diffuser at the valleys between the rings.
  for i, r in enumerate(span(39, 68.5, 5)):
    turn(
      "Separator " + str(i),
      [
        (r - 0.19, 10.95),
        (r - 0.172, 9.2),
        (r - 0.08, 8.9),
        (r + 0.08, 8.91),
        (r + 0.14, 9.28),
        (r + 0.194, 10.95),
      ],
      "Red shield",
    )
  # A shadowed centre stop blocks the filament's direct image.
  turn(
    "Central mask",
    [
      (0, 12),
      (10, 12),
      (26, 12.8),
      (30.5, 13.6),
      (32, 15),
      (32.8, 19),
      (32.8, 33),
      (31.3, 35),
      (0, 35),
    ],
    "Red shield",
  )
  turn(
    "Polished cutoff",
    [(31.8, 26), (31.9, 14), (32.4, 12.2), (33, 11.8), (34, 12.3), (34.5, 14), (35, 22)],
    "Lamp holder",
  )
  turn(
    "Outer socket",
    [(65.5, 17), (66.4, 10), (68.3, 9), (69.5, 12), (70, 38), (65, 47), (0, 53)],
    "Baffle",
  )
  turn(
    "Rear parabolic bowl",
    [(0, 52), (29, 52), (37, 49), (46, 45), (55, 39), (63, 27), (66, 17), (67, 16)],
    "Aluminised",
  )
  # Diffuser with angular facets. Output is modulated by the six prisms,
  # darker reflector lip and the centre mask, never the outer cover.
  rows = []
  for j, (r, d) in enumerate(
    [(32, 32), (34, 23), (37, 22), (43, 21), (48, 21), (53, 23), (58, 27), (62, 27), (65, 18)]
  ):
    row = []
    for k, a in enumerate(span(0, tau, 204)[:-1]):
      row.append(
        point(r * cos(a), r * sin(a), d + (k % 2) * 1.34 + (j % 2) * 0.63 + 1.48 * cos(2 * a))
      )
    rows.append(row)
  ob = patch("Brake diffuser" + mark, rows, AFT, RINGS, "Stop", wrap=True)
  # The two lobes visible in Y14 locate the strongest illumination.
  # Estimate the falloff on the *inner* diffuser from two point sources.
  # The illuminance field is static. Only filament power is switched.
  field = ob.data.color_attributes.new(name="Flux", type="FLOAT_COLOR", domain="POINT")
  for vertex, sample in zip(ob.data.vertices, field.data):
    x = abs(vertex.co.x * 1000) - center
    y = vertex.co.z * 1000 + RIDE - HUB
    r = hypot(x, y)
    light = sum((23**2 / (23**2 + (x - bulb) ** 2 + y * y)) ** 1.5 for bulb in (-43, 43))
    light *= (0.02 + 0.98 * ramp(64, 43, r)) * (0.45 + 0.55 * (vertex.index % 2))
    light *= 1 - 0.63 * ramp(14, 57, abs(y))
    sample.color = (light, (0.22 + 0.76 * ramp(65, 45, r)) * light, 0.085 * light, 1)


def auxiliary(side, reverse):
  label = ("Backup" if reverse else "Rear turn") + suffix(side)
  group = REVERSE if reverse else REPEATER
  w, h = (28.9, 44.8) if reverse else (24.9, 37.3)
  cx, cy = (214, 501) if reverse else (SIGNAL, HUB)

  def point(x, y, d):
    # Y14 and MM08: the lower bevel dives into the pocket, the
    # glazed part above it comes out nearly flush with the registration.
    s = 4516.5 + 0.196 * y - 0.0051 * max(0, -y) ** 2 if reverse else lens_depth(cx + x, cy + y)
    return side * (cx + x), cy + y, s - d

  # Moulded matrix at the rear indicators, fine vertical flutes in
  # the lamps down at the registration recess.
  def band(x):
    return 0.5 - 0.5 * cos(x * tau)

  a, b = [], []
  for i, x in enumerate(span(-w, w, (22 if reverse else 16) * 5)):
    row = []
    inner = []
    e = ramp(w - 4, w, abs(x))
    for j, y in enumerate(span(-h + 3 * e, h - 3 * e, 18 if reverse else 22 * 4)):
      bow = 0.63 * (x / w) ** 2 + 0.48 * (y / h) ** 2
      ridge = 0.51 * band(i / 5)
      if not reverse:
        ridge += 0.47 * band(j / 4)
      row.append(point(x, y, bow))
      inner.append(point(x, y, bow + 3.4 + ridge))
    a.append(row)
    b.append(inner)
  plate(label + " cover", a, b, AFT, group, "Pressed glass" if reverse else "Smoked")

  edge = aperture(0, 0, w * 2, h * 2, 4)
  borders = [
    (1.12, 48 if reverse else 19),
    (1.115, 19),
    (1.086, 3),
    (1.062, 0.1),
    (1.028, 0.1),
    (0.981, 1.5),
    (0.94, 8),
    (0.942, 37),
  ]
  rows = [[point(x * f, y * f, d) for x, y in edge] for f, d in borders]
  patch(label + " gasket", rows, AFT, group, "Baffle", wrap=True)
  if reverse:
    rows = [
      [point(x, y, d) for x in span(-27, 27, 21)]
      for y, d in ((-46, 6), (-40, 6), (-30, 7), (-29, 8), (-29, 19))
    ]
    patch(label + " sill", rows, AFT, group, "Baffle")
  rows = []
  for f in span(0.19, 0.984, 14):
    rows.append([point(f * x, f * y, 38 - 28 * f * f + 0.27 * cos(14 * f)) for x, y in edge])
  patch(
    label + " reflector",
    rows,
    AFT,
    group,
    "Lamp holder" if reverse else "Dark reflector",
    wrap=True,
  )
  profile = [(0, 15), (4, 15.5), (8, 18), (9.5, 21), (9.3, 26), (7, 30), (7, 38), (0, 38)]
  polish(
    label + " filament",
    profile,
    point,
    group,
    "Reverse" if reverse else "Indicator",
    flip=side < 0,
    steps=36,
  )


def assemble():
  for side in SIDES:
    for x in PAIR:
      ring(side, x)
    for reverse in (False, True):
      auxiliary(side, reverse)
