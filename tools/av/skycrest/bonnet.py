"""One pressed bonnet, with the two longitudinal swages and a rolled leading edge."""

from math import exp

from metal import patch
from stations import UP, Line, intervals, mix, ramp

# N210 at the outboard joining line. The inner section rises more quickly,
# before the leading radius resolves into the flatter centre of the pressing.
edge_height = Line(
  (68, 637, 0.39),
  (234, 700, 0.39),
  (276, 718, 0.46),
  (320, 740, 0.32),
  (437, 769, 0.223),
  (610, 803, 0.185),
  (850, 841, 0.14),
  (1100, 872, 0.112),
  (1370, 902.6, 0.124),
  (1450, 912.91, 0.132),
  (1518, 922, 0.135),
)
crown = Line(
  (62, 698, 1.37),
  (81, 721, 0.64),
  (120, 741, 0.36),
  (268, 784, 0.224),
  (565, 835, 0.14),
  (850, 870, 0.114),
  (1110, 898, 0.098),
  (1480, 930, 0.07),
)
edge_width = Line((68, 680, 0.022), (253, 685, 0.026), (960, 706), (1450, 721), (1518, 724))
lip = Line((0, 706, 0), (0.442, 706, 0), (0.51, 710), (0.58, 713, 0.5), (0.9, 715), (1, 718))


def leading(q):
  return 68 + 208 * q**1.91


def tail(q):
  return 1421 + 97 * q**2.5


def top(q, station):
  return mix(crown(station), edge_height(station), q * q * (0.36 + 0.64 * q * q))


def skin(t, station):
  q = abs(t)
  a = leading(q)
  x = t * edge_width(station)
  h = top(q, station) + (lip(q) - top(q, a)) * exp(-(station - a) / 103)
  # Shallow shoulders taper off before each turnover, never a separate scoop.
  width = 0.588 + 0.104 * ramp(145, 1250, station)
  rise = ramp(120, 440, station) * ramp(1480, 1234, station)
  h += 7.1 * rise * (1 - ramp(width - 0.19, width + 0.064, q))
  h -= 2.05 * rise * exp(-(((q - width) / 0.05) ** 2))
  return x, h, station


def assemble():
  us = intervals(-1, (-0.82, 9), (-0.39, 27), (0.39, 20), (0.82, 27), (1, 9))
  vs = intervals(0, (0.026, 6), (0.19, 11), (0.9, 36), (1, 10))
  rows = [[skin(t, mix(leading(abs(t)), tail(abs(t)), v)) for t in us] for v in vs]
  patch("Bonnet", rows, UP, "10 Bonnet", roll=2.2, depth=13)
