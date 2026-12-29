"""Local steel, wire fittings, breezy seed heads and bank masonry for the pass."""

from itertools import pairwise
from math import cos, sin, tau
from random import Random

from forms import Part


def wire_post():
  shoe = Part('CableShoe')
  film = Part('CableEye')
  x = 0.124
  shoe.rod((x, -0.33, 0), (x, 0.011, 0), 0.111, 0.098, 0x807D72, 8, caps=True)
  shoe.rod((x, -0.016, 0), (x, 0.846, 0), 0.059, 0.058, 0xEFECE3, 12, caps=True)
  shoe.rod((x, 0.829, 0), (x, 0.854, 0), 0.062, 0.061, 0xA39C8E, 12)
  shoe.rod((x, 0.854, 0), (x, 0.87, 0), 0.061, 0.046, 0xF2EEE3, 12, caps=True)
  for y in [0.328, 0.532, 0.736]:
    shoe.cuboid((0.053, y, 0), (0.043, 0.087, 0.05), 0x898E8F)
    shoe.cuboid((0.023, y, 0), (0.028, 0.051, 0.044), 0x656564)
    shoe.rod((0.168, y, 0), (0.197, y, 0), 0.018, 0.018, 0x72706A, 6, caps=True)
  shoe.rod((x, 0.846, 0), (x, 0.976, 0), 0.015, 0.015, 0x858781)
  shoe.rod((x, 0.962, -0.034), (x, 0.962, 0.034), 0.071, 0.071, 0x4D5153, 16, caps=True)
  for direction, tint in [(-1, 0xFA9420), (1, 0xFEFDF4)]:
    film.rod(
      (x, 0.962, direction * 0.034),
      (x, 0.962, direction * 0.039),
      0.058,
      0.058,
      tint,
      16,
      caps=True,
    )
  return [shoe, film]


def delineator():
  metal = Part('Upright')
  film = Part('Oblong')
  x = 0.102
  metal.rod((x, -0.28, 0), (x, 0.018, 0), 0.115, 0.095, 0x85847D, 9, caps=True)
  metal.rod((x, 0, 0), (x, 1.181, 0), 0.033, 0.031, 0xD7D6C9, 9, caps=True)
  metal.cuboid((x, 1.143, 0), (0.161, 0.355, 0.053), 0x453D30)
  for direction in [-1, 1]:
    film.cuboid((x, 1.144, direction * 0.03), (0.131, 0.322, 0.008), 0xFFC024)
    for y in [1.011, 1.277]:
      metal.rod(
        (x, y, direction * 0.032), (x, y, direction * 0.039), 0.01, 0.009, 0x67635E, 6, caps=True
      )
  return [metal, film]


def sedge(variant):
  grass = Part('Sedge' + str(variant))
  rng = Random(166 + variant)
  for j in range(26):
    a = rng.random() * tau
    u, v = cos(a), sin(a)
    x, z = rng.uniform(-0.28, 0.28), rng.uniform(-0.35, 0.35)
    w = rng.uniform(0.012, 0.032)
    h = rng.uniform(0.32, 0.85)
    gold = (j + variant * 5) % 6 == 0
    color = rng.choice([0xBEA86B, 0xA89447, 0x8B8C46, 0x737D36, 0xAD9D61])
    d = rng.uniform(0.13, 0.37) * (0.6 if gold else 1)
    foot = (x, -0.11, z)
    bend = (x + u * d * 0.37, h * 0.63, z + v * d * 0.37)
    tip = (x + u * d, h, z + v * d)
    grass.plate(
      foot,
      (x + w * v, -0.11, z - w * u),
      (bend[0] + w * v, bend[1], bend[2] - w * u),
      bend,
      color,
      [0.23, 0.22, 0.96, 0.74],
    )
    grass.face(
      [bend, (bend[0] + w * v, bend[1], bend[2] - w * u), tip], color, shade=[0.74, 0.96, 1.19]
    )
    if gold:
      # A flowering stem tapers to a pale, wind-bent panicle.
      for k in range(7):
        q = k / 7
        rot = a + 2.39 * k
        start = (tip[0] + 0.093 * u * q, h + 0.14 * q, tip[2] + 0.093 * v * q)
        l = 0.041 * (1 - q)
        end = (
          start[0] + 0.051 * u + l * cos(rot),
          start[1] + 0.069,
          start[2] + 0.051 * v + l * sin(rot),
        )
        mid = tuple((p + r) * 0.5 for p, r in zip(start, end))
        for side in [1, -1]:
          x1 = 0.007 * side * cos(rot + 1.46)
          z1 = 0.007 * side * sin(rot + 1.46)
          grass.face(
            [start, (mid[0] + x1, mid[1], mid[2] + z1), end], 0xDEC49B, shade=[0.77, 1.03, 1.21]
          )
  return grass


def stone_course(variant):
  """Three metres long, one metre of battered fieldstone in three courses."""
  part = Part('Batter' + str(variant))
  rng = Random(202 + variant)

  def panel(points, tint, shades):
    part.face([(x + 0.22 * y, y, z) for x, y, z in points], tint, shade=shades)

  panel([(0.0, 0, 0), (0, 0, 3), (0, 1, 3), (0, 1, 0)], 0x3D3E38, [0.55, 0.67, 0.96, 0.82])
  for j in range(3):
    boundaries = [
      0,
      *[k * 0.587 + rng.uniform(-0.06, 0.06) - (0.214 if j % 2 else 0) for k in range(1, 5)],
      3,
    ]
    for a, b in pairwise(boundaries):
      tint = rng.choice([0x777268, 0x5D6056, 0x7D7771, 0x807A6C, 0x555355, 0x777B6A])
      left, right = a + 0.007, b - 0.007
      y0, y1 = j / 3 + 0.008, (j + 1) / 3 - 0.008

      def cut():
        return rng.uniform(0.028, 0.086)

      f = rng.uniform(0.037, 0.067)
      ring = [
        (y0, left + cut()),
        (y0, right - cut()),
        (y0 + cut(), right),
        (y1 - cut(), right),
        (y1, right - cut()),
        (y1, left + cut()),
        (y1 - cut(), left),
        (y0 + cut(), left),
      ]
      outer = [(0.006, y, z) for y, z in ring]
      inner = [
        (-f, (y - j / 3 - 1 / 6) * 0.92 + j / 3 + 1 / 6, (z - a) * 0.935 + a + 0.0325 * (b - a))
        for y, z in ring
      ]
      panel(inner, tint, [0.54, 0.57, 0.72, 0.89, 1.03, 0.94, 0.75, 0.6])
      for k in range(8):
        panel([inner[k - 1], outer[k - 1], outer[k], inner[k]], tint, [0.83, 0.46, 0.48, 0.86])
  return part


def inlet():
  plate = Part('Ditch')
  plate.cuboid((-0.152, -0.059, 1.5), (0.432, 0.119, 3), 0x282825)
  for x in [-0.333, 0.032]:
    plate.cuboid((x, 0.004, 1.5), (0.064, 0.034, 3), 0x988F80)
  for k in range(6):
    z = 0.25 + 0.5 * k
    plate.cuboid((-0.151, 0.007, z), (0.293, 0.018, 0.487), 0xA5A299, 0.84 + 0.083 * sin(k * 7.6))
    for x in [-0.249, -0.056]:
      plate.cuboid((x, 0.016, z), (0.022, 0.002, 0.114), 0x38383B)
  return plate
