"""Fire-resistant sleeves and independent hands on the two steering flats."""

from math import cos, pi, sin, tau

from flugplatz.form import pair, path, print_on
from kit import local, material, mount
from mathutils import Vector
from meuspath.form import curve, molded, run, seam, skin, xyz

from .steering import GRIP, RAKE


def glove(p, s, k, m):
  cuff = mount('Cuff' + k, xyz((s * 38, -32, 94)), p)
  levels = [
    (-22, 23, 5, 9, 27),
    (-11, 25, 4, 14, 41),
    (6, 25, 2, 17, 43),
    (19, 22, 1, 22, 45),
    (31, 18, -3, 28, 49),
    (46, 17, -7, 34, 48),
    (57, 18, -12, 33, 45),
    (71, 26, -21, 34, 41),
    (91, 38, -31, 36, 39),
    (103, 41, -34, 36, 39),
    (111, 41, -35, 32, 35),
  ]

  def palm(a, z, d=0):
    x, y, r, h = curve(levels, z)
    return s * (x + (r + d) * cos(a)), y + (h + d) * sin(a), z

  molded(
    'Glove' + k,
    [[palm(a, z) for a in run(0, tau, 26)[:-1]] for z in run(-22, 111, 41)],
    m['gripSkin'],
    p,
  )
  skin(
    'Gauntlet' + k,
    [[palm(a, z, 1.63) for a in run(-1.25, 1.47, 19)] for z in run(-12, 88, 27)],
    m['knit'],
    p,
    both=True,
  )
  for j, a in enumerate((-1.174, 1.319)):
    seam('FlatFell' + k + str(j), [palm(a, z, 2.06) for z in run(-10, 85, 34)], 1.65, m['paper'], p)
  for j in range(3):
    # Knuckle ribs stop short of the index finger.
    seam(
      'GloveSeam' + k + str(j),
      [palm(0.43 - j * 0.47, z, 2.2) for z in run(-7, 21, 11)],
      2.2,
      m['cloth'],
      p,
    )
  for j, z in enumerate((50, 84)):
    skin(
      'WristBand' + k + str(j),
      [[palm(a, v, 2.67) for a in run(0, tau, 28)[:-1]] for v in run(z, z + (6 if j else 30), 5)],
      m['knit' if j == 0 else 'stripe'],
      p,
      wrap=True,
      both=True,
    )
  seam('CuffBind' + k, [palm(a, 93, 1.1) for a in run(0, tau, 39)], 1.81, m['paper'], p)
  skin(
    'CuffEnd' + k,
    [[palm(a, z, 1.36) for a in run(0, tau, 29)[:-1]] for z in run(93, 110, 6)],
    m['knit'],
    p,
    both=True,
    wrap=True,
  )
  print_on(
    'GloveLetter' + k,
    'APEX',
    lambda u, v: palm(0.21 + v / 39, 65 - s * u, 4.9),
    12,
    m['paper'],
    p,
    0.18,
    0.181,
  )
  seam(
    'GloveBadge' + k,
    [palm(0.71 + 0.025 * y, 35 - s * x, 3.49) for x, y in ((-12, -6), (0, 9), (12, -6))],
    2.34,
    m['paper'],
    p,
  )
  base = mount('Fingers' + k, xyz((s * 29, 0, 0)), p)
  for i, y in enumerate((30, 10, -10, -28)):
    # The index is straighter than the three fingers wrapped around the
    # microfibre flat. It reaches the down or up paddle independently.
    tip = mount('Finger' + k + str(i), xyz((0, y, 0)), base)
    key = k + str(i)
    bend = 31 - i * 2
    row = [(0, 0, 8), (0, 2, -10), (-6, 2, -23), (-20, 1, -31), (-34, 0, -33)]
    if i == 0:
      row.extend([(-48, -2, -33), (-57, -3, -34)])
    else:
      row.extend([(-47, -1, -25), (-29 - bend, -2, -13), (-29 - bend, -1, -2)])
    arc = path([(s * x, v, z) for x, v, z in row], 5)
    seam('Digit' + key, arc, 9.17 - 0.386 * i, m['gripSkin'], tip, 12)
    seam(
      'IndexTop' + key,
      [(x + s * 7.67, v + 0.15, z + 1.62) for x, v, z in arc[:8]],
      1.73,
      m['paper'],
      tip,
    )
    seam('PaddedTip' + key, arc[-6:], 9.36 - 0.38 * i, m['knit'], tip, 14)
  thumb = path(
    [
      (s * x, y, z)
      for x, y, z in [
        (13, 5, 57),
        (-4, 12, 47),
        (-13, 22, 35),
        (-21, 34, 29),
        (-27, 41, 18),
        (-28, 41, 11),
      ]
    ]
  )
  seam('Thumb' + k, thumb, 13.57, m['gripSkin'], p, 16)
  seam('ThumbEdge' + k, [(x - s * 10, y + 4, z + 6) for x, y, z in thumb], 1.28, m['paper'], p)
  seam('ThumbPatch' + k, thumb[-8:], 13.87, m['knit'], p, 14)

  return cuff


def sleeve(p, s, k, upper, m):
  length = 293 if upper else 262
  label = ('Upper' if upper else 'Lower') + k
  part = mount(label, xyz((s * 168, 696, 74)) if upper else (0, 0, 0), p)
  part['span'] = length * 0.001
  shape = (
    [
      (-0.17, 12),
      (-0.13, 44),
      (-0.04, 62),
      (0.13, 67),
      (0.4, 58),
      (0.61, 55),
      (0.86, 48),
      (0.98, 43),
      (1.084, 31),
      (1.13, 11),
    ]
    if upper
    else [
      (-0.15, 11),
      (-0.112, 33),
      (-0.046, 42),
      (0.21, 53),
      (0.38, 51),
      (0.72, 37),
      (0.91, 34),
      (0.969, 28),
      (1.005, 23),
      (1.026, 14),
    ]
  )

  def section(t, a, r=0):
    g = curve(shape, t)[0]
    wave = (0.056 * g * sin(t * 61 + 0.75 * cos(3 * a)) + 0.027 * g * sin(t * 93 + 3 * a)) * sin(
      pi * t
    ) ** 2
    return (g + wave + r) * cos(a), (0.94 * g + wave + r) * sin(a), t * length

  molded(
    label + 'Arm',
    [[section(t, a) for a in run(0, tau, 25)[:-1]] for t in run(shape[0][0], shape[-1][0], 65)],
    m['nomex'],
    part,
  )
  for j, t in enumerate((0.21, 0.306, 0.393) if upper else (0.68, 0.751, 0.824)):
    skin(
      label + 'CuffLine' + str(j),
      [[section(u, a, 1.85) for a in run(0, tau, 32)[:-1]] for u in run(t, t + 0.034, 4)],
      m['stripe'],
      part,
      both=True,
      wrap=True,
    )
  for j, t in enumerate((0.7, 2.4)):
    seam(
      label + 'Line' + str(j),
      [section(u, t, 2.15) for u in run(0.055, 0.912, 64)],
      1.37,
      m['cloth'],
      part,
    )
  if not upper:
    skin(
      'GauntletTail' + k,
      [[section(t, a, 3.51) for a in run(0, tau, 25)[:-1]] for t in run(0.843, 0.978, 9)],
      m['knit'],
      part,
      both=True,
      wrap=True,
    )
    seam('CuffEdge' + k, [section(0.864, a, 4.34) for a in run(0, tau, 27)], 1.85, m['paper'], part)

  return part


def arms(p, m):
  m.update(
    knit=material('PilotKnit', 0x22242B, 0.912), gripSkin=material('Chamois', 0x494A50, 0.774)
  )
  for s, k in pair():
    gloveMount = mount('Grip' + k, xyz((s * GRIP, 604.0875, -370)), p)
    gloveMount.rotation_euler.x = RAKE
    cuff = glove(gloveMount, s, k, m)
    upper = sleeve(p, s, k, True, m)
    lower = sleeve(p, s, k, False, m)
    # Keep the source model in the same rest pose as the runtime links.
    wrist = gloveMount.location + gloveMount.rotation_euler.to_quaternion() @ cuff.location
    reach = wrist - upper.location
    d = reach.length
    unit = reach.normalized()
    pole = Vector(local((s * 0.26, -1, 0.09)))
    side = (pole - unit * pole.dot(unit)).normalized()
    a = upper['span']
    b = lower['span']
    extension = (d * d + a * a - b * b) / (2 * d)
    lower.location = (
      upper.location + unit * extension + side * (a * a - extension * extension) ** 0.5
    )
    for part, tip in [(upper, lower.location), (lower, wrist)]:
      part.rotation_mode = 'QUATERNION'
      part.rotation_quaternion = Vector(local((0, 0, 1))).rotation_difference(tip - part.location)
