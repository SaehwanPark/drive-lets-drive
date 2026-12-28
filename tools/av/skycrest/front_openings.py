"""Lamp pockets. Shared jambs for the separate glass and indicator modules."""

import numpy as np
from bonnet import leading, lip
from flank import body
from metal import patch
from nose import COVER, header, wrap
from stations import FORE, SIDES, mix, span, suffix
from trimmed import softened, trace


def light(u, t):
  # Radiused upper inner corner follows the swept leading edge of the hood.
  x = mix(291 + 54 * t + 9 * t**5, 663 + 22 * t**1.36, u)
  h = mix(header(x) + 10.6, lip(x / 686) - 6.2, t)
  z0 = wrap(x, header(x))[2] + 7.8
  z1 = leading(x / 686) - 4.6 - 6 * (x / 686) ** 6
  return np.array([x, h, mix(z0, z1, t) - 4.4 * t * (1 - t)])


def indicator(u, t):
  # Blend between the rectangular seam, the pressed wing and the curved
  # bumper shoulder. Keep the last ten millimetres for the turn into the jamb.
  a = light(1, t)
  q = 666 + u * 313
  c = np.asarray(wrap(q, header(q))) + [0, 9.6, 6.1]
  b = np.asarray(body(1, 425, 150 * (1 - u))) - [1.7, 4.1, 6.3]
  c += (light(1, 0) - np.asarray(wrap(666, header(666))) - [0, 9.6, 6.1]) * (1 - u)
  b += (light(1, 1) - np.asarray(body(1, 425, 150)) + [1.7, 4.1, 6.3]) * (1 - u)
  blend = mix(c, b, t) + (1 - u) * (a - mix(light(1, 0), light(1, 1), t))
  return blend + [3.5 * u * (1 - u), 0, -4.5 * t * (1 - t)]


def perimeter(corner):
  size = (204, 102) if corner else (355, 110)
  p = trace(
    softened([(0, 0), (size[0], 0), size, (0, size[1])], [4, 5, 4, 4] if corner else [9, 5, 7, 21]),
    10,
  )
  return p / size


def pocket(side, corner):
  form = indicator if corner else light
  name = ("Corner" if corner else "Headlight") + suffix(side)
  path = perimeter(corner)
  normal = np.array([side, 0, -1] if corner else [0, 0, -1])
  rows = []
  growth = 0.039 if corner else 0.024
  for f, h, d in (
    (1.03, 1.095, 10),
    (1 + growth, 1.092, 5),
    (1.007, 1.05, 0.6),
    (0.984, 1.009, -0.4),
    (0.975, 0.983, 3),
    (0.966, 0.963, 10),
    (0.952, 0.919, 46),
    (0.916, 0.86, 93),
  ):
    row = []
    for u, t in path:
      a = 0.5 + (u - 0.5) * f
      b = 0.5 + (t - 0.5) * h
      # Extrapolate through the small bevel even at the pinched outer end.
      b0 = min(1.0, max(0.0, b))
      tangent = (
        (form(a, 0.012) - form(a, 0)) / 0.012 if b < 0 else (form(a, 1) - form(a, 0.988)) / 0.012
      )
      x, y, z = form(a, b0) + (b - b0) * tangent
      k = (u * 0.75 + 0.18) if corner else u * 0.085
      row.append(((x - k * d) * side, y, z + (1 - k * 0.67) * d))
    rows.append(row)
  patch(name + " seal", rows, normal, COVER, "Moulding", wrap=True)
  end = np.asarray(rows[-1])
  center = np.mean(end, axis=0)
  patch(
    name + " bucket",
    [end, mix(end, center, 0.32), mix(end, center, 0.999)],
    normal,
    COVER,
    "Backing",
    wrap=True,
  )
  # A separate body-colour return descends to the bumper. At the grille
  # opening it turns upward to meet the underside of the bonnet.
  rows = []
  for u in span(1, 0, 36):
    x, h, z = form(u, 0)
    k = 0.88 * u if corner else 0.0
    rows.append(
      [
        ((x - k * a) * side, h + dh, z + (1 - k) * a)
        for dh, a in [(-1, 22), (-2, 4), (-4, 1), (-6, 0), (-14, -0.6), (-19, 2), (-23, 16)]
      ]
    )
  patch(name + " seating", rows, normal, COVER)
  if not corner:
    rows = []
    for t in span(0, 1, 21):
      x, h, z = form(0, t)
      rows.append(
        [
          ((x + dx) * side, h, z + d)
          for dx, d in [(-12, 91), (-12, 11), (-10, 5), (-8, 4), (-5, 5), (1, 12), (4, 54)]
        ]
      )
    patch(name + " apron", rows, FORE, COVER, "Fold")


def shroud(side):
  # A ray from the other lamp must hit the jamb or the radiator, even
  # across the three-quarter view. Return the apron around the cooler.
  rows = []
  for t in span(0, 1, 19):
    x, y, z = light(0, t)
    h = y - 18 + 34 * t
    rows.append(
      [
        (side * (x + dx), h, depth)
        for dx, depth in [
          (-9, z + 25),
          (-10.2, z + 60),
          (-11.4, z + 76),
          (-13.3, z + 85),
          (-13, z + 105),
          (-9, 262),
          (-8, 291),
        ]
      ]
    )
  patch("Radiator shroud" + suffix(side), rows, (-side, 0, 0), "22 Cooler and grilles", "Backing")


def assemble():
  for side in SIDES:
    pocket(side, False)
    pocket(side, True)
    shroud(side)
  for height, direction in [(579, 1), (722, -1)]:
    rows = []
    for x in span(-366, 366, 43):
      z = 77 + 0.00047 * x * x
      section = [
        (x, height - direction * dy, depth)
        for dy, depth in ((0, z), (2, z + 31), (5, 198), (7, 296))
      ]
      if direction > 0:
        # The bumper rolls back behind its upper edge. Seat the lower
        # crossrail inside that return so steep, oblique rays cannot pass
        # between it and the radiator shelf.
        seating = header(abs(x)) - 7
        start = wrap(x, seating)[2]
        section[:0] = [(x, seating, start + 5), (x, seating + 2, start + 16)]
      rows.append(section)
    patch("Radiator crossrail", rows, (0, direction, 0), "22 Cooler and grilles", "Backing")
