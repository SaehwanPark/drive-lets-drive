"""Model a corner on the right front bearing, in mm. Attach after shaping the assembly."""

from math import cos, sin, tau

from stations import FRONT, Line, span

OFFSET, RADIUS, TRACK = 30.0, 315.7, 740.0
CENTRE = (TRACK, RADIUS, FRONT)
ALLOY = "50 Forging"
HUB = "51 Wheel hardware"
RUBBER = "52 Tyre"
ROTOR = "53 Disc and hat"
CLAMP = "54 Calliper"
PCD = 114.3
PITCH = tau / 5
CLOCK = -0.438

# Distance along the bearing from the nominal centre plane. The face travels
# outwards from the nut wells, then turns back in before it meets the bead.
bowl = Line(
  (29, 63, -0.16),
  (36, 60.2, -0.36),
  (44, 59.3, 0.09),
  (59, 64.3, 0.49),
  (85, 83.4, 0.89),
  (102, 95, 0.42),
  (128, 100.3, 0.07),
  (157, 100.1, -0.035),
  (177, 99.3, -0.006),
  (185, 99.7, 0.21),
  (190, 102.2, 0.65),
  (193, 103.05, 0),
  (200, 99, -1),
)


def wheel_point(d, h, s):
  return (TRACK + d, RADIUS + h, FRONT + s)


def polar(r, a):
  return r * cos(a), r * sin(a)


def circle(r, count, offset=(0, 0)):
  return [(offset[0] + r * cos(a), offset[1] + r * sin(a)) for a in span(0, tau, count)[:-1]]


def centres():
  return [CLOCK + i * PITCH for i in range(5)]
