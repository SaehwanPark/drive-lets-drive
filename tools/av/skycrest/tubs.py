"""Returns of the four wheel openings and the recesses behind the wings."""

from math import cos, pi, sin

from flank import outer
from metal import patch
from stations import SIDES, mix, ramp, span, suffix

TUB = "16 Wheel housings"


def tub(side, fore):
  label = ("Front" if fore else "Rear") + suffix(side)
  centre, half, rise = (952, 378, 378) if fore else (3564, 372, 365)

  def arc(r, a):
    return centre - (half + r) * cos(a), 330 + (rise + r) * sin(a)

  wall = []
  lip = []
  inside = []
  for a in span(0, pi, 92):
    s, h = arc(0, a)
    x = outer(s, h)
    lip.append([])
    for offset, drop in ((3, 3), (-1, 7), (-1.8, 17), (-1.4, 22), (1, 26), (7, 27)):
      z, y = arc(offset, a)
      lip[-1].append((side * (x - drop), y, z))
    row = []
    for r, w in (
      (2, x - 20),
      (5, x - 31),
      (10, x - 46),
      (16, 744),
      (21, 650),
      (23, 536),
      (19, 511),
      (0, 485),
    ):
      z, y = arc(r, a)
      row.append((side * w, y, z))
    wall.append(row)
    inside.append(
      [
        (side * (485 - 34 * sin(pi * u) * sin(a)), mix(195 + 80 * ramp(0.48, 0, sin(a)), h, u), s)
        for u in span(0, 1, 9)
      ]
    )
  # Tangents run down into the sill and the bumper closures below hub height.
  for k, end in ((1, wall[0]), (-1, wall[-1])):
    low = (196 if k == 1 else 216) if fore else (216 if k == 1 else 318)
    guard = []
    for t in span(0, 1, 5):
      guard.append(
        [(x - side * t * t * 11, mix(h, low, t), s + k * (3 * t + 2 * t * t)) for x, h, s in end]
      )
    patch("Liner heel " + label + str(k), guard, (0, 0, k), TUB, "Backing")
  patch("Arch return " + label, lip, (0, -1, 0), TUB, "Moulding")
  patch("Liner " + label, wall, (0, -1, 0), TUB, "Backing")
  patch("Inner wheelhouse " + label, inside, (side, 0, 0), TUB, "Backing")


def assemble():
  for side in SIDES:
    for fore in (True, False):
      tub(side, fore)
