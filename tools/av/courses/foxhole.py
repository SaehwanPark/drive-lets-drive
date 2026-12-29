"""Fuchsröhre. The roadside rail stays at or behind x=0 for the full span."""

from itertools import pairwise

import woodland
from forms import Part

zinc = 0x969DA0
shell = 0xD3D3C9
iron = 0x454D50
rubber = 0x222828


def steel():
  p = Part('Fold')
  # Three corrugated courses. Include a deep return and a dark gap
  # behind each rolled edge, with the crowns on the physical plane.
  p.plate((0.157, -0.19, 0), (0.157, -0.19, 3), (0.157, 1.197, 3), (0.157, 1.197, 0), 0x333B40)
  for j in range(3):
    y = 0.062 + j * 0.38
    profile = [
      (0.152, -0.006),
      (0.084, 0.012),
      (0.004, 0.054),
      (0.004, 0.109),
      (0.087, 0.151),
      (0.088, 0.194),
      (0.004, 0.255),
      (0.004, 0.319),
      (0.083, 0.36),
      (0.153, 0.366),
    ]
    for k, ((x, a), (u, b)) in enumerate(pairwise(profile)):
      tint = [iron, 0x62676A, 0xA0A4A2, shell, 0x606669, 0x767D81, zinc, 0xC1C7C8, iron][k]
      p.plate(
        (x, y + a, 0), (x, y + a, 3), (u, y + b, 3), (u, y + b, 0), tint, [0.79, 0.85, 0.92, 0.99]
      )
    for h in (0.083, 0.288):
      p.rod((0.002, y + h, 0.173), (0.025, y + h, 0.173), 0.024, 0.031, iron, 6, caps=True)
  p.cuboid((0.243, 0.365, 0.158), (0.127, 1.58, 0.182), 0x5E6366)
  p.cuboid((0.314, 0.391, 0.158), (0.028, 1.54, 0.254), zinc)
  p.cuboid((0.135, 1.178, 1.5), (0.251, 0.043, 3), 0xBDC4C4)
  return (p,)


def reflector():
  p, lens = Part('Bracket'), Part('Marker')
  p.cuboid((0.17, 1.24, 0.165), (0.075, 0.414, 0.071), iron)
  p.cuboid((0.134, 1.405, 0.143), (0.237, 0.232, 0.052), rubber)
  for k in range(2):
    lens.cuboid((0.09 + 0.089 * k, 1.405, 0.111), (0.082, 0.183, 0.017), 0xF9EBD0)
  return p, lens


def mast():
  p, lens = Part('Mast'), Part('Eye')
  p.cuboid((0, -0.35, 0), (1.33, 1.76, 1.33), 0x77716A)
  p.cuboid((0, 0.55, 0), (0.635, 0.078, 0.635), iron)
  p.rod((0, 0.53, 0), (0, 6.62, 0), 0.152, 0.084, zinc, 10, caps=True)
  for j in range(4):
    x, z = [(0.19, 0.19), (-0.19, 0.19), (0.19, -0.19), (-0.19, -0.19)][j]
    p.rod((x, 0.57, z), (x, 0.69, z), 0.045, 0.041, shell, 6, caps=True)
  p.cuboid((0.28, 1.18, 0), (0.58, 0.87, 0.75), 0x787E7C)
  p.cuboid((0.28, 1.63, 0), (0.64, 0.053, 0.82), shell)
  for y in (0.92, 1.11, 1.24, 1.36):
    p.cuboid((0.374, y, -0.38), (0.236, 0.027, 0.031), rubber)
  for y in (3.52, 4.78, 6.12):
    p.rod((0, y, 0), (0, y + 0.12, 0), 0.165, 0.161, iron, 8)
  p.rod((0, 5.84, 0), (-1.36, 5.84, 0), 0.071, 0.057, iron, 6, caps=True)
  p.rod((0, 5.17, 0), (-0.95, 5.84, 0), 0.052, 0.042, zinc, 6)
  for j in range(2):
    x = -1.14 + 0.67 * j
    p.cuboid((x, 6, 0), (0.115, 0.39, 0.164), iron)
    p.cuboid((x, 6.28, 0), (0.377, 0.32, 0.657), shell)
    p.cuboid((x, 6.464, -0.085), (0.447, 0.057, 0.81), shell)
    p.cuboid((x, 6.29, -0.338), (0.328, 0.274, 0.03), rubber)
    lens.rod((x, 6.28, -0.351), (x, 6.28, -0.392), 0.129, 0.094, 0x33555C, 12, caps=True)
  return p, lens


def components():
  yield steel(), (-8, 0, 0)
  yield reflector(), (-8, 0, 0)
  yield mast(), (-11, 0, 0)
  yield woodland.broad(), (-6, 0, 5)
  yield woodland.conifer(), (6, 0, 4)
  yield woodland.coppice(), (0, 0, -4)


def exhibit(place):
  # Faces use the existing leaf atlas on the course. Here the full
  # backing shapes expose the branching and reach of the canopies.
  place('Leader Beech', -8, 0, -6)
  place('Spire Bough', 4, 0, -5)
  place('Stool Hedge', -3, 0, 6)
  place('Mast Eye', 9)
  for i in range(-2, 3):
    place('Fold', 5, 0, 3 * i)
    if i % 2 == 0:
      place('Bracket Marker', 5, 0, 3 * i)
  return (-31, -48, 13), (-1, 0, 10)
