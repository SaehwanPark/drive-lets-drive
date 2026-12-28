"""Folded strip and in-ground posts. Metres from the outside of the shoulder."""

from itertools import pairwise
from math import cos, sin, tau

from forms import Part


def guard():
  panel = Part("Beam")
  # One strip curls away at both edges and folds back at the mounting web.
  # The 3 m reference chord will be bent onto the two survey sections.
  section = [
    (0.078, 0.418, 0.54),
    (0.068, 0.418, 0.66),
    (0.063, 0.423, 0.84),
    (0.062, 0.435, 0.96),
    (0.060, 0.451, 0.89),
    (0.056, 0.459, 0.89),
    (0.009, 0.498, 0.87),
    (0.003, 0.506, 0.91),
    (0, 0.513, 1.04),
    (0, 0.536, 1.03),
    (0.004, 0.544, 1.04),
    (0.058, 0.587, 0.95),
    (0.062, 0.595, 0.79),
    (0.064, 0.602, 0.65),
    (0.064, 0.621, 0.61),
    (0.062, 0.629, 0.67),
    (0.058, 0.636, 0.74),
    (0.006, 0.679, 0.87),
    (0.002, 0.684, 0.97),
    (0, 0.691, 1.05),
    (0, 0.714, 1.03),
    (0.003, 0.721, 1.02),
    (0.009, 0.728, 1.0),
    (0.056, 0.767, 0.91),
    (0.061, 0.776, 0.96),
    (0.062, 0.796, 1.06),
    (0.067, 0.804, 1.09),
    (0.078, 0.805, 0.89),
  ]
  for (x, y, g), (s, t, k) in pairwise(section):
    panel.plate((x, y, 0), (x, y, 3), (s, t, 3), (s, t, 0), 0xE3E4DE, [g, g, k, k])
  shoe = Part("Stanchion")
  shoe.rod((0.17, -0.42, 0), (0.17, 0.765, 0), 0.069, 0.068, 0xBEC2BD, 14, caps=True)
  shoe.rod((0.17, 0.744, 0), (0.17, 0.78, 0), 0.072, 0.072, 0x9FA8AB, 14, caps=True)
  shoe.rod((0.17, 0.778, 0), (0.17, 0.791, 0), 0.072, 0.058, 0xBCC2BE, 14, caps=True)
  shoe.cuboid((0.093, 0.61, 0), (0.052, 0.235, 0.082), 0x9EA29C)
  shoe.rod((0.17, -0.21, 0), (0.17, 0.024, 0), 0.132, 0.124, 0x817F74, 10, caps=True)
  shoe.rod((0.17, 0.024, 0), (0.17, 0.035, 0), 0.124, 0.109, 0xA5A195, 10, caps=True)
  shoe.rod((0.17, 0.031, 0), (0.17, 0.051, 0), 0.075, 0.07, 0x6B6057, 12, caps=True)
  shoe.cuboid((0.06, 0.612, 0), (0.012, 0.054, 0.105), 0x8D938C)
  shoe.rod((0.058, 0.612, 0), (0.047, 0.612, 0), 0.025, 0.025, 0xBEC3BE, 10, caps=True)
  shoe.rod((0.047, 0.612, 0), (0.032, 0.612, 0), 0.017, 0.013, 0xAFB4B8, 6, caps=True)
  splice = Part("Splice")
  for (x, y, g), (s, t, k) in pairwise(section):
    splice.plate(
      (x - 0.004, y, -0.004),
      (x - 0.004, y, 0.17),
      (s - 0.004, t, 0.17),
      (s - 0.004, t, -0.004),
      0xDCDFDA,
      [g * 0.81, g, k, k * 0.81],
    )
    splice.plate(
      (x - 0.004, y, 0.17),
      (x + 0.002, y, 0.17),
      (s + 0.002, t, 0.17),
      (s - 0.004, t, 0.17),
      0x73797B,
    )
  for z in [0.033, 0.129]:
    for y in [0.523, 0.703]:
      splice.rod((-0.003, y, z), (-0.01, y, z), 0.021, 0.019, 0x8C8B7D, 9, caps=True)
      splice.rod((-0.009, y, z), (-0.02, y, z), 0.015, 0.008, 0xC4C4B8, 7, caps=True)
  return [panel, shoe, splice]


def marker():
  post = Part("Stud")
  film = Part("StudGlass")
  post.rod((0.17, 0.756, 0), (0.17, 1.056, 0), 0.023, 0.021, 0x858E8F, 8, caps=True)
  post.rod((0.17, 1.062, -0.038), (0.17, 1.062, 0.038), 0.071, 0.071, 0x333635, 18, caps=True)
  for side, colour in [(-1, 0xF98419), (1, 0xFFFCED)]:
    post.rod(
      (0.17, 1.062, 0.029 * side),
      (0.17, 1.062, 0.039 * side),
      0.073,
      0.071,
      0xC7C8C0,
      20,
      caps=True,
    )
    film.rod(
      (0.17, 1.062, 0.04 * side), (0.17, 1.062, 0.045 * side), 0.061, 0.058, colour, 20, caps=True
    )
  return [post, film]


def trough():
  ledge, mesh = Part("Sump"), Part("Grate")
  # The slots reveal the dark inset under the grate, never the sky.
  ledge.cuboid((-0.155, 0.007, 1.5), (0.48, 0.014, 3), 0x837F73)
  for x in [-0.36, 0.047]:
    ledge.cuboid((x, 0.026, 1.5), (0.073, 0.024, 3), 0xA09C8F)
    ledge.cuboid((x - 0.029, 0.04, 1.5), (0.012, 0.008, 3), 0xC1BEB1)
  ledge.cuboid((-0.157, 0.015, 1.5), (0.333, 0.005, 3), 0x353534)
  for n in range(3):
    k = n + 0.5
    for s in [-1, 1]:
      mesh.cuboid((-0.157 + s * 0.153, 0.03, k), (0.012, 0.027, 0.989), 0x767D79)
      mesh.cuboid((-0.157, 0.031, k + s * 0.487), (0.297, 0.027, 0.012), 0x8B9088)
    for x in [-0.238, -0.093]:
      mesh.cuboid((x, 0.034, k), (0.006, 0.013, 0.966), 0x93958B)
    for j in range(24):
      mesh.cuboid((-0.157, 0.036, k + (j - 11.5) * 0.04), (0.298, 0.018, 0.0065), 0x96998F)
  lid = Part("Cover")
  for j in range(6):
    z = 0.25 + 0.5 * j
    for s in [-1, 1]:
      lid.cuboid((-0.157 + s * 0.114, 0.03, z), (0.088, 0.025, 0.494), 0xAAACA4)
      lid.cuboid((-0.157, 0.03, z + s * 0.133), (0.143, 0.025, 0.225), 0xA6A79F)
  return [ledge, mesh, lid]


def convex():
  body = Part("Convex")
  wraps = Part("Sleeves")
  x = 0.62
  body.rod((x, -0.53, 0), (x, 3.49, 0), 0.057, 0.052, 0xCC5C1D, 18, caps=True)
  body.rod((x, -0.13, 0), (x, 0.17, 0), 0.168, 0.129, 0x858070, 12, caps=True)
  body.rod((x, 3.48, 0), (x, 3.504, 0), 0.056, 0.048, 0xA53D10, 14, caps=True)
  for h in [1.28, 1.67, 2.06]:
    wraps.rod((x, h, 0), (x, h + 0.147, 0), 0.058, 0.058, 0xE4DBBC, 14)
  for h in [2.65, 3.34]:
    body.rod((x, h, 0), (x, h + 0.075, 0), 0.069, 0.069, 0x93928B, 14, caps=True)
    for s in [-1, 1]:
      body.rod(
        (x + 0.07, h + 0.038, s * 0.019),
        (x + 0.07, h + 0.038, s * 0.078),
        0.022,
        0.021,
        0x89867E,
        6,
        caps=True,
      )

  # The retained reflective cap is a sphere of R=.82, half-angle .67 rad.
  # Wrap its original 0.09 rad downward pitch exactly at the rolled rim.
  def point(i, r, d):
    a = tau * i / 64
    y = r * sin(a)
    return (0.51 - d * cos(0.09) - y * sin(0.09), 3.02 + y * cos(0.09) - d * sin(0.09), r * cos(a))

  rings = [
    (0.507, 0.092, 0x252725),
    (0.513, 0.123, 0x282D2F),
    (0.527, 0.122, 0x3F3F3C),
    (0.533, 0.114, 0xD95F19),
    (0.534, 0.047, 0xDE601C),
    (0.526, 0.036, 0xBB4811),
    (0.499, 0.025, 0xCF5117),
    (0.41, -0.009, 0xD75719),
    (0.31, -0.036, 0xCE5513),
    (0.19, -0.054, 0xCD5313),
    (0.087, -0.068, 0xA13C16),
    (0.014, -0.071, 0xA13C16),
  ]
  for i in range(64):
    for (r, d, c), (s, h, _) in pairwise(rings):
      body.plate(point(i, r, d), point(i + 1, r, d), point(i + 1, s, h), point(i, s, h), c)
  return [body, wraps]
