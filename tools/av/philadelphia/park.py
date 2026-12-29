"""Original street fittings in metres, local y up. No image textures."""

from itertools import pairwise
from math import cos, pi, sin, tau

from forms import Part

verdigris = 0x367F71
bloom = 0x7AB7A2
bronze = 0x7F5A33
wood = 0x54352B
night = 0x283337
gilt = 0xCF944A
sand = 0xE6BD85


def lathe(part, x, z, profile, n=10):
  for (y, r, _), (y1, r1, ink) in pairwise(profile):
    part.rod((x, y, z), (x, y1, z), r, r1, ink, n)


def ripple(p, x, y, z, rx, ry, rz, tint):
  for i in range(-3, 3):

    def point(j, k):
      a = j * pi / 6
      b = k * tau / 12
      return x + cos(a) * rx * cos(b), y + sin(a) * ry, z + cos(a) * rz * sin(b)

    for k in range(12):
      ring = [point(i, k), point(i + 1, k), point(i + 1, k + 1), point(i, k + 1)]
      if i == -3:
        ring.pop()
      if i == 2:
        ring.pop(1)
      p.face(ring, tint, shade=0.83 + i * 0.124)


def spout():
  # A bronze turtle worked into a nearly flush spray ring. +Z aims inwards.
  p = Part('Spout')
  p.rod((0, -0.012, 0), (0, 0.015, 0), 0.458, 0.451, 0x5D543C, 28, caps=True)
  for i in range(32):
    a = i * tau / 32
    u, v = cos(a), sin(a)
    p.rod((u * 0.316, 0.018, v * 0.316), (u * 0.418, 0.018, v * 0.418), 0.012, 0.016, night, 5)
  for a in (-1, 1):
    for b in (-1, 1):
      p.rod(
        (0.084 * a, 0.048, 0.095 * b),
        (0.243 * a, 0.027, 0.19 * b),
        0.061,
        0.026,
        verdigris,
        caps=True,
      )
  ripple(p, 0, 0.052, 0, 0.168, 0.096, 0.217, verdigris)
  ripple(p, 0, 0.064, 0.212, 0.071, 0.063, 0.097, bloom)
  for x in (-0.04, 0.04):
    ripple(p, x, 0.099, 0.254, 0.012, 0.013, 0.014, bronze)
  for i in range(6):
    a = i * tau / 6
    p.rod((0, 0.149, 0), (0.165 * cos(a), 0.093, 0.192 * sin(a)), 0.009, 0.013, bloom, 6)
  p.rod((0, 0.075, 0.25), (0, 0.119, 0.311), 0.046, 0.032, bronze, n=12, caps=True)
  p.rod((0, 0.119, 0.311), (0, 0.121, 0.314), 0.022, 0.022, 0x0C171B, n=12, caps=True)
  return [p]


def lamp():
  p = Part('Flambeau')
  opal = Part('Flames')
  lathe(
    p,
    0,
    0,
    [
      (0, 0.215, bronze),
      (0.09, 0.218, night),
      (0.138, 0.183, bronze),
      (0.34, 0.156, night),
      (0.489, 0.16, night),
      (0.68, 0.093, bronze),
      (0.713, 0.13, verdigris),
      (0.84, 0.077, bronze),
      (2.799, 0.055, night),
      (2.917, 0.111, bronze),
      (2.945, 0.104, gilt),
      (3.061, 0.082, verdigris),
      (3.295, 0.048, night),
      (3.445, 0.047, bronze),
    ],
  )
  for i in range(5):
    a = pi * i / 2 + pi / 4
    u = cos(a)
    v = sin(a)
    r = 0.48 if i else 0
    h = 3.16 if i else 3.439
    if r:
      start = (0, 2.768, 0)
      for j in range(1, 10):
        t = j / 9
        f = 1 - (t - 1) ** 2
        pt = (r * f * u, h - 0.065 - 0.91 * t * (1 - t) - 0.326 * (1 - t), r * f * v)
        p.rod(start, pt, 0.039, 0.036, bronze, 6)
        start = pt
      p.rod((0, 2.944, 0), (r * u, 3.06, r * v), 0.025, 0.024, verdigris)
    x, z = r * u, r * v
    lathe(
      p,
      x,
      z,
      [
        (h - 0.103, 0.085, bronze),
        (h - 0.065, 0.128, night),
        (h, 0.081, bronze),
        (h + 0.05, 0.143, verdigris),
        (h + 0.073, 0.139, gilt),
      ],
    )
    ripple(opal, x, h + 0.224, z, 0.178, 0.211, 0.17, 0xFFF0CD)
    lathe(
      p,
      x,
      z,
      [
        (h + 0.385, 0.139, verdigris),
        (h + 0.421, 0.144, bronze),
        (h + 0.495, 0.032, verdigris),
        (h + 0.576, 0.004, gilt),
      ],
    )
  return [p, opal]


def crest():
  p = Part('Palmette')
  p.cuboid((0, 0.089, 0), (1.38, 0.178, 0.61), verdigris)
  p.cuboid((0, 0.201, 0), (1.26, 0.073, 0.499), bronze)
  for j in range(-5, 6):
    a = j * pi / 12
    high = 1.75 - abs(j) * 0.119
    normal = cos(a), -sin(a)

    def leaf(t, side, high=high, a=a, normal=normal):
      w = sin(pi * t) ** 0.65 * 0.159 * side
      d = t * high
      return (
        sin(a) * d + w * normal[0],
        0.26 + cos(a) * d + w * normal[1],
        0.09 * sin(pi * t) + 0.101 * (1 - abs(side)),
      )

    for i in range(6):
      for side in [-1, 1]:
        p.plate(
          leaf(i / 6, 0),
          leaf(i / 6, side),
          leaf((i + 1) / 6, side),
          leaf((i + 1) / 6, 0),
          verdigris if side == 1 else bloom,
        )
    p.rod((0, 0.239, 0.08), leaf(0.8, 0), 0.031, 0.022, 0x5F958A)
  for sign in (-1, 1):
    last = (0, 0.24, 0.112)
    for j in range(16):
      a = tau * j / 15
      r = 0.32 - 0.174 * j / 15
      pt = (sign * (0.54 - r * cos(a)), 0.545 + r * sin(a), 0.143)
      p.rod(last, pt, 0.054, 0.049, bloom)
      last = pt
  ripple(p, 0, 0.471, 0.163, 0.214, 0.273, 0.152, verdigris)
  return [p]


def arch():
  # Spring line at y=0. Scale by the actual number of metres per atlas pixel.
  p = Part('Archivolt')
  dots = Part('Beads')
  for j in range(13):
    lo = pi * (j + 0.02) / 13
    hi = pi * (j + 0.98) / 13
    depth = 0.213 if j == 6 else 0.152

    def pt(a, r, z):
      return r * cos(a), r * 0.68 * sin(a), z

    ink = sand if j == 6 else (0xB09472 if j % 2 else 0xCCB293)
    r = 2.465 if j == 6 else 2.346
    p.plate(pt(lo, 1.93, depth), pt(lo, r, depth), pt(hi, r, depth), pt(hi, 1.93, depth), ink)
    for s in (lo, hi):
      p.plate(pt(s, 1.93, -0.015), pt(s, 1.93, depth), pt(s, r, depth), pt(s, r, -0.015), wood)
    for radius, color in [(1.93, wood), (r, 0x836B59)]:
      p.plate(
        pt(lo, radius, depth),
        pt(lo, radius, -0.015),
        pt(hi, radius, -0.015),
        pt(hi, radius, depth),
        color,
      )
    for k in range(2):
      a = lo + (k * 0.55 + 0.225) * (hi - lo)
      dots.rod(pt(a, 2.07, depth), pt(a, 2.07, depth + 0.07), 0.061, 0.059, 0xC0DEFF, 8, caps=True)
  for i in range(9):
    p.rod((0, 0, 0.065), pt(i * pi / 8, 1.94, 0.06), 0.056, 0.045, bronze, 6)
  p.cuboid((0, -0.04, 0.041), (4.32, 0.091, 0.126), wood)
  for side in (-1, 1):
    p.cuboid((2.12 * side, -0.098, 0.094), (0.505, 0.192, 0.214), sand)
  return [p, dots]


def pennant(name, tones, kind):
  p = Part(name)
  p.rod((0, 6.82, 0), (2.088, 6.82, 0), 0.046, 0.032, 0x5B6565, 8, caps=True)
  p.rod((1.55, 6.82, 0), (0, 7.175, 0), 0.019, 0.019, 0x6B6A65, 6)
  ripple(p, 2.095, 6.825, 0, 0.056, 0.053, 0.053, gilt)

  def fold(s, t):
    x = 0.173 + 1.78 * s + 0.071 * sin(t * pi) * sin(s * pi)
    y = 6.811 - 2.499 * t + 0.069 * cos(s * tau) * t
    z = t * (0.11 + 0.178 * sin(2.66 * pi * s + 1.24 * t) + 0.041 * cos(5 * pi * s - 2 * t))
    return x, y, z

  for i in range(15):
    for j in range(18):
      a = i / 15
      b = (i + 1) / 15
      c = j / 18
      d = (j + 1) / 18
      tint = tones[(i // 5) if kind == 0 else (j // 6)]
      if kind == 2:
        tint = tones[1] if i in [4, 5, 6] or j in [7, 8, 9] else tones[0]
        if i == 5 or j == 8:
          tint = tones[2]
      p.plate(fold(a, c), fold(a, d), fold(b, d), fold(b, c), tint)
  for i in range(15):
    x, y, z = fold(i / 15, 1)
    a, b, c = fold((i + 1) / 15, 1)
    p.rod((x, y, z), (a, b, c), 0.012, 0.013, gilt, 5)
  return [p]


def components():
  return [
    crest(),
    lamp(),
    spout(),
    arch(),
    pennant('Weave', (0x1F6676, 0xFCEAC5, 0xB84432), 0),
    pennant('Bands', (0x315884, 0xFBCA6B, 0xAC4E3B), 1),
    pennant('Grid', (0x213965, 0xE3DDCF, 0xAD3935), 2),
  ]


def exhibit(place):
  place('Archivolt Beads', -2.95, 1.251, 0)
  place('Flambeau Flames', 0.014, 0, -0.455)
  place('Palmette', 1.692, 0, 0.291)
  place('Spout', -0.781, 0, 1.846, scale=(3, 3, 3))
  for i, k in enumerate(['Weave', 'Bands', 'Grid']):
    place(k, -4.6 + i * 2.76, -0.681, -1.302, scale=(1.17, 0.891, 1.17))
  return (5.6, -15.453, 6.4), (0, 0, 2.71)
