"""Fixed opposed callipers. Only the disc rotates with the hub."""

from math import asin, pi, sin

from fittings import turn
from metal import patch
from rotors import FACE
from stations import OUT, SIDES, Line, span
from wheel_frame import CLAMP, polar, wheel_point


# The front unit leads its axle. The smaller rear unit trails its axle.
def position(front, x, r, t):
  a = (-pi / 2 + 0.17 if front else pi / 2 + 0.12) + t / 128
  return wheel_point(x, *polar(r, a))


def body(front, side):
  half = 83 if front else 63
  inner, outer = (95, 146) if front else (100, 143)
  d = FACE if side == 1 else FACE - (32 if front else 18)
  rows = []
  lift = Line((0, 22, 0), (0.46, 23, 0), (0.72, 22, -15), (0.907, 17, -43), (1, 9, -190))
  for t in span(-1, 1, 40):
    k = abs(t)
    rise = lift(k)
    low = inner + 5 * k * k + 12 * k**7
    high = outer + 6 - 7 * k**5
    shape = [
      (low + 2, 3),
      (low + 0.5, 4),
      (low, 5),
      (low + 0.12, rise - 4),
      (low + 1.2, rise - 1.4),
      (low + 4, rise),
      (low + 11, rise + 0.9),
      (high - 8, rise + 0.6),
      (high - 4, rise - 0.35),
      (high - 1.2, rise - 1.4),
      (high, rise - 3.8),
      (high + 0.25, 6),
      (high - 1.3, 4),
      (high - 3, 3),
    ]
    rows.append([position(front, d + x * side, r, half * t) for r, x in shape])
  face = "Outer" if side > 0 else "Inner"
  patch(face + " yoke", rows, (side, 0, 0), CLAMP, "Coated alloy", wrap=True, closed=True)
  # Backing plate and the pad behind the yoke.
  for name, start, stop, mat in [(" lining", 0.52, 3.3, "Carbon"), (" shoe", 3.1, 5, "Hub iron")]:
    rows = []
    # The shoe lengths are chords across the pad. F5405 section 803 g6-g8.
    pad_half = 58 if front else 35.9
    for u in span(-1, 1, 17):
      low = (97 if front else 111) + 4 * u**6
      high = (147 if front else 147.5) - 3 * u**8
      rows.append(
        [
          position(front, d + side * x, r, 128 * asin(pad_half * u / r))
          for r, x in [(low, start), (low, stop), (high, stop), (high, start)]
        ]
      )
    patch(face + name, rows, (side, 0, 0), CLAMP, mat, wrap=True, closed=True)

  for i, t in enumerate([-27, 27] if front else [0]):
    r = 24.7 if front else 25.6
    origin = position(front, d, 124.3, t)
    profile = [
      (r, 9),
      (r + 0.84, 18),
      (r + 0.48, 21),
      (r, 24),
      (r - 0.9, 25.8),
      (r - 2.4, 27.6),
      (r - 5, 28.8),
      (r - 12, 29.7),
      (0.03, 30.3),
    ]
    turn(face + " cylinder " + str(i), origin, (side, 0, 0), profile, CLAMP, "Coated alloy", 48)


def bridge(front, sign):
  # The bridge straddles the disc at each end of the pad, leaving a vent above it.
  d = FACE - (32 if front else 18)
  half = 59 if front else 41
  rows = []
  for t in span(-1, 1, 18):
    low = 149.6
    high = 166.5 - 5 * t**4
    profile = [
      (d - 14, low),
      (d - 16, low - 8),
      (d - 12, 136),
      (d - 3, 134),
      (d - 1, 140),
      (d - 0.72, low),
      (FACE + 0.72, low),
      (FACE + 1, 140),
      (FACE + 4, 134),
      (FACE + 12, 136),
      (FACE + 16, low - 8),
      (FACE + 14, low),
      (FACE + 11, high - 4),
      (FACE + 9, high - 1.8),
      (FACE + 6, high),
      (d - 6, high),
      (d - 9, high - 1),
      (d - 12, high - 3),
    ]
    rows.append([position(front, x, r, sign * half + 14 * t) for x, r in profile])
  patch("Bridge " + str(sign), rows, OUT, CLAMP, "Coated alloy", wrap=True, closed=True)
  # Recessed through-bolt heads visible from the face of the wheel.
  for i, (r, t) in enumerate(((143, half * 0.91), (119, half + 16))):
    h = 23 if i == 0 else 18
    p = position(front, FACE + h, r, t * sign)
    tag = f" {sign}.{i}"
    turn(
      "Bridge shoulder" + tag,
      p,
      OUT,
      [(7, -7), (7, 0), (6.1, 1.1), (4, 1.4), (0.06, 1.4)],
      CLAMP,
      "Hub iron",
      32,
    )
    turn(
      "Bridge head" + tag,
      p,
      OUT,
      [(4.8, 0), (4.85, 3), (4.1, 4.4), (2.4, 4.5), (0.06, 4.3)],
      CLAMP,
      "Passivated",
      6,
    )
    turn(
      "Bridge centre" + tag,
      p,
      OUT,
      [(2.6, 3.6), (2.7, 4.5), (2.15, 4.6), (0.03, 4.6)],
      CLAMP,
      "Hub iron",
      6,
    )


def ribs(front):
  for i in (-1, 1):
    for j in (-1, 1):
      rows = []
      for t in span(0, 1, 13):
        height = 21.1 + 6.9 * sin(pi * t) ** 0.5
        u = ((40 if front else 16) + 31 * t) * j
        rows.append(
          [
            position(front, FACE + x, 124 + 4.2 * i + w, u)
            for w, x in [(-3, 16), (-2.4, height - 1), (0, height), (2.4, height - 1), (3, 16)]
          ]
        )
      patch(f"Brace {i}.{j}", rows, OUT, CLAMP, "Coated alloy")
  rows = []
  for t in span(-1, 1, 18):
    u = (40 if front else 21) * t
    rows.append(
      [
        position(front, FACE + x, 124 + w, u)
        for w, x in [
          (-8, 20),
          (-7.6, 30.4),
          (-6.7, 31.4),
          (-5.6, 31.8),
          (5.6, 31.8),
          (6.7, 31.4),
          (7.6, 30.4),
          (8, 20),
        ]
      ]
    )
  patch("Raised land", rows, OUT, CLAMP, "Hub iron", wrap=True, closed=True)


def retainer(front):
  """Cross-pins and the folded anti-rattle clip through the centre of the bridge."""
  span_x = 32 if front else 18
  mid = FACE - span_x / 2
  t = 33 if front else 19
  for i in SIDES:
    origin = position(front, mid, 153.3, t * i)
    dx = span_x / 2
    turn(
      "Retaining pin " + str(i),
      origin,
      OUT,
      [
        (1.8, -dx - 9),
        (2.25, -dx - 8),
        (2.25, dx + 7),
        (3.6, dx + 7.45),
        (3.6, dx + 10.1),
        (3.3, dx + 10.5),
        (0.06, dx + 10.8),
      ],
      CLAMP,
      "Zinc",
      24,
    )
    for side in SIDES:
      point = position(front, mid + side * (dx + 3.7), 151.6, t * i)
      turn(
        "Pin sleeve " + str((i, side)),
        point,
        (side, 0, 0),
        [(4.5, -2.4), (5.1, 0), (4.77, 2.8), (3.3, 3.4), (2.4, 3.4), (2, 3.1)],
        CLAMP,
        "Coated alloy",
        24,
      )
  rows = []
  for f in span(-1, 1, 26):
    h = 154.5 - 4.3 * abs(f) ** 3
    rows.append(
      [
        position(front, mid + x, h + r, (t + 4.9) * f)
        for x, r in [(-5, 0), (-5.2, 0.41), (-4.8, 0.83), (4.8, 0.83), (5.2, 0.41), (5, 0)]
      ]
    )
  patch(
    "Pad clip",
    rows,
    tuple(a - b for a, b in zip(position(front, 0, 1, 0), position(front, 0, 0, 0))),
    CLAMP,
    "Passivated",
    wrap=True,
    closed=True,
  )
  rows = []
  for f in span(-1, 1, 20):
    h = 154 - 3.6 * f * f
    rows.append(
      [
        position(front, mid + f * (span_x / 2 + 4), h + r, y)
        for y, r in [(-6, 0), (-6.2, 0.41), (-5.8, 0.83), (5.8, 0.83), (6.2, 0.41), (6, 0)]
      ]
    )
  patch(
    "Spreader",
    rows,
    tuple(a - b for a, b in zip(position(front, 0, 1, 0), position(front, 0, 0, 0))),
    CLAMP,
    "Passivated",
    wrap=True,
    closed=True,
  )


def shield(front):
  # Stamped backing plate with the caliper quadrant cut away.
  d = -22 if front else -11
  rows = []
  for t in span(0, 1, 100):
    arc = 0.766 + (2 * pi - 1.532) * t
    lip = 153.5 - 14 * (2 * t - 1) ** 12
    rows.append(
      [
        position(front, d + x - 4.2 * (2 * t - 1) ** 12, r, arc * 128)
        for x, r in [
          (0, 50),
          (0, 68),
          (1, 73),
          (5, 78),
          (6, 87),
          (4.7, 92),
          (4, lip - 15),
          (4.2, lip - 8),
          (7, lip - 4),
          (10, lip - 1.3),
          (12, lip),
          (14, lip),
        ]
      ]
    )
  patch("Splash guard", rows, OUT, CLAMP, "Grained steel", roll=0.64, depth=1.56)


def assemble(front):
  shield(front)
  for sign in SIDES:
    body(front, sign)
    bridge(front, sign)
  ribs(front)
  retainer(front)
