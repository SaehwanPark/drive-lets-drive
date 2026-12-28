"""Hollow intakes, inset cooler, expanded metal and divider vanes."""

import numpy as np
from fittings import fastener
from metal import mesh, patch
from nose import COVER, LIP, duct, midport, wrap
from stations import FORE, SIDES, span, suffix

GRILLE = "22 Cooler and grilles"


def bell(path, centre, label, collection, surface, reach, through=False):
  around = np.asarray(centre)
  rows = []
  for fraction, depth in (
    (1.045, 15),
    (0.993, 5.4),
    (0.985 if through else 0.956, 12),
    (0.976 if through else 0.904, 26),
    (0.961 if through else 0.879, 40),
    (0.951 if through else 0.812, reach),
  ):
    rim = []
    for p in path:
      u, h = around + (p - around) * fraction
      x, _, s = wrap(u, h)
      rim.append((x, h, s + depth))
    rows.append(rim)
  if through:
    # No line of sight from the lip past the ends of the core at oblique angles.
    throat = rows[-1]
    for z, flare in ((210, 1.02), (242, 1.058), (299, 1.099)):
      rows.append([(x * flare, 371 + (h - 371) * flare, z) for x, h, _ in throat])
  i = len(path) // 2
  aim = (centre[0] - rows[0][i][0], centre[1] - rows[0][i][1], -36)
  patch(label, rows, aim, collection, surface, wrap=True)
  if not through:
    row = np.array(rows[-1])
    mid = np.mean(row, axis=0)
    patch(
      label + " shadow",
      [row, mid + 0.4 * (row - mid), mid + 0.001 * (row - mid)],
      FORE,
      collection,
      "Backing",
      wrap=True,
    )


def vents(sign):
  tail = suffix(sign)
  bell(duct(sign, False), (sign * 603, 370), "Side duct" + tail, COVER, "Fold", 145)
  bell(duct(sign, True), (sign * 544, 230), "Underlip duct" + tail, LIP, "Backing", 91)
  # A thin horizontal bridge catches light along only its rolled edge.
  rows = []
  for x in span(493, 710, 22):
    start = wrap(x, 371)[2]
    rows.append(
      [
        (x * sign, 371 + h, start + z)
        for h, z in [(-5, 67), (-4, 20), (-3, 15), (-2, 13), (1, 12), (3.5, 15), (5, 22), (7, 67)]
      ]
    )
  patch("Side vane" + tail, rows, FORE, COVER, roll=1, depth=3.5)
  rows = []
  for h in span(210, 250, 9):
    z = wrap(560, h)[2]
    rows.append(
      [
        ((555 + d) * sign, h, z + t)
        for d, t in [(-3, 46), (-3, 15), (-1, 12), (2, 12), (3, 18), (3, 46)]
      ]
    )
  patch("Underlip brace" + tail, rows, FORE, LIP, "Moulding")


def weave():
  # Two crossing sets of metal strips with real openings and a recessed core behind.
  vertices, faces = [], []
  slope = 0.61
  for sign in SIDES:
    for k in range(-30, 31):
      center = k * 10.2
      low = max(-348, (-94 - center) / slope)
      high = min(348, (94 - center) / slope)
      if high <= low:
        continue
      n = max(1, round((high - low) / 36))
      for j, t in enumerate(span(low, high, n)):
        x = t * sign
        h = 372 + center + t * slope
        s = 107 + (469 - h) * 0.288 + 0.00021 * x * x + sign * 0.67
        ix = len(vertices)
        for dy, dz in ((0, -1.26), (0.88, 0), (0, 1.26), (-0.88, 0)):
          vertices.append((x, h + dy, s + dz))
        if j:
          for i in range(4):
            a, b = ix + i, ix + (i + 1) % 4
            face = (a - 4, b - 4, b, a)
            faces.append(face if sign > 0 else face[::-1])
  mesh("Diamond guard", vertices, faces, GRILLE, "Moulding")


def cooler():
  bell(midport(), (0, 371), "Intercooler mouth", COVER, "Backing", 45, True)
  weave()
  patch(
    "Core shadow", [[(x, h, 298) for x in (-393, 393)] for h in (242, 497)], FORE, GRILLE, "Backing"
  )
  vertices, faces = [], []
  for y in range(269, 476, 6):
    ix = len(vertices)
    for z, h in ((251, y - 1.25), (244, y), (245, y + 1), (251, y + 1.65)):
      vertices.extend([(-377, h, z), (377, h, z)])
    for i in range(0, 6, 2):
      p = ix + i
      faces.append((p, p + 2, p + 3, p + 1))
  mesh("Heat exchanger fins", vertices, faces, GRILLE, "Fold")


def slats():
  def row(x, h):
    z = 65 + 66 * (x / 364) ** 2
    return [
      (x, h + k, z + d)
      for d, k in [(54, -10), (17, -7), (4, -5), (0, -2), (0.5, 1), (5, 3), (49, 4)]
    ]

  for n, h in enumerate([629, 665]):
    radius = 302 + 18 * n
    patch(
      "Grille blade " + str(n + 1),
      [row(x, h) for x in span(-radius, radius, 48)],
      FORE,
      GRILLE,
      "Moulding",
      roll=0.85,
      depth=4,
    )
  for x in (-247, 0, 247):
    patch(
      "Grille stay " + str(x),
      [
        [(x + dx, y, 123 + d) for dx, d in [(-3, 32), (-3, 2), (0, 0), (3, 2), (3, 32)]]
        for y in span(574, 716, 9)
      ],
      FORE,
      GRILLE,
      "Backing",
    )
  patch(
    "Radiator reveal",
    [[(x, y, 231 + 0.00035 * x * x) for x in span(-373, 373, 26)] for y in (575, 727)],
    FORE,
    GRILLE,
    "Backing",
  )


def number_plate():
  # Blank, with a separate plinth. Nothing is sampled from the reference plates.
  rows = [
    [(x, h, -0.5195 + 0.283 * (505 - h)) for x in span(-165, 165, 22)] for h in span(349, 505, 12)
  ]
  patch("Front registration plate", rows, FORE, COVER, "Fold", roll=1.96, depth=4.8)
  rows = [[(x, h, 8 + 0.284 * (505 - h)) for x in span(-169, 169, 24)] for h in span(344, 510, 14)]
  patch("Front plate mount", rows, FORE, COVER, "Moulding", roll=2.8, depth=31)
  for x in (-105, 105):
    fastener("Retainer " + str(x), (x, 483, 4.9), (0, 0.27, -1), COVER, 6.5)


def assemble():
  for sign in SIDES:
    vents(sign)
  slats()
  cooler()
  number_plate()
