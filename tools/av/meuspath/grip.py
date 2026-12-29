"""Seamed driving gloves and bent sleeves around the actual PDK rim."""

from math import cos, pi, sin

from kit import block, local, material, mount
from mathutils import Vector

from .form import boxpath, curve, ease, molded, run, seam, xyz
from .wheel import COLUMN, TILT


def glove(pilot, m, s, k, rim, y, eye_z):
  # Contact point at ten degrees above horizontal. Curl the fingers
  # around the rear surface and turn the thumb through the spoke gap.
  a = 0.171
  x = s * rim * cos(a)
  d = rim * sin(a)
  p = mount('Grip' + k, (x, y + d * cos(TILT), COLUMN + eye_z + d * sin(TILT)), pilot)
  w = mount('Cuff' + k, xyz((s * 15, -36, 73)), p)
  rows = []
  for t in run(-56, 45, 29):
    v = t / 54
    r = 15 + 8 * ease(31, -48, t) - 6 * v * v - 3 * ease(30, 45, t)
    z = 32 + 4 * v * v + 7 * ease(-5, -56, t)
    rows.append(
      [
        (s * u, t, q - t * 0.35)
        for u, q in boxpath(11 - t * 0.217, z, r + 14 - 8 * v * v, r, 17, 13)
      ]
    )
  molded('Palm' + k, rows, m['nomex'], p)
  seam('PalmBraid' + k, [r[4] for r in rows], 1.5, m['weld'], p, 7)
  seam(
    'PalmInsert' + k,
    [(s * 35, -50, 71), (s * 38, -23, 49), (s * 31, 11, 37), (s * 17, 35, 24)],
    3.6,
    m['sash'],
    p,
  )
  # A two-tone gauntlet covers the wrist without locking the sleeve.
  rows = []
  for z in run(-38, 33, 18):
    r = 39 + 5 * ease(-24, 27, z)
    rows.append([(s * x, y - 0.39 * z, z) for x, y in boxpath(0, 0, r, r * 0.81, 26, 26)])
  molded('Gauntlet' + k, rows, m['nomex'], w)
  block(
    'Fastening' + k,
    xyz((s * 19, 26, 5)),
    (0.053, 0.016, 0.041),
    m['weld'],
    w,
    0.006,
    (0.31, 0, -s * 0.21),
  )
  block(
    'GauntletLabel' + k,
    xyz((s * 19, 34, 8)),
    (0.035, 0.002, 0.01),
    m['sash'],
    w,
    0,
    (0.31, 0, -s * 0.21),
  )
  group = mount('Fingers' + k, parent=p)
  for j in range(4):
    t = 29 - j * 19.6
    rows = []
    for u in run(0, 1, 26):
      angle = u * (pi * 1.035 - j * 0.052) - 0.756
      r = 28.8 + 3.8 * (1 - u)
      x = r * cos(angle)
      z = -r * sin(angle)
      # Reach past the blade with the index pad, leaving the lower
      # fingers wrapped around the outside of the rim.
      reach = ease(0.614, 1, u) if j == 0 else 0
      x -= 25 * reach + 6 * ease(0.66, 1, u) * (j == 1)
      z -= 13 * reach
      radius = (9.68 - 0.31 * j) * (1 - 0.34 * ease(0.92, 1, u))
      rows.append(
        [
          (s * (x - t * 0.18 + b * cos(angle)), t + v - 8 * reach, z - t * 0.327 - b * sin(angle))
          for v, b in boxpath(0, 0, radius, radius, 8)
        ]
      )
    name = k + str(j)
    finger = mount('Finger' + name, parent=group)
    molded('Flex' + name, rows, m['nomex'], finger)
    seam('Binding' + name, [row[3] for row in rows], 1.04, m['weld'], finger, 6)
    if j == 0:
      seam('PadTip' + k, [row[2] for row in rows[-8:]], 2.46, m['sash'], finger, 6)
  # The thumb follows the sculpted bulge above the lateral spoke.
  path = [(5, -7, 40), (-12, 9, 31), (-21, 16, 23), (-28, 24, 14), (-36, 25, 3), (-42, 24, -4)]
  rows = [[(s * (x + u), t + v, z) for u, v in boxpath(0, 0, 13, 14, 11)] for x, t, z in path]
  molded('Thumb' + k, rows, m['nomex'], p)
  seam('ThumbEdge' + k, [r[3] for r in rows], 1.8, m['weld'], p, 6)
  return Vector(p.location) + Vector(w.location)


def suit(pilot, m, s, k, wrist):
  # Establish the same neutral two-link pose in the Blender file that
  # the runtime solves while steering. All links are authored down +Z.
  root = Vector(local((s * 0.175, 0.791, 0.247)))
  direction = wrist - root
  d = direction.length
  direction.normalize()
  pole = Vector(local((s * 0.393, -1, 0.13)))
  pole -= direction * pole.dot(direction)
  pole.normalize()
  a, b = 0.301, 0.282
  if d >= a + b:
    raise ValueError(f'Unreachable {k} wrist {d}')
  t = (d * d + a * a - b * b) / (2 * d)
  joint = root + direction * t + pole * (a * a - t * t) ** 0.5
  for j, (name, start, finish, span) in enumerate(
    (('Upper', root, joint, a), ('Lower', joint, wrist, b))
  ):
    key = name + k
    link = mount(key, parent=pilot)
    link.location = start
    link.rotation_mode = 'QUATERNION'
    link.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((finish - start).normalized())
    link['span'] = span
    profile = (
      (
        (-40, 18),
        (-21, 39),
        (4, 54),
        (62, 57),
        (127, 51),
        (199, 46),
        (251, 42),
        (274, 39),
        (293, 31),
      )
      if j
      else ((-45, 22), (-24, 52), (27, 65), (95, 62), (201, 52), (261, 48), (307, 49), (332, 37))
    )

    def circle(z, f=1, profile=profile):
      r = f * (curve(profile, z)[0] + 2.9 * sin(z * 0.166) * ease(34, 111, z) * ease(293, 219, z))
      return [
        (r * cos(t), r * 0.947 * sin(t), z + sin(t * 2 + z * 0.031) * 3)
        for t in run(0, 2 * pi, 19)[:-1]
      ]

    rows = [circle(z) for z in run(profile[0][0], profile[-1][0], 44)]
    molded('Sleeve' + key, rows, m['suit'], link)
    seam('InnerSeam' + key, [r[3] for r in rows], 1.73, m['weld'], link, 6)
    pos = 217 if j else 112
    molded('CuffBand' + key, [circle(z, 1.025) for z in (pos, pos + 5, pos + 11)], m['scuff'], link)


def grips(pilot, m, origin, spec):
  m['nomex'] = material('LinedPalm', 0x24252D, 0.824)
  m['weld'] = material('GloveDetail', 0xB1B4BA, 0.72)
  for s, k in ((-1, 'L'), (1, 'R')):
    wrist = glove(pilot, m, s, k, spec['rim'], origin[1] - spec['drop'], origin[2])
    suit(pilot, m, s, k, wrist)
