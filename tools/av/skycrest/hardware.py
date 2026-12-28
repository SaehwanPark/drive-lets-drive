"""Small parts of the door and quarter. Recesses follow their surrounding pressing."""

from math import cos, sin, tau

from flank import body, outer
from metal import patch
from quarters import DOOR_A, DOOR_B, aperture, jamb
from stations import SIDES, mix, ramp, span, suffix
from trimmed import panel

GROUP = "14 Locks and appliques"


def local(side, s, v, offset=0):
  x, h, z = body(side, s, v)
  return x + offset * side, h, z


def door_lock(side):
  at = 2741

  def ring(radius, offset):
    return [
      local(side, at + radius * cos(a), -23 + radius * sin(a), offset)
      for a in span(0, tau, 32)[:-1]
    ]

  edge = [
    ring(r, d)
    for r, d in [(13, -13), (13, -1), (12, 0), (11, 0.25), (9.5, -0.8), (8, -1.6), (0.2, -1.6)]
  ]
  patch("Cylinder" + suffix(side), edge, (side, 0, 0), GROUP, "Brushed", wrap=True)
  patch(
    "Keyway" + suffix(side),
    [[local(side, at + s, v, -0.9) for s in (-1.1, 1.1)] for v in (-30, -16)],
    (side, 0, 0),
    GROUP,
    "Backing",
  )


def handle(side):
  tail = suffix(side)
  opening = aperture(2685, -9, 179, 68, 30)

  def ring(k, offset):
    return [local(side, 2685 + (s - 2685) * k, -9 + (v + 9) * k, offset) for s, v in opening]

  patch(
    "Grip bezel" + tail,
    [
      ring(k, d)
      for k, d in [
        (1.05, -9),
        (0.986, -3),
        (0.967, -0.7),
        (0.944, -0.25),
        (0.927, -1.1),
        (0.91, -5),
      ]
    ],
    (side, 0, 0),
    GROUP,
    "Brushed",
    wrap=True,
  )
  patch(
    "Grip well" + tail,
    [
      ring(k, d)
      for k, d in [
        (1.11, -11),
        (0.927, -4),
        (0.895, -8),
        (0.81, -24),
        (0.68, -29),
        (0.45, -32),
        (0.01, -32),
      ]
    ],
    (side, 0, 0),
    GROUP,
    "Backing",
    wrap=True,
  )
  rows = []
  for v, scale, d in [
    (21, 0.59, -3),
    (20, 0.72, -0.6),
    (16, 0.84, 0.5),
    (10, 0.90, 1.6),
    (-3, 0.947, 2.9),
    (-6, 0.949, 3.3),
    (-8, 0.94, 2.3),
    (-9, 0.91, -2),
  ]:
    rows.append([local(side, 2685 + 85 * q * scale, v, d - 1.2 * q**4) for q in span(-1, 1, 23)])
  patch("Door pull" + tail, rows, (side, 0, 0), GROUP, roll=0.65, depth=4)
  door_lock(side)


def fuel():
  def point(s, h):
    return outer(s, h), h, s

  points = [(s, h) for s in range(3876, 4042, 10) for h in range(665, 801, 10)]
  panel(
    "Filler flap",
    aperture(3959, 733, 172, 135, 27),
    [],
    points,
    point,
    (1, 0, 0),
    GROUP,
    hem=(1.4, 7),
  )
  patch(
    "Filler reveal",
    [[(outer(s, h) - 13, h, s) for s in range(3860, 4071, 12)] for h in range(651, 821, 10)],
    (1, 0, 0),
    GROUP,
    "Backing",
  )


def guard(side):
  for name, start, end in [
    ("Leading bead", 1349, DOOR_A(480) - 3.25),
    ("Door bead", DOOR_A(480) + 3.25, DOOR_B(480) - 3.25),
    ("Trailing bead", DOOR_B(480) + 3.25, 3198),
  ]:
    rows = []
    for s in span(start, end, max(20, round((end - start) / 17))):
      weight = 0.15 + 0.85 * ramp(1349, 1418, s) * ramp(3198, 3168, s)
      line = 479 + (s - 1550) * 0.001
      row = []
      for h, d in ((10, -1.2), (9, 1.7), (4, 7.2), (1, 8.1), (-2, 8), (-7, 5.4), (-9, 2), (-9, -2)):
        level = line + h * weight
        row.append((side * (outer(s, level) + d * weight), level, s))
      rows.append(row)
    patch(name + suffix(side), rows, (side, 0, 0), GROUP, roll=0.32, depth=2)


def jamb_shadows(side):
  for fore, label in ((True, "Hinge channel"), (False, "Latch channel")):
    rows = [
      [local(side, s + offset, v, -19) for offset in (-18, -6, 6, 18)] for s, v in jamb(fore, 0)
    ]
    patch(label + suffix(side), rows, (side, 0, 0), GROUP, "Backing")
  rows = [[local(side, s, 150, d) for d in (-24, -14, -8, 0, 4)] for s in span(428, 1473, 87)]
  rows = [[(x, h - 15, z) for x, h, z in row] for row in rows]
  patch("Bonnet drain" + suffix(side), rows, (0, 1, 0), GROUP, "Backing")


def sill(side):
  # Run one continuous rolled section below the door. The upper return tracks
  # the metal above it, the outer nose changes much less. Ordering the knuckles
  # between these two lines prevents the bright crease folding onto itself.
  for name, start, end in [("Front spat", 1330, 1578), ("Sill extension", 1582, 3194)]:
    rows = []
    for s in [
      start,
      start + 2.1,
      *span(start + 5, end - 5, max(22, round((end - start) / 13))),
      end - 2.1,
      end,
    ]:
      front = max(0, 1 - (s - 1330) / 275) ** 2
      rear = max(0, 1 - (3194 - s) / 336) ** 2
      seam = ramp(1495, 1580, s) * ramp(1665, 1580, s)
      cap = outer(s, 318) - 1.4
      peak = 843.1 + 10.8 * front + 8.4 * rear - 1.4 * seam

      def edge(t, a=cap, b=peak):
        return mix(a, b, t)

      profile = [
        (722, 315),
        (cap - 13, 315.2),
        (cap - 4, 315.1),
        (cap - 1, 314.7),
        (cap, 313.9),
        (edge(0.027), 312),
        (edge(0.088), 310.6),
        (edge(0.22), 309.4),
        (edge(0.53), 307.1),
        (edge(0.74), 304.9),
        (edge(0.88), 301.2),
        (edge(0.966), 295.1),
        (peak, 287.4),
        (peak - 0.66, 279.5),
        (peak - 5.4, 266.7),
        (peak - 15, 256),
        (807 + 9 * front, 240),
        (779, 225),
        (741, 217),
        (712, 216.5),
        (705, 220),
        (704, 251),
        (704, 290),
        (705, 306),
        (708, 313),
      ]
      row = []
      for x, h in profile:
        drop = ramp(314, 217, h)
        row.append(
          (
            side * x,
            h + drop * (front + rear) * 7,
            s + seam * drop * 17 - (front - rear) * drop * 4,
          )
        )
      rows.append(row)
    patch(name + suffix(side), rows, (side, 0, 0), "15 Sills", wrap=True, closed=True)
  reveal = [
    [(side * (outer(s, 318) - 12), h, s) for h in (292, 331)] for s in span(1330, 3192, 103)
  ]
  patch("Door threshold seal" + suffix(side), reveal, (side, 0, 0), "15 Sills", "Backing")


def assemble():
  for side in SIDES:
    jamb_shadows(side)
    handle(side)
    guard(side)
    sill(side)
  fuel()
