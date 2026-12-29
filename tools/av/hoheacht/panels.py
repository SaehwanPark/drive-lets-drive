"""Pressings around the four arches, front wheel breathers and rear brake scoops."""

from math import cos, sin, tau

from kit import mount
from meuspath.form import curve, molded, outer, run, seam, skin

from .surface import band, edge, panel, sides, station, surround


def vents(s, j, p, m):
  cheek = mount('Extractor' + j, parent=p)
  band('FenderLeading' + j, s, -2115, -2030, 9, m['coat'], p, width=20)
  aperture = surround(
    'LampApron' + j,
    s,
    -2030,
    -1500,
    ((0.95, 0.98), lambda x, y: (0.555 + 0.347 * x - 0.025 * y, -1767 + 214 * y + 19 * x)),
    m['coat'],
    p,
  )

  def slot(x, y):
    return (0.465 + 0.406 * x, -1298 + 132 * y + 19 * x + 50 * (1 - x * x))

  path = surround('LouvreCutout' + j, s, -1500, -1071, ((0.44, 0.465), slot), m['coat'], cheek)
  # Link the two blades to the rear edge of the slot. The airflow passes
  # over a recessed throat with visible ribs instead of a painted decal.
  under = [(x - s * 8, y - 7, z) for x, y, z in path]
  inner = [
    (s * 775 + 0.84 * (x - s * 775), y - 10 - 0.15 * max(0, 911 - abs(x)), z + 3)
    for x, y, z in under
  ]
  skin('LouvreReturn' + j, [path, under, inner], m['cf'], cheek, wrap=True, flip=s < 0)
  molded('LouvreFloor' + j, [inner, [(x, y - 2, z) for x, y, z in inner]], m['deep'], cheek)
  for k in range(2):
    rings = []
    for q in run(-0.958, 0.958, 26):
      h = 1 - abs(q) ** 5.35
      span = (1 - abs(q) ** (2 / 0.44)) ** (0.465 / 2)
      u, z = slot(q, (-0.97 if k == 0 else -0.06) * span)
      row = []
      for v, lift in (
        (0, -4),
        (0, 3),
        (6, 10),
        (23, 21),
        (78, 36),
        (89, 36),
        (89, 30),
        (72, 30),
        (23, 15),
        (9, 4),
        (7, -7),
      ):
        x, y, w = panel(s, u, z + v * h)
        row.append((x + s * (1 - u) * lift * h * 0.72, y + h * lift * (0.48 + 0.75 * u), w))
      rings.append(row)
    molded('Louvre' + j + str(k), rings, m['lip'], cheek)
  for i in range(5):
    u = 0.135 + 0.049 * i
    ends = []
    for z in (-1242, -1144):
      x, y, _ = panel(s, u, z)
      ends.append((x - s * 6, y - 3, z))
    seam('Gills' + j + str(i), ends, 2.6, m['gun'], cheek)
  if s == 1:
    cap = surround(
      'FuelApron',
      s,
      -1071,
      -743,
      ((1, 1), lambda x, y: (0.462 + 0.208 * x - 0.063 * y, -913 + 95 * y)),
      m['coat'],
      p,
    )
    seam('FuelGap', cap + [cap[0]], 2.2, m['gasket'], p)
    rails = []
    for scale in (0.04, 0.25, 0.47, 0.72, 0.92, 0.957):
      rails.append(
        [
          panel(s, 0.462 + scale * (0.208 * cos(t) - 0.063 * sin(t)), -913 + scale * 95 * sin(t))
          for t in [(-0.25 + i / 40) * tau for i in range(40)]
        ]
      )
    skin('FuelFlap', list(reversed(rails)), m['coat'], p, wrap=True)
    molded('FuelCentre', [rails[0], [(x - 1, y - 2, z) for x, y, z in rails[0]]], m['coat'], p)
  else:
    band('FenderRear' + j, s, -1071, -743, 24, m['coat'], p, width=20)
  return aperture


def intake(s, j, p, m):
  def sample(x, y):
    return (0.309 + 0.26 * x, 685 + 87 * x + 110 * y * (0.75 + 0.24 * x))

  lip = surround('BrakeInlet' + j, s, 462, 887, ((0.671, 0.597), sample), m['coat'], p)
  axis = panel(s, 0.309, 685)
  lip2 = [outer(p0, axis, 0.055) for p0 in lip]
  radiused = [(x - 6 * s, y - 3, z - 4) for x, y, z in lip2]
  wall = [(x - s * (47 + 0.12 * (y - 560)), y - 8, z + 12) for x, y, z in radiused]
  back = [(x - s * 49, y - 9, z + 16) for x, y, z in wall]
  skin('RolledInlet' + j, [lip, lip2, radiused], m['lip'], p, wrap=True, flip=s < 0)
  skin('InletPassage' + j, [radiused, wall, back], m['floor'], p, wrap=True, flip=s < 0)
  molded('InletMesh' + j, [back, [(x - s * 5, y, z) for x, y, z in back]], m['deep'], p)
  for i in range(7):
    a = i / 7
    seam(
      'Fins' + j + str(i),
      [
        (s * (806 - 45 * a), 640 + 221 * a, 619 + 140 * a),
        (s * (806 - 45 * a), 640 + 221 * a, 676 + 137 * a),
      ],
      2,
      m['gun'],
      p,
    )


def sideskin(s, y, z):
  x0 = edge(z)[0]
  v = (556 - y) / 434
  crease = curve(
    [(119, -73), (180, -51), (225, -38), (291, -29), (398, -15), (523, -3), (556, 0)], y
  )[0]
  tuck = curve([(-811, 0), (-693, 22), (-572, 9), (-372, 0), (429, 0), (653, -5), (861, 0)], z)[0]
  return (s * (x0 + crease - tuck * (1 - v * 0.36)), y, z)


def stamp(s, j, p, m):
  intake(s, j, p, m)
  band('RearFender' + j, s, 887, 1832, 49, m['coat'], p, width=20)
  for i, coords in enumerate(((-1740, -1637),)):
    first, last = coords
    rows = []
    for z in run(first, last, 12):
      x, y = edge(z)
      rows.append([(s * (x - q), h, z) for q, h in ((37, 131), (6, 230), (2, 350), (0, y))])
    skin('ArchLeg' + j + str(i), rows, m['coat'], p, flip=s < 0)
  sill = []
  for z in run(-811, 858, 32):
    v = abs(z / 858) ** 10
    x = abs(sideskin(s, 150, z)[0])
    sill.append(
      [
        (s * u, y, z)
        for u, y in (
          (562, 113),
          (825, 109),
          (915 + 19 * v, 108),
          (920 + 18 * v, 119),
          (875 + 25 * v, 128),
          (x + 17, 139),
          (x + 6, 162),
          (x, 174),
          (624, 164),
        )
      ]
    )
  molded('SideBlade' + j, sill, m['cf'], p)
  for i, front in enumerate((True, False)):
    r = 418 if front else 410
    center = -1210 if front else 1247
    zs = station(center - r + 49, center + r - 49, 64)
    lip = [(s * edge(z)[0], edge(z)[1], z) for z in zs]
    skin(
      'ArchReturn' + j + str(i),
      [
        lip,
        [(x - 5 * s, y - 2, z) for x, y, z in lip],
        [(x - 14 * s, y - 1, z) for x, y, z in lip],
      ],
      m['lining'],
      p,
      flip=s < 0,
    )
    coords = [
      (center - r - 12, 119),
      (center - r - 12, 356),
      *[(center + (r + 11) * cos(a), 360 + (r + 11) * sin(a)) for a in run(3.04, 0.097, 39)],
      (center + r + 12, 356),
      (center + r + 12, 119),
    ]
    sections = []
    for z, y in coords:
      # Follow the full steering envelope back to the damper wall. Roll
      # the leading vertical edge into the nose screen and rocker. Leave
      # the exit of the brake duct recessed behind its freestanding vane.
      apron = 371 if front else 449
      x = edge(z)[0]
      outside = x - 38
      if z < center and y < 546:
        outside = 912 if front else x - 28
      elif z > center and y < 546:
        outside = 824 if front else 845
      sections.append([(s * xx, y, z) for xx in (apron, 653, outside)])
    skin('ArcLiner' + j + str(i), sections, m['lining'], p, flip=s < 0)
    # Return the narrow rolled lip all the way to the liner, without a
    # slit to the sky when sighting across the shoulder of the tyre.
    rim = []
    for x, y, z in lip:
      d = z - center
      height = 360 + ((r + 11) ** 2 - d * d) ** 0.5
      rim.append([(x - s * 14, y - 1, z), (x - s * 46, height - 2, z), (x - s * 57, height + 2, z)])
    skin('ArchFold' + j + str(i), rim, m['lining'], p, flip=s > 0)


def pressings(p, m):
  apertures = {}
  for s, j in sides():
    apertures[j] = vents(s, j, p, m)
    stamp(s, j, p, m)
  return apertures
