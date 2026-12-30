"""Eifel terrace landings, field drains, a maintenance van and cut meadow margins."""

from itertools import pairwise
from math import cos, sin, tau
from random import Random

from forms import Part

chalk = 0xDEDCCF
zinc = 0xA5ADA9
iron = 0x404B4C
ink = 0x203334
teal = 0x116455
safety = 0xD75721
aggregate = 0x938E7E
lamp = 0xF8DA95


def landing():
  # Top step at 7.52 m. The two uprights straddle the stair, ahead of the
  # existing handrail. The sign points along the aisle to the gable walk.
  p, l = Part('Landing'), Part('AisleLight')
  for z in (-1.09, 1.09):
    p.cuboid((0.10, 0.08, z), (0.35, 0.16, 0.32), iron)
    p.rod((0.1, 0, z), (0.1, 2.73, z), 0.057, 0.052, zinc, 8)
    p.rod((0.1, 1.94, z), (-0.5, 2.69, z), 0.031, 0.031, iron, 6)
  p.cuboid((-0.225, 2.721, 0), (1.147, 0.087, 2.65), zinc)
  p.cuboid((-0.751, 2.639, 0), (0.079, 0.112, 2.68), ink)
  p.cuboid((-0.272, 2.607, 0), (0.24, 0.19, 1.82), iron)
  l.cuboid((-0.28, 2.53, 0), (0.26, 0.084, 1.72), lamp)
  p.cuboid((0.066, 2.33, 0), (0.136, 0.642, 2.129), iron)
  p.cuboid((-0.010, 2.33, 0), (0.023, 0.56, 2.016), teal)
  # Sign face in the negative X direction. Two slanted chevrons.
  for z in (-0.51, 0.014):
    for s in (-1, 1):
      p.plate(
        (-0.023, 2.33, z),
        (-0.023, 2.33, z + 0.23),
        (-0.023, 2.33 + s * 0.194, z + 0.556),
        (-0.023, 2.33 + s * 0.194, z + 0.326),
        chalk,
      )
  return p, l


def fieldwork():
  p = Part('Catchpit')
  p.cuboid((0, -0.195, 0), (0.646, 0.39, 1.102), aggregate)
  p.cuboid((0, 0.006, 0), (0.497, 0.012, 0.92), 0x22282B)
  for s in (-1, 1):
    p.cuboid((s * 0.245, 0.023, 0), (0.045, 0.021, 0.952), iron)
  for i in range(14):
    p.cuboid((0, 0.024, i * 0.069 - 0.449), (0.466, 0.019, 0.029), iron if i % 5 else zinc)
  q = Part('ServiceGate')
  for s in (-1, 1):
    z = s * 1.96
    q.rod((0, -0.39, z), (0, 1.34, z), 0.094, 0.075, iron, 8, caps=True)
    q.cuboid((0, 0.042, z), (0.341, 0.15, 0.36), aggregate)
    q.rod((0, 0.18, z), (0, 1.04, 0.2 * s), 0.035, 0.03, zinc, 6)
    q.cuboid((0, 0.63, z), (0.186, 0.142, 0.243), safety)
    q.rod((0, 0.99, z), (0.14, 0.99, z), 0.084, 0.084, zinc, 8, caps=True)
    q.rod((0.14, 0.99, z), (0.14, 0.99, 0.067 * s), 0.056, 0.056, chalk, 8, caps=True)
    for i in range(4):
      a = (0.28 + 0.437 * i) * s
      q.rod((0.14, 0.99, a), (0.14, 0.99, a + 0.181 * s), 0.057, 0.057, safety, 8)
  return p, q


def meadow():
  # Loose stems with a root clump, folded blade and seed head where uncut.
  rng = Random(707)
  result = []
  for kind in ('Hay', 'Rush'):
    p = Part(kind)
    for _ in range(9):
      base = rng.uniform(-0.213, 0.213)
      axis = rng.uniform(-1.37, 1.37)
      for k in range(9):
        a = rng.random() * tau
        x = base + rng.uniform(-0.06, 0.06)
        z = axis + rng.uniform(-0.13, 0.13)
        h = rng.uniform(0.22, 0.62) if kind == 'Hay' else rng.uniform(0.36, 0.75)
        w = rng.uniform(0.014, 0.031)
        bend = (0.084 + 0.109 * rng.random()) * h
        m = (x + cos(a) * bend, h * 0.64, z + sin(a) * bend)
        tip = (x + cos(a) * bend * 2.49, h, z + sin(a) * bend * 2.49)
        tint = rng.choice(
          (0xA89D58, 0xA0894E, 0x819158) if kind == 'Hay' else (0x6D8349, 0x849052, 0x586B46)
        )
        p.plate(
          (x - w, -0.071, z),
          (x + w, -0.071, z),
          (m[0] + w, *m[1:]),
          (m[0] - w, *m[1:]),
          tint,
          [0.44, 0.47, 0.94, 1],
        )
        p.face([(m[0] - w, *m[1:]), (m[0] + w, *m[1:]), tip], tint, shade=[0.99, 0.98, 1.27])
        if k == 0 and kind == 'Hay':
          p.rod(m, (tip[0], h + 0.139, tip[2]), 0.019, 0.006, 0xC9AE72, 4)
    result.append(p)
  return result


def maintenance():
  p, g = Part('CrewVan'), Part('VanGlass')
  seal = 0x20292D
  enamel = 0xDBDFD9
  # The rear box, front cabin and bonnet share a bevelled belt.
  rows = [
    (-2.41, 0.84, 0.87),
    (-2.29, 0.939, 1.032),
    (-1.52, 0.966, 1.176),
    (-0.953, 0.964, 1.978),
    (-0.689, 0.96, 2.014),
    (2.24, 0.95, 2.025),
    (2.36, 0.889, 1.946),
  ]

  def section(t):
    z, w, h = t
    return [
      (u, v, z)
      for u, v in [
        (w, 0.48),
        (w, min(h - 0.17, 1.163)),
        (w * 0.93, h - 0.09),
        (w * 0.846, h),
        (-w * 0.846, h),
        (-w * 0.93, h - 0.09),
        (-w, min(h - 0.17, 1.163)),
        (-w, 0.48),
      ]
    ]

  for j, (a, b) in enumerate(pairwise(rows)):
    aa, bb = section(a), section(b)
    for k in range(7):
      material = g if j == 2 and 1 <= k <= 5 else p
      color = 0x26404D if material is g else enamel
      material.plate(aa[k], aa[k + 1], bb[k + 1], bb[k], color, [0.81, 1, 1.06, 0.87])
  p.face(section(rows[0]), enamel)
  p.face(section(rows[-1])[::-1], enamel)
  p.cuboid((0, 0.465, 0), (1.777, 0.241, 4.651), seal)
  for s in (-1, 1):
    for z in (-1.584, 1.431):
      # A raised black liner, tyre shoulder, pressed rim and hub.
      for reach, r, c in [
        (0.95, 0.335, seal),
        (0.979, 0.32, 0x2E3233),
        (0.986, 0.207, zinc),
        (0.997, 0.123, iron),
      ]:
        h = 0.32 if r < 0.33 else 0.346
        p.rod((s * (reach - 0.172), h, z), (s * reach, h, z), r, r, c, 18, caps=True)
      for i in range(6):
        t = tau * i / 6
        y = 0.326 + 0.161 * cos(t)
        d = z + 0.161 * sin(t)
        p.rod((s * 0.985, y, d), (s * 0.99, y, d), 0.021, 0.021, seal, 5, caps=True)
    g.plate(
      (s * 0.97, 1.203, -1.48),
      (s * 0.897, 1.852, -0.896),
      (s * 0.895, 1.852, -0.063),
      (s * 0.969, 1.203, -0.063),
      0x30454A,
    )
    for z in (-0.024, 1.369):
      p.rod((s * 0.964, 0.635, z), (s * 0.964, 1.16, z), 0.011, 0.011, iron, 4)
      p.rod((s * 0.964, 1.16, z), (s * 0.888, 1.906, z), 0.011, 0.011, iron, 4)
    for z in (-0.217, 0.133):
      p.cuboid((s * 0.967, 1.09, z), (0.06, 0.055, 0.206), seal)
    p.cuboid((s * 0.966, 0.846, 0.079), (0.018, 0.143, 4.273), safety)
    p.cuboid((s * 0.97, 0.699, 0.086), (0.019, 0.042, 4.311), iron)
    p.rod((s * 0.947, 1.205, -1.205), (s * 1.08, 1.277, -1.21), 0.036, 0.032, seal)
    p.cuboid((s * 1.089, 1.353, -1.204), (0.145, 0.229, 0.109), seal)
    p.rod((s * 0.926, 1.17, -1.53), (s * 0.875, 1.92, -0.965), 0.045, 0.047, enamel)
    p.cuboid((0, 0.456, 2.358 * s), (1.896, 0.178, 0.184), iron)
    p.cuboid((s * 0.684, 0.762, -2.416), (0.32, 0.137, 0.064), 0xBDCED2)
    p.cuboid((s * 0.852, 1.093, 2.372), (0.105, 0.751, 0.054), 0xA52A1E)
    g.cuboid((s * 0.398, 1.553, 2.366), (0.724, 0.573, 0.028), 0x2D4044)
    p.cuboid((s * 0.512, 2.053, 0.005), (0.124, 0.138, 0.306), seal)
    p.cuboid((s * 0.466, 2.16, 0.005), (0.379, 0.14, 0.317), 0xE99130)
  p.cuboid((0, 1.225, 2.373), (0.024, 1.388, 0.026), seal)
  p.cuboid((0, 0.699, -2.419), (0.889, 0.305, 0.033), seal)
  for y in (0.639, 0.7, 0.761):
    p.cuboid((0, y, -2.444), (0.873, 0.023, 0.018), zinc)
  p.cuboid((0, 2.09, 0), (1.36, 0.067, 0.334), iron)
  return p, g


def rear_gallery():
  # Outer skin of the grandstand behind pitlane.Cantilever. The existing
  # rear fascia sits 11.965 m outboard of the column. Tall feet descend
  # past local grade. A discrete dropper belongs only at drainage bays.
  p, glass = Part('Concourse'), Part('Clerestory')
  drain, light = Part('Downpipe'), Part('WalkLight')
  p.cuboid((-0.278, 4.264, -2.976), (0.794, 11.28, 0.565), 0x7C8788)
  p.cuboid((-0.278, 1.3, -2.976), (0.943, 4.56, 0.763), iron)
  p.cuboid((-0.403, 9.17, 0), (1.195, 0.61, 6.48), iron)
  p.cuboid((0.098, 9.76, 0), (0.291, 0.741, 6.447), 0x697779)
  p.cuboid((0.186, 10.231, 0), (0.448, 0.18, 6.448), zinc)
  p.cuboid((0.108, 11.101, 0), (0.237, 1.574, 6.443), 0x97A4A5)
  p.cuboid((0.12, 13.22, 0), (0.134, 3.671, 6.44), ink)
  p.cuboid((0.111, 15.062, 0), (0.283, 0.52, 6.445), 0x536163)
  for j in range(3):
    p.cuboid((0.253, 14.857 + 0.179 * j, 0), (0.174, 0.051, 6.45), zinc)
  p.cuboid((0.183, 15.639, 0), (0.486, 0.54, 6.447), zinc)
  p.cuboid((0.395, 15.826, 0), (0.229, 0.09, 6.458), chalk)
  for j in range(4):
    a = -3.221 + j * 1.61
    b = a + 1.61
    glass.plate(
      (0.21, 11.691, a),
      (0.242, 14.66, a),
      (0.242, 14.66, b),
      (0.21, 11.691, b),
      [0x385867, 0x425C63, 0x3D5860, 0x314B56][j],
      [0.67, 1.44, 1.39, 0.64],
    )
    p.cuboid((0.316, 13.15, a), (0.253, 3.23, 0.112), 0x859597)
  for y in [11.575, 14.738]:
    p.cuboid((0.319, y, 0), (0.378, 0.177, 6.448), 0xB4BFC0)
  p.cuboid((0.251, 13.963, 0), (0.117, 0.096, 6.458), iron)
  p.cuboid((0.374, 12.9, -2.93), (0.539, 6.02, 0.295), 0x6B797C)
  p.rod((-0.31, 6.34, -2.98), (-0.302, 9.039, -0.468), 0.133, 0.14, iron, 6)
  drain.rod((0.27, 15.433, -2.649), (0.651, 14.712, -2.649), 0.109, 0.109, zinc, 7)
  drain.rod((0.651, 14.712, -2.649), (0.651, 1.419, -2.649), 0.109, 0.131, zinc, 7)
  drain.rod((0.651, 1.542, -2.649), (0.651, -0.962, -2.649), 0.148, 0.153, iron, 7)
  for y in (1.67, 4.328, 8.89, 11.576, 14.573):
    drain.cuboid((0.282, y, -2.687), (0.916, 0.11, 0.137), iron)
  light.cuboid((0.286, 13.704, 0.886), (0.053, 0.123, 1.208), lamp)
  return p, glass, drain, light


def components():
  yield landing(), (0, 0, 0)
  yield fieldwork(), (0, 0, 5)
  yield meadow(), (0, 0, -6)
  yield maintenance(), (-5, 0, 0)
  yield rear_gallery(), (-9, 0, 3)


def exhibit(place):
  place('Landing AisleLight', 2.2, 0, -2.47)
  place('CrewVan VanGlass', -0.56, 0, -0.78)
  place('ServiceGate', -3.44, 0, 2.54)
  place('Catchpit', -2.24, 0, -1.19)
  place('Rush', -2.58, 0, 2.058)
  place('Hay', -1.604, 0, 3.416)
  place('Concourse Clerestory Downpipe WalkLight', 3.41, 0.41, 4.03, (-0.33, 0.33, -0.33))
  return (-14, 18, 8.77), (-0.01, -0.76, 2.068)
