"""The outer meadow, gate and farmstead along the 1968 southern descent."""

from math import sin
from random import Random

import eifel_farm
from forms import Part

oak = 0x856647
lime = 0xE3DEC8
dark = 0x382F29


def stake():
  # X increases away from the wall. Span z=0..3 follows the verge.
  p = Part('Stake')
  p.cuboid((0.116, 0.28, 0.149), (0.196, 1.56, 0.227), 0x493C2E)
  p.cuboid((0.116, 1.179, 0.149), (0.207, 0.37, 0.231), lime)
  p.cuboid((0.116, 1.087, 0.149), (0.213, 0.092, 0.237), 0x292725)
  p.cuboid((0.116, 1.357, 0.149), (0.212, 0.058, 0.24), 0xB9B097)
  for y in [0.246, 0.51, 0.78, 1.04]:
    p.rod((0.132, y, 0), (0.13, y - 0.031, 1.47), 0.013, 0.014, dark, 4)
    p.rod((0.13, y - 0.031, 1.47), (0.132, y, 3), 0.014, 0.013, dark, 4)
  return (p,)


def paling():
  p = Part('Paling')
  for n in range(3):
    y = 0.215 + n * 0.345
    p.cuboid((0.056, y, 1.5), (0.092, 0.22, 2.994), [0x715438, 0x7D6045, 0x907154][n])
    p.rod((0.006, y, 0.142), (0.027, y, 0.142), 0.022, 0.023, dark, 6, caps=True)
    p.plate(
      (0.005, y + 0.048, 0.13),
      (0.005, y + 0.074, 0.29),
      (0.005, y + 0.046, 2.81),
      (0.005, y + 0.034, 2.48),
      0x59422F,
    )
  return (p,)


def straw():
  p = Part('Bales')
  rng = Random(7747)
  for j in range(3):
    y = 0.115 + j * 0.391
    for k in range(3):
      z = k + 0.5
      x = rng.uniform(0.398, 0.463)
      p.cuboid(
        (x, y, z),
        (0.68, 0.383, 0.968),
        rng.choice([0xBE9858, 0xB69B5D, 0xCFB47C, 0xB59052]),
        1 - 0.143 * (2 - j),
      )
      for t in [-0.29, 0.323]:
        p.cuboid((x, y, z + t), (0.699, 0.404, 0.014), 0x62422D)
      for _ in range(15):
        y0 = y + rng.uniform(-0.17, 0.16)
        a = z + rng.uniform(-0.46, 0.15)
        b = a + rng.uniform(0.09, 0.31)
        shade = rng.choice([0xE1CB86, 0xE5B76F, 0x94743D, 0x846737])
        p.face(
          [
            (x - 0.346, y0, a),
            (x - 0.347, y0 + 0.014, a + 0.071),
            (x - 0.343, y0 + rng.uniform(-0.056, 0.056), b),
          ],
          shade,
        )
  return (p,)


def hedgerow():
  p = Part('Brush')
  rng = Random(1927)
  # A scraggy top and dark uncut core below the finer leaf clusters.
  for k in range(13):
    z = 0.08 + k * 0.23
    y = rng.uniform(1.28, 1.72) + 0.17 * sin(k * 0.8)
    tint = rng.choice([0x759039, 0x879A4A, 0x556E2B, 0x83924A])
    p.rod((0.44, -0.54, z), (0.46, y * 0.69, z), 0.303, 0.262, 0x344525, 6, 1, True)
    for sign in [-1, 1]:
      x = 0.46 + sign * rng.uniform(0.085, 0.226)
      h = y * rng.uniform(0.82, 1.074)
      p.rod((0.444, 0.31, z), (x, h * 0.72, z), 0.182, 0.189, 0x3A4E24, 6, 0.79)
      p.rod(
        (x, h * 0.72, z), (x + sign * 0.05, h * 0.887, z + 0.033), 0.19, 0.044, tint, 6, 0.88, True
      )
      for n in range(10):
        y0 = rng.uniform(0.41, h * 0.84)
        base = (x, y0 - 0.24, z)
        tip = (
          x + sign * rng.uniform(0.123, 0.228),
          min(h + 0.12, y0 + rng.uniform(0.23, 0.57)),
          z + rng.uniform(-0.19, 0.19),
        )
        p.plate(
          base,
          (x + 0.045 * sign, y0, z + 0.234),
          tip,
          (x + 0.125 * sign, y0 + 0.041, z - 0.12),
          tint,
          [0.45, 0.65, 1.08, 0.79],
        )
        p.face(
          [
            base,
            (x + 0.084 * sign, y0 + 0.072, z - 0.116),
            (x + sign * 0.144, y0 + 0.38, z - 0.11),
          ],
          0x82A14E,
          shade=[0.53, 0.78, 1.04],
        )
  return (p,)


def telegraph():
  p = Part('LinePost')
  p.rod((0, -2.1, 0), (0, 8.36, 0), 0.177, 0.112, oak, 11, caps=True)
  p.rod((0, -0.56, 0), (0, 1.753, 0), 0.195, 0.171, dark, 10, caps=True)
  for y in [6.645, 7.815]:
    p.cuboid((0, y, 0), (2.47, 0.136, 0.129), 0x624638)
    for sign in [-1, 1]:
      p.rod((0, y - 0.6, 0), (sign * 0.792, y, 0), 0.038, 0.036, dark, 6)
      for d in [0.58, 1.074]:
        x = d * sign
        p.rod((x, y + 0.046, 0), (x, y + 0.323, 0), 0.028, 0.026, dark, 5)
        for k in (0, 1):
          h = y + 0.164 + k * 0.084
          p.rod((x, h, 0), (x, h + 0.09, 0), 0.116, 0.072, 0xCBD6C3, 7, 1, True)
  return (p,)


def crossbar():
  p = Part('Bar')
  for x in (-2.6, 2.6):
    p.rod((x, -1, 0), (x, 1.51, 0), 0.158, 0.156, dark, 7, 1, True)
    p.rod((x, 1.28, 0), (x, 1.54, 0), 0.164, 0.158, lime, 7, 1, True)
  for k in range(12):
    p.cuboid((-2.64 + k * 0.48, 1.131, 0.198), (0.48, 0.167, 0.135), 0x8E3025 if k % 2 else lime)
  p.cuboid((-2.812, 1.131, 0.181), (0.67, 0.52, 0.29), 0x514539)
  p.cuboid((0, 0.792, 0.184), (1.1, 0.489, 0.045), 0xBAAC90)
  return (p,)


def visitor(index):
  # Bodies face local +Z. Three silhouettes looking across a spectator rope.
  p = Part(['Watcher', 'Reader', 'Photographer'][index])
  skin = [0xAE7352, 0xC79471, 0x935C43][index]
  top = [0x75472F, 0xD8CFAA, 0x2D414A][index]
  cloth = [0x323439, 0x433534, 0x61553D][index]
  for side in [-1, 1]:
    shift = side * 0.097
    toe = shift * 1.6
    p.rod((shift, 0.865, 0), (shift * 1.3, 0.48, shift), 0.105, 0.081, cloth, 7)
    p.rod((shift * 1.3, 0.48, shift), (toe, 0.074, shift), 0.085, 0.073, cloth, 7)
    p.cuboid((toe, 0.053, 0.071 + shift), (0.139, 0.116, 0.227), dark)
  p.rod((0, 0.8, 0), (0, 1.342, 0.021), 0.191, 0.21, top, 9, 1, True)
  p.rod((0, 1.326, 0.021), (0, 1.484, 0), 0.21, 0.093, top, 9, 1, True)
  p.rod((0, 1.465, 0.017), (0, 1.552, 0.051), 0.083, 0.082, skin, 7)
  p.rod((0, 1.518, 0.069), (0, 1.651, 0.044), 0.081, 0.119, skin, 10, 1, True)
  p.rod((0, 1.647, 0.044), (0, 1.763, 0.033), 0.125, 0.082, dark, 10, 1, True)
  if index == 0:
    p.rod((0, 1.69, 0.036), (0, 1.731, 0.06), 0.147, 0.144, 0x615545, 9, 1, True)
    p.cuboid((0, 1.697, 0.182), (0.205, 0.027, 0.137), 0x615545)
  if index == 2:
    p.cuboid((0, 1.584, 0.265), (0.238, 0.153, 0.126), 0x222221)
    p.rod((0, 1.586, 0.319), (0, 1.579, 0.495), 0.066, 0.078, 0x353532, 9, 1, True)
  for s in [-1, 1]:
    elbow = [(0.243, 1.112, 0.051), (0.265, 1.058, 0.188), (0.295, 1.218, 0.243)][index]
    hand = [(0.233, 0.828, 0.121), (0.101, 1.28, 0.325), (0.083, 1.56, 0.256)][index]
    e = (s * elbow[0], *elbow[1:])
    a = (s * hand[0], *hand[1:])
    p.rod((s * 0.169, 1.38, 0.013), e, 0.098, 0.077, top, 7, 1, True)
    p.rod(e, a, 0.078, 0.054, top, 7, 1, True)
    p.rod(a, (a[0], a[1] + 0.041, a[2] + 0.045), 0.054, 0.067, skin, 7, 1, True)
  if index == 1:
    p.plate(
      (-0.194, 1.25, 0.37), (0.194, 1.25, 0.37), (0.194, 1.461, 0.424), (-0.194, 1.461, 0.424), lime
    )
  return (p,)


def components():
  yield eifel_farm.home(), (-12, 0, -4)
  yield eifel_farm.barn(), (8, 0, -7)
  yield eifel_farm.cabin(), (0, 0, 5)
  yield stake(), (-7, 0, 9)
  yield paling(), (-6.5, 0, 9)
  yield straw(), (-5, 0, 9)
  yield hedgerow(), (-3, 0, 9)
  yield telegraph(), (7, 0, 6)
  yield crossbar(), (4, 0, 10)
  for i in range(3):
    yield visitor(i), (-11 + 1.35 * i, 0, 9)


def exhibit(place):
  place('Farm Parlour', -9, 0, -5)
  place('Barn', 5.36, 0, -8)
  place('Marshal Office', -1.2, 0, 5)
  place('LinePost', -8, 0, 3)
  place('Bar', 7.35, 0, 6)
  place('Watcher', -8.5, 0, 6)
  place('Photographer', -9.75, 0, 6.13)
  place('Reader', -11, 0, 5.9)
  for i in range(3):
    place('Stake Paling', -12.5, 0, 1 + 3 * i)
    place('Brush', 11, 0, 1 + 3 * i)
  place('Bales', -5.8, 0, 5.3)
  return (-22, -49, 15), (-1, 0, 3.2)
