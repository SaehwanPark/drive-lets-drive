"""Closed thumbs over the rubber and free fingertips at the rear paddles."""

from math import cos, sin, tau

from flugplatz.form import pair, path, print_on
from kit import local, material, mount
from mathutils import Vector
from meuspath.form import curve, molded, run, seam, skin, xyz

from .yoke import GRIP, HUB, PITCH


def glove(grip, s, k, m):
  cuff = mount('Cuff' + k, xyz((s * 24, -16, 79)), grip)
  sections = [
    (-23, 24, 2, 8, 34),
    (-12, 27, 1, 13, 42),
    (5, 28, 1, 14, 45),
    (17, 24, -1, 17, 44),
    (32, 15, -3, 25, 45),
    (44, 14, -7, 32, 44),
    (63, 19, -11, 33, 39),
    (76, 23, -16, 36, 38),
    (93, 25, -16, 32, 35),
  ]

  def hand(z, a, h=0):
    x, y, r, d = curve(sections, z)
    return (s * (x + (r + h) * cos(a)), y + (d + h) * sin(a), z)

  molded(
    'Palm' + k,
    [[hand(z, a) for a in run(0, tau, 34)[:-1]] for z in run(-23, 93, 34)],
    m['palm'],
    grip,
  )
  skin(
    'Welt' + k,
    [[hand(z, a, 1.1) for a in run(-1.49, 1.48, 22)] for z in run(-12, 71, 33)],
    m['knit'],
    grip,
    both=True,
  )
  for i, t in enumerate((-1.38, 1.36)):
    seam(
      'Overlock' + k + str(i), [hand(z, t, 1.91) for z in run(-8, 67, 22)], 1.81, m['silver'], grip
    )
  for j in range(3):
    seam(
      'KnuckleTick' + k + str(j),
      [hand(z, 0.43 - 0.38 * j - 0.29 * z / 25, 2.21) for z in run(-10 + j, 15 + j * 4, 12)],
      1.93,
      m['binding'],
      grip,
    )
  for j, (a, b, hue) in enumerate(
    ((32, 39, 'binding'), (59, 64, 'silver'), (65, 86, 'under'), (86, 91, 'binding'))
  ):
    skin(
      'GloveBand' + k + str(j),
      [[hand(z, t, 2.73) for t in run(0, tau, 24)[:-1]] for z in run(a, b, 6)],
      m[hue],
      grip,
      wrap=True,
      both=True,
    )
  seam('Elastomer' + k, [hand(85, t, 3.14) for t in run(0, tau, 34)], 2.16, m['under'], grip)
  print_on(
    'HandSigil' + k,
    'V4',
    lambda u, v: hand(48 - s * u, 0.037 * v, 3),
    12,
    m['silver'],
    grip,
    0.21,
    0.14,
    0.99,
  )
  fingers = mount('Fingers' + k, xyz((s * 27, 0, -15)), grip)
  # The pads of index and middle fingers meet the long middle blade.
  # Ring and short finger curl under the central spoke.
  for i, (y, x, z, r) in enumerate(
    ((30, -53, -23, 10.66), (10, -54, -21, 10.59), (-11, -44, -17, 10.22), (-30, -41, -11, 9.81))
  ):
    finger = mount('Finger' + k + str(i), xyz((0, y, 0)), fingers)
    track = path(
      [(s * 4, 0, 7), (-s * 2, 0, -5), (-s * 14, -1, -14), (-s * 27, -1, -16), (x * s, -2, z)]
    )
    seam('Phalanges' + k + str(i), track, r, m['knit'], finger, 12)
    seam(
      'Touch' + k + str(i),
      path([(x * s + s * 7, -2, z), (x * s, -3, z + 3), (x * s, -4, z + 6)]),
      r * 0.876,
      m['palm'],
      finger,
      12,
    )
    seam(
      'Binding' + k + str(i),
      [(a, b + r * 0.66, c - r * 0.71) for a, b, c in track[1:-2]],
      1.44,
      m['silver'],
      finger,
      7,
    )
  seam(
    'Thumb' + k,
    path(
      [(s * 12, 2, 46), (-s * 11, 9, 37), (-s * 22, 18, 30), (-s * 19, 26, 21), (-s * 9, 30, 19)]
    ),
    12.8,
    m['knit'],
    grip,
    14,
  )
  seam(
    'Pad' + k,
    path([(-s * 12, 27, 20), (-s * 8, 31, 18), (-s * 6, 31, 17)]),
    10.2,
    m['palm'],
    grip,
    13,
  )
  seam(
    'ThumbEdge' + k,
    path([(-s * 7, 25, 42), (-s * 17, 27, 38), (-s * 18, 34, 31), (-s * 14, 40, 26)]),
    1.99,
    m['binding'],
    grip,
  )
  return cuff


def link(p, s, k, upper, m):
  length = 326 if upper else 318
  name = ('Upper' if upper else 'Lower') + k
  part = mount(name, xyz((s * 173, 580, 64)) if upper else (0, 0, 0), p)
  part['span'] = length * 0.001
  rows = (
    [
      (-38, 26, 36),
      (-18, 51, 59),
      (35, 62, 72),
      (90, 58, 62),
      (185, 54, 55),
      (270, 48, 44),
      (326, 45, 43),
      (363, 30, 27),
    ]
    if upper
    else [
      (-31, 21, 27),
      (-7, 44, 42),
      (64, 49, 53),
      (116, 46, 48),
      (179, 39, 41),
      (221, 46, 45),
      (264, 41, 42),
      (311, 38, 39),
      (329, 31, 33),
    ]
  )

  def post(z, a, h=0):
    w, d = curve(rows, z)
    # Folds settle into the elbow and fall across the grain.
    taper = (max(0, z - 162) if upper else max(0, 149 - z)) / 198
    wrinkle = (
      (1.7 + 3.84 * taper)
      * sin(2 * a + z * 0.037 + sin(0.027 * z))
      * sin(z * 0.14 + 2.63 * cos(a + z * 0.046))
    )
    return ((w + h + wrinkle) * cos(a), (d + h + wrinkle * 0.737) * sin(a), z)

  zs = run(rows[0][0], rows[-1][0], 57)
  molded('Sleeve' + name, [[post(z, a) for a in run(0, tau, 36)[:-1]] for z in zs], m['suit'], part)
  centre = s * 1.48
  skin(
    'Gusset' + name,
    [[post(z, a, 1.93) for a in run(centre - 1, centre + 1, 13)] for z in zs],
    m['under'],
    part,
    both=True,
  )
  for i, t in enumerate((centre - 0.99, centre + 0.99)):
    seam('Fold' + name + str(i), [post(z, t, 2.69) for z in zs], 2.59, m['binding'], part)
  if not upper:
    for j, (a, b, t) in enumerate(
      ((200, 318, 'knit'), (202, 209, 'binding'), (213, 215, 'silver'), (294, 304, 'binding'))
    ):
      skin(
        'RibCuff' + name + str(j),
        [
          [post(z, v, 3 + min(j, 1) * 1.36) for v in run(0, tau, 27)[:-1]]
          for z in run(a, b, 22 if j == 0 else 4)
        ],
        m[t],
        part,
        wrap=True,
        both=True,
      )
  return part


def arms(spec, p, m):
  m.update(knit=material('RaceKnit', 0x272B32, 0.852), palm=material('GripPad', 0x4A4C50, 0.742))
  eye = spec['cameras']['Eye']
  for s, k in pair():
    grip = mount('Grip' + k, (s * GRIP * 0.001, spec['ride'] + eye[1] - 0.355, eye[2] + HUB), p)
    grip.rotation_euler.x = PITCH
    cuff = glove(grip, s, k, m)
    upper = link(p, s, k, True, m)
    lower = link(p, s, k, False, m)
    wrist = grip.location + grip.rotation_euler.to_quaternion() @ cuff.location
    direction = wrist - upper.location
    d = direction.length
    direction.normalize()
    outward = Vector(local((s * 0.152, -1, 0.107)))
    pole = (outward - direction * direction.dot(outward)).normalized()
    a, b = upper['span'], lower['span']
    e = (d * d + a * a - b * b) / (2 * d)
    lower.location = upper.location + direction * e + pole * (a * a - e * e) ** 0.5
    for part, target in [(upper, lower.location), (lower, wrist)]:
      part.rotation_mode = 'QUATERNION'
      part.rotation_quaternion = Vector(local((0, 0, 1))).rotation_difference(
        target - part.location
      )
