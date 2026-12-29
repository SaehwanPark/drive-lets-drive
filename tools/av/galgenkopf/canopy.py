"""Laminated front screen, angled quarter windows and a continuous roof rail.

The three edges of the screen use the same coordinates as the scuttle, the
side glass pillars and the roof. Only the outer skin of glass faces outward.
Interior-facing pieces of the posts have their own sweep.
"""

from math import pi, sin

from flugplatz.form import billet, pair
from kit import material
from meuspath.form import curve, ease, molded, run, seam, skin, tint

from .section import centre, crown, shoulders, station
from .side import flank, lower, throat


def windshield(s, t, z):
  if z >= -326:
    return crown(s, z, t)
  r = (z + 908) / 582
  _, base, _ = centre(s, -908, t)
  x, h, _ = crown(s, -326, t)
  bow = 4 * r * (1 - r)
  x0 = 614 * s * t
  return x0 * (1 - r) + x * r + 9 * s * t * bow, base + (h - base) * r + bow * (47 - 26 * t * t), z


def spray(s, t, z, rise=0):
  x, y, _ = windshield(s, t, z)
  return x, y + rise, z


def cowl_blades(front, m):
  # Short diagonal parked at the passenger corner, long blade horizontal.
  for s, k in pair():
    slant = s > 0

    def edge(u, d, offset=0, slant=slant):
      x = 186 + u * 318 if slant else -379 + u * 526
      z = -891 + (181 * u if slant else 10 * u + 57 * (u - 0.847) ** 2) + offset + 9
      a, _, _ = windshield(1, 1, z)
      return spray(1, x / a, z, d)

    skin(
      'Blade' + k,
      [
        [
          edge(u, 2, -2),
          edge(u, 8, -9),
          edge(u, 16, -5),
          edge(u, 18, 4),
          edge(u, 7, 9),
          edge(u, 2, 3),
        ]
        for u in run(0, 1, 28)
      ],
      m['under'],
      front,
      wrap=True,
      both=True,
    )
    seam('WiperCord' + k, [edge(t, 19, 4) for t in run(0.047, 0.951, 25)], 2, m['mg'], front)
    p0 = edge(0.13 if slant else 0.21, 10, -10)
    x, y, z = edge(0.528, 25, 0)
    billet(
      'WiperKnuckle' + k,
      (x, y, z),
      (42, 18, 30),
      m['wax'],
      front,
      4.2,
      (0, -0.38 if slant else 0, 0),
    )
    seam(
      'WiperLever' + k,
      [p0, edge(0.236, 26, -9), edge(0.37, 29, 4), edge(0.535, 26, 0)],
      6.1,
      m['wax'],
      front,
    )
    seam(
      'DriveLever' + k,
      [edge(0.033, 8, -4), edge(0.16, 15, -6), edge(0.24, 22, -4)],
      4.1,
      m['under'],
      front,
    )


def inset_glass(s, t, z):
  # Bow the lower edge round the parked wipers. The top two corners
  # also ease into the ribbon above the door.
  a = 141 * t**2.67 + 17 * t**12
  b = 31 * t**11
  shift = curve([(-908, 0), (-904, a), (-884, a), (-568, 0.241 * a), (-356, -b), (-326, 0)], z)[0]
  if z <= -904:
    shift = (z + 908) * a / 4
  if z >= -356:
    shift = -(1 - (z + 356) / 30) * b
  return windshield(s, t, z + shift)


def front_glass(s, k, front, m):
  for a, b, label, mat in [
    (-908, -904, 'CowlBack', 'coat'),
    (-904, -884, 'Scuttle', 'wax'),
    (-884, -356, 'Screen', 'laminate'),
    (-356, -326, 'Header', 'wax'),
  ]:
    zs = run(a, b, 37 if mat == 'laminate' else 3)
    for low, high, j, color in [
      (0, 0.919, '', mat),
      (0.919, 0.945, 'Bed', 'coat' if a == -908 else 'wax'),
      (0.945, 1, 'A', 'coat'),
    ]:
      skin(
        label + k + j,
        [[inset_glass(s, t, z) for t in run(low, high, 26 if not j else 5)] for z in zs],
        m[color],
        front,
        flip=s > 0,
      )
  for i, t in enumerate((0.923, 0.948)):
    seam(
      'PillarSeal' + k + str(i),
      [inset_glass(s, t, z) for z in run(-904, -326, 32)],
      3.7 if i else 1.9,
      m['under'],
      front,
    )
  seam(
    'WindscreenSeal' + k, [inset_glass(s, t, -904) for t in run(0, 0.945, 37)], 2.1, m['wax'], front
  )
  post = []
  for z in run(-892, -235, 44):
    blend = ease(-407, -235, z)
    post.append(
      [
        (x - s * d - s * 22 * blend, y - b * (1 - 0.88 * blend), z)
        for t, d, b in [
          (0.908, 0, 1),
          (0.896, 0, 14),
          (0.895, 4, 37),
          (0.913, 7, 52),
          (0.958, 4, 64),
          (0.997, 0, 67),
          (1.021, 0, 48),
          (0.991, 0, 6),
        ]
        for x, y, _ in [windshield(s, t, z)]
      ]
    )
  molded('PillarInner' + k, post, m['velour'], front)
  seam('SealFoot' + k, [windshield(s, t, -908) for t in run(0, 1, 24)], 2.1, m['under'], front)


def bow(s, z, t, inset=0):
  _, u, y, _, _ = station(z)
  x, h, _ = windshield(1, 1, z)
  half = u * (1 - t) + x * t + (0.176 * (u - x) + 4) * (4 * t * (1 - t))
  return s * (half - inset), y + (h - y) * t, z


def margin(z):
  return curve(
    [
      (-788, 0.251, 0.319),
      (-748, 0.079, 0.459),
      (-614, 0.056, 0.614),
      (-383, 0.046, 0.747),
      (-161, 0.04, 0.79),
      (158, 0.056, 0.79),
      (280, 0.059, 0.786),
      (366, 0.056, 0.769),
      (511, 0.054, 0.719),
      (695, 0.089, 0.537),
      (801, 0.163, 0.357),
      (847, 0.214, 0.248),
    ],
    z,
  )


def position(s, z, v, inset=0):
  # Shear the B post back into the rail, fading the shear on the long panes.
  x = z + 116 * ease(-161, 216, z) * ease(764, 326, z) * v
  a, b = margin(x)
  return bow(s, x, a + (b - a) * v, inset)


def window(s, k, par, m):
  for i, (low, high) in enumerate(((-908, -788), (847, 969))):
    skin(
      'Closed' + k + str(i),
      [[bow(s, z, v) for v in run(0, 1, 21)] for z in run(low, high, 12)],
      m['coat'],
      par,
      flip=s < 0,
    )
  for j, (lo, hi) in enumerate(((0, 0), (1, 1))):
    band = []
    for z in run(-788, 847, 96):
      a, b = margin(z)
      band.append([bow(s, z, v) for v in run(b if lo else 0, 1 if hi else a, 9)])
    skin('RailBand' + k + str(j), band, m['coat'], par, flip=s < 0)
    seal = [position(s, z, lo) for z in run(-788, 847, 103)]
    seam('Drip' + k + str(j), seal, 3.25, m['under'], par)
    skin(
      'SealBed' + k + str(j),
      [[(x - s * d, y + (7 if j else -4) * d / 17, z) for d in (0, 4, 8, 17)] for x, y, z in seal],
      m['wax'],
      par,
      both=True,
    )
  for i, (low, high, label, mat) in enumerate(
    (
      (-788, 226, 'DoorPane', 'laminate'),
      (226, 251, 'SealB', 'wax'),
      (251, 317, 'PillarB', 'tray'),
      (317, 847, 'Quarter', 'rearGlass'),
    )
  ):
    skin(
      label + k,
      [
        [position(s, z, v, 4) for v in run(0, 1, 16)]
        for z in run(low, high, 54 if high - low > 100 else 8)
      ],
      m[mat],
      par,
      flip=s < 0,
    )
    seam(
      'Upright' + k + str(i), [position(s, low, v, 3) for v in run(0, 1, 23)], 3.62, m['under'], par
    )
  seam('Shade' + k, [position(s, 847, v) for v in run(0, 1, 5)], 4.5, m['wax'], par)
  rows = []
  for v in run(0, 1, 22):
    rows.append(
      [
        position(s, z, v, d)
        for z, d in [(237, 5), (236, 18), (246, 42), (288, 50), (311, 29), (315, 5)]
      ]
    )
  molded('PostLining' + k, rows, m['velour'], par)


def upper(s, z, t):
  return curve([(i / 15, *p) for i, p in enumerate(shoulders(s, z))], t)


def closure(s, k, par, m):
  # The opening is carried onto the roof, round the quarter glass and over
  # the sculpted side. Follow each mould closely to keep the joint dark.
  seal = [crown(s, 373, t) for t in run(0.251, 1, 28)]
  seal += [bow(s, 373 - 31 * t, 1 - t * 0.226) for t in run(0.05, 1, 18)]
  seam('RoofCut' + k, seal, 2.21, m['under'], par)
  seam(
    'HingeCut' + k,
    [crown(s, z, 0.251 + 0.57 * ease(-179, -326, z)) for z in run(-326, 373, 31)],
    1.72,
    m['wax'],
    par,
  )
  line = [bow(s, 240, 0.055 * (1 - v)) for v in run(0, 1, 9)]
  line.extend(upper(s, 240 + 114 * ease(0.08, 0.86, t), t) for t in run(0.017, 1, 44))
  line.extend(flank(s, 354 - 69 * t, t) for t in run(0.025, 1, 21))
  line.extend(throat(s, 285 - 84 * t, t) for t in run(0.022, 1, 36))
  line.extend(lower(s, 201)[1:5])
  seam('LatchCut' + k, line, 2.26, m['under'], par)
  seam(
    'LeadingJoint' + k,
    [upper(s, -731 - 177 * (1 - (1 - t) ** 1.8), t) for t in run(0, 1, 36)],
    2.4,
    m['under'],
    par,
  )
  points = [
    (0, 0.253, 248),
    (1, 0.25, 298),
    (2, 0.275, 333),
    (3, 0.32, 337),
    (4, 0.444, 313),
    (5, 0.469, 278),
  ]
  seam(
    'Handle' + k,
    [upper(s, z, t) for t, z in (curve(points, v) for v in run(0, 5, 33))],
    1.64,
    m['under'],
    par,
  )
  seam(
    'ChargeDoor' + k,
    [bow(s, 853 + 71 * sin(t), 0.649 + 0.264 * sin(t + pi * 0.5)) for t in run(0, 2 * pi, 54)],
    1.5,
    m['wax'],
    par,
  )


def glazing(front, waist, m):
  m.update(
    laminate=tint(material('SolarGreen', 0x54747E, 0.118, 0.377), 0.243),
    rearGlass=tint(material('QuarterTint', 0x324952, 0.133, 0.411), 0.37),
  )
  for s, k in pair():
    front_glass(s, k, front, m)
    window(s, k, waist, m)
    closure(s, k, waist, m)
  cowl_blades(front, m)
