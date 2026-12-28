"""Continuous shoulder and arch surfaces, split into bolt-on and welded panels."""

from math import exp, hypot, log1p

from bonnet import skin
from stations import Line, hermite, mix, ramp

# x and h at the main reflection break. The crease starts soft above the
# turn signal and gradually tightens by the front edge of the door.
belt = Line(
  (390, 603, 0.32),
  (425, 621, 0.43),
  (615, 685, 0.30),
  (815, 735, 0.16),
  (970, 748, 0.051),
  (1190, 758, 0.067),
  (1553, 779, 0.046),
  (2280, 801, 0.025),
  (2850, 816, 0.021),
  (3540, 831, 0.016),
  (4060, 838, 0.008),
  (4340, 840, 0),
  (4420, 832, -0.15),
)
width = Line(
  (390, 796, 0.56),
  (425, 814, 0.36),
  (533, 837, 0.115),
  (700, 853, 0.065),
  (925, 860, 0),
  (1170, 855, -0.031),
  (1553, 836, -0.029),
  (2030, 827, -0.006),
  (2550, 823, -0.01),
  (2850, 818, 0),
  (3020, 822.9, 0.055),
  (3240, 841.7, 0.088),
  (3420, 854.2, 0.039),
  (3565, 856.8, 0),
  (3720, 854.9, -0.025),
  (3950, 841.8, -0.069),
  (4110, 831.5, -0.054),
  (4275, 820, -0.11),
  (4390, 804, -0.19),
  (4470, 782, -0.38),
)
# Upper limit of each arch flare. A narrow bevel breaks the broad reflection.
envelope = Line(
  (420, 815, 0.34),
  (570, 849, 0.14),
  (749, 872.94, 0.06),
  (952, 876.44, 0),
  (1124, 873.94, -0.047),
  (1265, 866, -0.078),
  (1378, 850, -0.125),
  (1510, 843, -0.036),
  (2550, 839, 0),
  (3000, 845, 0.046),
  (3200, 861, 0.097),
  (3350, 874, 0.05),
  (3564, 877.5, 0),
  (3730, 875, -0.034),
  (3928, 852, -0.18),
  (4070, 844, -0.056),
  (4470, 806, -0.16),
)
window_x = Line(
  (1518, 727.7, 0.38),
  (1616, 779, 0.0),
  (2130, 762),
  (2821, 746),
  (3360, 720),
  (3800, 680),
  (4386, 656, -0.03),
)
_window_h = Line(
  (1518, 921.28, -0.17),
  (1616, 891, 0),
  (2420, 923),
  (2821, 936),
  (3340, 942),
  (3800, 961, 0.012),
  (4386, 943, -0.096),
)
station_shift = Line(
  (425, -149, 1.04),
  (580, -36, 0.47),
  (802, 0, 0),
  (1290, 0, 0),
  (1458, 30, 0.36),
  (1553, 63, 0.08),
  (2850, -29, -0.024),
  (3340, -12),
  (3800, 3, 0),
  (4386, -24, -0.035),
)
REVEAL = 150


def arch_clearance(s, h):
  if s < 2280:
    return hypot(s - 952, max(0, h - 330)) - 378
  return hypot((s - 3564) * 365 / 372, max(0, h - 330)) - 365


# The flare is a pressing that extends beyond the opening, not an offset
# of the wheel arch. Define the break in vehicle coordinates, independently
# of the diagonal parametric cuts at either end of the A pillar.
front_break = Line(
  (590, 850, 0.14),
  (720, 864.8, 0.083),
  (865, 873.6, 0.027),
  (950, 874.7, 0),
  (1040, 873.1, -0.039),
  (1180, 861, -0.094),
  (1300, 849.7, -0.070),
  (1440, 840.9, -0.053),
  (1553, 836, -0.029),
)
rear_break = Line(
  (2430, 830, 0),
  (2610, 828.1, -0.008),
  (2750, 827.8, 0.005),
  (2850, 829, 0.021),
  (3020, 837.2, 0.073),
  (3240, 860.8, 0.104),
  (3420, 874.9, 0.04),
  (3564, 877.5, 0),
  (3720, 875, -0.039),
  (3920, 856.7, -0.092),
  (4090, 847.8, -0.041),
  (4280, 831, -0.14),
  (4380, 808, -0.21),
)
lower_roll = Line(
  (305, 45, -0.1),
  (330, 41, -0.196),
  (417, 17.6, -0.29),
  (466, 5.4, -0.18),
  (482, 3.6, -0.066),
  (535, 0, 0),
)


def crease(s):
  return mix(width(s), front_break(s), ramp(590, 830, s) * ramp(1553, 1350, s))


def fair_to_edge(d, length):
  return max(0, 1 - max(0, d) / length) ** 2


def quarter_roll(s):
  # The return underneath the pressed line gets taller as the rear wing
  # swells. Its top derivative also belongs to the panel above the line.
  swell = max(0, rear_break(s) - width(s))
  drop = 88 + swell
  return swell, drop, ramp(2380, 2840, s) * ramp(4370, 4170, s)


def outer(s, h):
  relief = belt(s) - h
  d = arch_clearance(s, h)
  edge = envelope(s)
  x = crease(s)
  rise = 6.6 * ramp(0, 127, relief) - 5.2 * ramp(141, 298, relief)
  rise += 1.08 * ramp(0, 13, relief) - 1.10 * ramp(13, 45, relief)
  x += rise * mix(1, ramp(0, 12, edge - x), ramp(650, 830, s) * ramp(1250, 1060, s))
  apron = ramp(700, 1280, s) * ramp(3760, 3200, s)
  x -= (20 + 25 * apron) * ramp(480, 311, h) + 3.6 * ramp(528, 481, h)
  plain = width(s) + rise - lower_roll(h)
  x = mix(x, plain, ramp(1150, 1330, s) * ramp(3340, 3170, s) * ramp(610, 500, h))
  x -= 39 * ramp(510, 333, h) * ramp(3930, 4250, s)
  if s > 2200:
    # A single roll from the door line to the broad shoulder. The slope is
    # steepest at the break and decreases toward the arch. Keeping its height
    # monotonic prevents a reflected strip doubling back into a closed loop.
    delta, drop, amount = quarter_roll(s)
    section = 1 - (1 - min(1, max(0, relief) / drop)) ** 2
    shoulder = width(s) + delta * section
    shoulder -= 8.2 * ramp(113, 317, relief)
    x = mix(x, shoulder, amount * ramp(329, 617, h))
    pull = ramp(68 + 132 * ramp(685, 340, h), 17, d)
    lower = ramp(642, 379, h) * ramp(3520, 3188, s)
    pull = mix(pull, fair_to_edge(d, 494), lower)
    edge -= lower * (24 * ramp(496, 318, h) + 5)
    # Let the rear blister emerge over a long run on both sides,
    # from the door to the start of the inward lip. An arch-width
    # blend made a second diagonal shoulder visible under a diffuse sky.
    blend = ramp(2700, 3010, s) * ramp(4290, 3970, s) * ramp(815, 729, h)
    reach = 494 - 246 * ramp(346, 763, h)
    pull = mix(pull, fair_to_edge(d, reach), blend)
  else:
    fade = 149 + 58 * ramp(570, 341, h)
    pull = ramp(fade, 17, fade - 13 * log1p(exp(min(20, (fade - d) / 13))))
    lower = ramp(1090, 1330, s) * ramp(635, 378, h)
    pull = mix(pull, fair_to_edge(d, 315), lower)
    edge -= lower * (11 * ramp(500, 318, h) + 2.4)
    # Keep the real opening width, without moving the reflection break
    # when a wider arch happens to pass just below it.
    pull *= mix(1, ramp(0, 33, relief), ramp(625, 805, s) * ramp(1460, 1290, s))
  x = mix(x, edge, pull)
  if 600 < s < 1460:
    # Run a single radius down to the lip. A sudden second flare here
    # would reflect the strip twice above the back of the front wheel.
    start = crease(s)
    delta = max(0, edge - start)
    weight = ramp(600, 734, s) * ramp(1460, 1240, s)
    run = 31 + 13 * delta
    radius = 1 - (1 - min(1, max(relief, 0) / run)) ** 2
    x = mix(x, start + delta * radius, weight * ramp(566, 650, h))
  x -= mix(5.35, 2.75, lower) * ramp(17, -8, d)
  return x


# Between the bonnet corner and the door the outline traverses the curved
# panel diagonally. Cut the opening out of a continuous surface here. Letting
# that short diagonal dictate the entire section would leave a ripple.
HEEL_SLOPE = 0.103


def section_factor(z):
  if z <= 1518:
    x, h, _ = skin(1, z)
    x += 3.7
    h -= 0.72
  else:
    x, h = window_x(z), _window_h(z)
  d = h - belt(z)
  return (crease(z) - x - HEEL_SLOPE * d) / d**2


heel_factor = Line(
  (1518, section_factor(1518), (section_factor(1518) - section_factor(1517.9)) * 10),
  (1616, section_factor(1616), (section_factor(1616.1) - section_factor(1616)) * 10),
)


def window_h(s):
  if 1518 < s < 1616:
    k = heel_factor(s)
    rise = ((HEEL_SLOPE**2 + 4 * k * (crease(s) - window_x(s))) ** 0.5 - HEEL_SLOPE) / (2 * k)
    return belt(s) + rise
  return _window_h(s)


def front_section(z, h):
  k = heel_factor(z) if 1518 < z < 1616 else section_factor(z)
  rise = h - belt(z)
  return crease(z) - rise * (HEEL_SLOPE + k * rise)


def rear_slope(s):
  swell, drop, blend = quarter_roll(s)
  return HEEL_SLOPE + blend * 2 * swell / drop


def deck_slope(s):
  # Derivative at the welded top of the quarter, shared with the C-pillar.
  return 2 * (width(s) - window_x(s)) / (window_h(s) - belt(s)) - rear_slope(s)


def rear_section(s, h):
  # A shallow break followed by one convex section. Interpolate the
  # distances in real vertical planes, independent of the sloping cut used
  # to trim the backlight and the glass. Its reflection cannot fold back.
  rise = h - belt(s)
  fraction = rise / (window_h(s) - belt(s))
  return width(s) - (width(s) - window_x(s)) * fraction**2 - rear_slope(s) * rise * (1 - fraction)


def upper(s, t):
  h0 = belt(s)
  x0 = outer(s, h0)
  shift = station_shift(s)
  if s + shift <= 1518:
    x1, h1, z1 = skin(1, s + shift)
    x1 += 3.7
    h1 -= 0.72
  else:
    x1, h1, z1 = window_x(s + shift), window_h(s + shift), s + shift
  # The starting tangent belongs to the side wall. Leading and trailing
  # quarters curl up to a flatter crown than the glass-to-door reveal.
  arch = max(ramp(1720, 1470, s), ramp(3260, 3780, s))
  rad = ramp(1140, 420, s)
  u = 1 - t
  bulge = max(0, x0 - outer(s, h0 + 1))
  tangent = 4 + bulge * (h1 - h0) * 0.395
  x = (
    x0 * u**3
    + 3 * (x0 - tangent) * t * u * u
    + 3 * mix(x0, x1, 0.80 - 0.24 * arch) * u * t * t
    + x1 * t**3
  )
  h = (
    h0 * u**3
    + 3 * mix(h0, h1, 0.415) * t * u * u
    + 3 * (h1 - (28 - 16 * arch + 14 * rad)) * u * t * t
    + h1 * t**3
  )
  z = mix(s, z1, t)
  if 700 < z < 2320:
    x = mix(x, front_section(z, h), ramp(700, 997, z) * ramp(2320, 1890, z))
  if z >= 1890:
    x = mix(x, rear_section(z, h), ramp(1890, 2430, z))
  return x, h, z


def raw(s, v):
  if v >= 0:
    x, h, z = upper(s, v / REVEAL)
  else:
    z, h = s, belt(s) + v
    x = outer(s, h)
  return x, h, z


def corner(side, station, v):
  # The quarter rolls onto the tail in the same stamping. The extension
  # of the parameter grid narrows to zero at the end of the belt.
  k = v / REVEAL
  start = body(side, 4386, v)
  if k <= 0:
    return start
  t = (station - 4386) / (160 * k)
  prev = body(side, 4385.5, v)
  stop = (
    start[0] - 3.3 * side * k,
    mix(start[1], 847 - 4.78 * (1 - k) ** 2, ramp(0, 0.08, k)),
    4385.68 + 39.32 * (1 - (1 - k) ** 2),
  )
  tangent = (-4 * side, -149, 11)
  return tuple(
    hermite(start[i], stop[i], 2 * (start[i] - prev[i]) * 106 * k, tangent[i] * k, t)
    for i in range(3)
  )


def body(side, s, v):
  if s > 4386:
    return corner(side, s, v)
  # Blend through the belt in 3-D. The front arch swallows most of the
  # character line, while the flatter door keeps a narrow specular break.
  # Keep the blending strip above the return at the crown of the arch.
  k = 8 + 12 * ramp(1380, 1050, s) - 3.2 * ramp(2380, 2860, s)
  if abs(v) < k:
    a, b = raw(s, -k), raw(s, k)
    c, d = raw(s, -k - 0.4), raw(s, k + 0.4)
    r = (v + k) / (2 * k)
    x, h, z = (
      hermite(a[i], b[i], 5 * k * (a[i] - c[i]), 5 * k * (d[i] - b[i]), r) for i in range(3)
    )
  else:
    x, h, z = raw(s, v)
  return side * x, h, z
