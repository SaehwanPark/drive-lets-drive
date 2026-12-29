"""Door cuts follow a migrating shoulder crease. z is measured from the game datum."""

from math import sqrt

from kit import mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .cell import lining
from .panels import sideskin
from .surface import edge, panel, sides


def hinges(cabin, offset):
  result = {}
  for s, k in sides():
    pivot = xyz((s * 822, 567, -694))
    hinge = mount('DoorHinge' + k, tuple(t + v for t, v in zip(offset, pivot)), cabin)
    result[k] = mount('MovingSkin' + k, tuple(-v for v in pivot), hinge)
  return result


def doorskin(s, k, fixed, door, m):
  # Each row shares its four end points across the front and rear cuts.
  pieces = [[], [], []]
  aft = []
  fore = []
  bottom = []
  for y in [
    133,
    155,
    187,
    204,
    211,
    217,
    222,
    227,
    235,
    246,
    269,
    302,
    348,
    406,
    449,
    485,
    510,
    531,
    544,
  ]:
    a, b = curve(
      [
        (133, -641, 285),
        (222, -641, 285),
        (227, -628, 303),
        (246, -612, 334),
        (302, -606, 367),
        (449, -612, 405),
        (545, -623, 427),
      ],
      y,
    )
    bounds = [-728, a, b, 462]
    for i in range(3):
      row = [sideskin(s, y, z) for z in run(bounds[i], bounds[i + 1], (6, 47, 5)[i])]
      if i == 1:
        if y >= 222:
          fore.append(row[0])
          aft.append(row[-1])
        if y == 222:
          bottom = row
      pieces[i].append(row)
  for i, rows in enumerate(pieces):
    parent = door if i == 1 else fixed
    if i == 1:
      skin('Kick' + k, rows[:7], m['coat'], fixed, flip=s > 0)
      rows = rows[6:]
    skin('DoorHalf' + str(i) + k, rows, m['coat'], parent, flip=s > 0)
    cap = []
    for u in run(0, 1, 24):
      a, b = curve(
        [(0, -623, 427), (0.27, -631, 439), (0.53, -644, 448), (0.8, -666, 453), (1, -674, 453)], u
      )
      ends = [-743, a, b, 462]
      cap.append([panel(s, u, z) for z in run(ends[i], ends[i + 1], (6, 47, 5)[i])])
      if i == 1:
        fore.append(cap[-1][0])
        aft.append(cap[-1][-1])
    skin('DoorBelt' + str(i) + k, [rows[-1], *cap], m['coat'], parent, flip=s > 0)
  # Close the return from the narrow rear panel to the forward lip of the arch.
  patch = []
  for y in (
    133,
    155,
    187,
    204,
    211,
    217,
    222,
    227,
    235,
    246,
    269,
    302,
    348,
    366,
    397,
    426,
    449,
    468,
    485,
    497,
    510,
    522,
    531,
    544,
    555,
    566,
  ):
    tip = 1247 - sqrt(410**2 - max(0, y - 357) ** 2)
    row = []
    for t in run(0, 1, 28):
      z = 462 + t * (tip - 462)
      x, h, _ = sideskin(s, y, z)
      x += (s * edge(z)[0] - x) * 0.85 * t**5
      if y == 566:
        x, y0 = edge(z)
        x, h = x * s, y0
      row.append((x, h, z))
    patch.append(row)
  skin('HaunchReturn' + k, patch, m['coat'], fixed, flip=s > 0)
  lip = [row[-1] for row in patch]
  skin(
    'InnerRearLip' + k,
    [lip, [(x - 6 * s, y, z - 3) for x, y, z in lip], [(x - 63 * s, y, z - 9) for x, y, z in lip]],
    m['lining'],
    fixed,
    flip=s > 0,
  )
  path = list(reversed(fore)) + bottom[1:-1] + aft
  seam('ShutLine' + k, path, 2.85, m['gasket'], door)
  skin(
    'DoorHem' + k, [path, [(x - s * 21, y, z) for x, y, z in path]], m['floor'], door, flip=s < 0
  )
  lining(s, k, path, door, m)
  handle(s, k, door, m)


def handle(s, k, door, m):
  def plunger(u, z, d):
    x, y, z = panel(s, u, z)
    return x + s * d, y + d * 0.16, z

  mount('PullPoint' + k, xyz(plunger(0.258, 284.5, 17)), door)
  grip = []
  for z in run(196, 373, 24):
    t = (z - 284.5) / 88.5
    h = 0.79 * (1 - 0.78 * abs(t) ** 4) ** 0.7
    grip.append(
      [
        plunger(0.258 + a * h, z, b * (1 - 0.63 * abs(t) ** 4))
        for a, b in (
          (-0.062, -1),
          (-0.059, 9),
          (-0.03, 14),
          (0.012, 12),
          (0.033, 6),
          (0.036, 0),
          (0.014, -4),
        )
      ]
    )
  molded('Handle' + k, grip, m['coat'], door)
  housing = []
  for z in run(188, 381, 26):
    b = max(0.01, 1 - ((z - 284.5) / 96.5) ** 2) ** 0.45
    housing.append(
      [
        plunger(0.257 + b * a, z, d)
        for a, d in ((-0.073, -4), (-0.072, 3), (-0.052, 4), (0.044, 3), (0.087, 1), (0.083, -7))
      ]
    )
  molded('Pocket' + k, housing, m['gloss'], door)
