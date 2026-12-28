"""Laminated windscreen, heated backlight, dropping door glasses and fixed quarters."""

import numpy as np
from apertures import perp, post, screen
from flank import window_h
from greenhouse import reveal
from metal import finish, normalized, patch
from optics import dielectric, plate
from stations import SIDES, UP, intervals, mix, span, suffix
from trimmed import panel, softened, trace

FRONT = "67 Windscreen"
BACK = "68 Heated backlight"
DOORS = "69 Door glasses"
QUARTER = "70 Quarter windows"


def thickness(front):
  return 5.38 if front else 4.1


def screen_point(front, q, t, height=0):
  return screen(front, q, t) + normalized(perp(front, q, t)) * height


def margin(front, q, t):
  return screen_point(front, q, t, -thickness(front) - 0.17)


def perimeter(front):
  # A narrow ceramic band, with extra room around the bonded bottom edge.
  name = "Front frit" if front else "Backlight frit"
  group = FRONT if front else BACK
  us = intervals(-1, (-0.92, 12), (0.92, 56), (1, 12))
  ts = intervals(0, (0.1, 10), (0.9, 48), (1, 10))
  nw = 0.026 if front else 0.037
  ht = 0.043 if front else 0.053
  bottom = 0.062 if front else 0.053
  ring = []
  for q in us[:-1]:
    ring.append(((q, 0), (q * (1 - nw), bottom + 0.03 * abs(q) ** 28)))
  for t in ts[:-1]:
    ring.append(((1, t), (1 - nw, mix(bottom + 0.03, 1 - ht - 0.034, t))))
  for q in us[:0:-1]:
    ring.append(((q, 1), (q * (1 - nw), 1 - ht - 0.034 * abs(q) ** 28)))
  for t in ts[:0:-1]:
    ring.append(((-1, t), (-1 + nw, mix(bottom + 0.03, 1 - ht - 0.034, t))))
  rows = []
  for f in span(0, 1, 5):
    rows.append([margin(front, *mix(np.array(a), np.array(b), f)) for a, b in ring])
  patch(name, rows, UP, group, "Ceramic", wrap=True)


def laminated(front):
  name = "Front screen" if front else "Backlight"
  qs = intervals(-1, (-0.875, 9), (0.875, 58), (1, 9))
  ts = intervals(0, (0.09, 9), (0.8, 47), (1, 18))
  p = np.asarray([[screen(front, q, t) for q in qs] for t in ts])
  n = normalized(np.array([[perp(front, q, t) for q in qs] for t in ts]))
  ob = plate(
    name,
    p,
    p - thickness(front) * n,
    UP,
    FRONT if front else BACK,
    "Laminated" if front else "Rear glass",
  )
  ob["gauge_mm"] = thickness(front)
  perimeter(front)


def defroster():
  # Shallow copper-coloured traces on the inside. Busbars lie at the
  # edge of the ceramic, behind the return of the rubber weatherstrip.
  for i, t in enumerate(span(0.094, 0.887, 17)):
    rows = [
      [screen_point(False, q, t + d, -4.18) for q in span(-0.96, 0.96, 65)]
      for d in (-0.00053, 0.00053)
    ]
    patch("Heater trace " + str(i), rows, UP, BACK, "Heater")
  for side in SIDES:
    rows = [
      [screen_point(False, side * q, t, -4.15) for q in (0.956, 0.964)]
      for t in span(0.072, 0.91, 57)
    ]
    patch("Heater contact" + suffix(side), rows, UP, BACK, "Heater")


def lateral(front, h, s):
  # Single, gently bowed surfaces across the opening. Analytic fits to
  # the roof channel, bottom seal and post, inboard of the rubber lands.
  y = h - 920
  if front:
    z = s - 2500
    return (
      755.636
      - 0.48431 * y
      - 0.002888 * z
      - 0.00025406 * y * y
      + 0.000009188 * z * z
      + 0.00002465 * y * z
      - 9.5
    )
  z = s - 3000
  return (
    755.947
    - 0.4562 * y
    - 0.02264 * z
    - 0.00031666 * y * y
    - 0.000161 * z * z
    - 0.00004281 * y * z
    - 7
  )


def side_point(side, front, h, s):
  return np.array([side * lateral(front, h, s), h, s])


def plane(front, u, t):
  if front:
    a = 1616
    k = mix(0.009, 1.565, u)
    bottom = mix(a + 5, 2817, u)
  else:
    k = mix(1.65, 2.972, u)
    bottom = mix(2884, 3319, u)
  _, top, z = reveal(k)
  delta = post(t)[0] - mix(post(0)[0], post(1)[0], t)
  s = mix(bottom, z, t) + delta * (u if front else 1 - u)
  return mix(window_h(bottom) + 0.8, top, t), s


def quarter_band(side, outline):
  inside = trace(
    softened(
      [(2910, 963), (2801, 1255), (2951, 1255), (2982, 1230), (3249, 965)], [10, 12, 18, 15, 35]
    ),
    9,
  )
  samples = [(s, h) for h in range(941, 1285, 11) for s in range(2747, 3320, 11)]
  panel(
    "Quarter frit" + suffix(side),
    outline,
    [inside],
    samples,
    lambda s, h: side_point(side, False, h, s) - [side * 5.9, 0, 0],
    (side, 0.5, 0),
    QUARTER,
    "Ceramic",
    hem=(0, 0),
    cut=(0, 0),
  )


def lateral_glass(front, side):
  us = span(0, 1, 72 if front else 55)
  ts = span(0, 1, 33)
  name = ("Front drop glass" if front else "Fixed quarter") + suffix(side)
  p = np.array([[side_point(side, front, *plane(front, u, t)) for u in us] for t in ts])
  n = normalized(np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))) * side
  gauge = 4.5 if front else 4.0
  ob = plate(name, p, p - gauge * n, (side, 0.5, 0), DOORS if front else QUARTER, "Side glass")
  ob["gauge_mm"] = gauge
  if not front:
    edge = np.vstack((p[0, :-1], p[:-1, -1], p[-1, :0:-1], p[:0:-1, 0]))
    quarter_band(side, edge[:, [2, 1]])


def assemble():
  finish("Heater", (0.238, 0.088, 0.035), 0.51, 0.36)
  finish("Ceramic", (0.008, 0.0078, 0.009), 0, 0.416)
  dielectric("Laminated", (0.971, 0.989, 0.982), 0.026, 1.516)
  dielectric("Side glass", (0.901, 0.938, 0.941), 0.029, 1.521)
  dielectric("Rear glass", (0.912, 0.944, 0.947), 0.03, 1.521)
  for front in (True, False):
    laminated(front)
    for side in SIDES:
      lateral_glass(front, side)
  defroster()
