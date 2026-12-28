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
  (3310, 839, 0.028),
  (3565, 843, 0),
  (3960, 838, -0.025),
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
window_h = Line(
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


def outer(s, h):
  relief = belt(s) - h
  x = width(s) + 6.6 * ramp(0, 127, relief) - 5.2 * ramp(141, 298, relief)
  x += 1.08 * ramp(0, 13, relief) - 1.10 * ramp(13, 45, relief)
  # The whole lower door rolls in. It is least recessed behind the arches.
  apron = ramp(700, 1280, s) * ramp(3760, 3200, s)
  x -= (20 + 25 * apron) * ramp(480, 311, h)
  x -= 3.6 * ramp(528, 481, h)
  x -= 39 * ramp(510, 333, h) * ramp(3930, 4250, s)
  d = arch_clearance(s, h)
  if s > 2800:
    # The rear quarter is a broad horizontal shelf, not a second concentric
    # wheel flare. It grows out of the door shutline before reaching the arch.
    width_at_sill = envelope(s) - 8.6 * ramp(89, 247, relief)
    shelf = ramp(2852, 3007, s) * ramp(4382, 4181, s)
    x = mix(x, width_at_sill, shelf * ramp(3, 83, relief) * ramp(333, 605, h))
    pull = ramp(68 + 142 * ramp(685, 340, h), 17, d)
  else:
    fade = 149 + 58 * ramp(570, 341, h)
    pull = ramp(fade, 17, fade - 13 * log1p(exp(min(20, (fade - d) / 13))))
  x = mix(x, envelope(s), pull)
  x -= 5.35 * ramp(17, -8, d)
  return x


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
  return x, h, mix(s, z1, t)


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
  k = 8 + 12 * ramp(1380, 1050, s)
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
