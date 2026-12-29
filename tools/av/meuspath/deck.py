"""A carbon deck lip above the hot-air screen and a separate air inlet in front."""

from math import pi, sin

from kit import mount

from .canopy import arc
from .form import boxpath, centre, ease, molded, outer, run, seam, skin
from .grille import screen
from .quarters import crown, edge
from .tail import end

W = 555
HALF = edge(1, 1960, 775)[0]


def brow(x):
  return end(x * 866 / HALF, 775)


def flap(x, t):
  p = brow(x)
  f = x / W
  h = 108 - 25 * f * f
  return x, 775 + h * t, p[2] + t * (19 + 4 * t) - 7 * sin(pi * t)


def ridge(x, t):
  # Continue the two raised shoulders into the fixed wicker on the deck.
  a = arc(1960, x / W)
  b = flap(x, 1)
  u, v, w = outer(a, b, t)
  return u, v + 5 * sin(t * pi), w


def shelf(parent, m):
  for s, k in ((-1, 'L'), (1, 'R')):

    def side(t, f, s=s):
      a = crown(s, 1960, f)
      b = brow(a[0])
      u, v, z = outer(a, b, t)
      return (
        u,
        v
        + (flap(s * 555, t)[1] - 775) * t * f**8
        + (ridge(s * 555, t)[1] - v - (flap(s * 555, t)[1] - 775) * t) * f**4,
        z + (ridge(s * 555, t)[2] - z) * f**5,
      )

    skin(
      'EngineCorner' + k,
      [[side(t, f) for f in run(0.001, 1, 25)] for t in run(0, 1, 31)],
      m['coat'],
      parent,
      s < 0,
    )

    def corner(t, f, s=s, side=side):
      high = side(1, f)
      low = brow(high[0])
      x, y, z = outer(low, high, t)
      return x, y, z + f**6 * (flap(s * W, t)[2] - outer(flap(s * W, 0), flap(s * W, 1), t)[2])

    skin(
      'Gusset' + k,
      [[corner(t, f) for f in run(0.15, 1, 42)] for t in run(0, 1, 15)],
      m['coat'],
      parent,
      s > 0,
    )
    seam('WingGasket' + k, [ridge(s * W, t) for t in run(0, 1, 27)], 3.1, m['gasket'], parent)
    seam('EngineSplit' + k, [brow(s * x) for x in run(W, HALF, 23)], 2.2, m['gasket'], parent)
  skin(
    'EngineTop',
    [[ridge(x, t) for x in run(-W, W, 52)] for t in run(0, 1, 27)],
    m['coat'],
    parent,
    True,
  )

  def size(x):
    return 0.617 * ease(441, 358, abs(x)) + 0.001

  def back(u, v, d):
    a = 422 * u
    x, y, z = flap(a, (0.63 - 0.075 * u**4) * (0.5 + 0.5 * v))
    return x, y, z - 15 - d

  # Cut out the grille. The curved bottom ends above the main rear panel.
  xs = run(-W, W, 114)
  skin(
    'Bar', [[flap(x, t + (1 - t) * size(x)) for x in xs] for t in run(0, 1, 14)], m['coat'], parent
  )
  skin(
    'DeckLip',
    [
      [flap(x, size(x)) for x in xs],
      [(x, y - 1, z - 3) for x, y, z in [flap(u, size(u)) for u in xs]],
      [(x, y - 4, z - 22) for x, y, z in [flap(u, size(u)) for u in xs]],
    ],
    m['dry'],
    parent,
  )
  screen('RearSlot', parent, back, m['wire'], m['throat'], 422, 32, 9, 1.38, True)
  skin(
    'EngineBlackout',
    [
      [outer(brow(x), flap(x, 0.75), t)[:2] + (flap(x, t)[2] - 38,) for x in xs]
      for t in run(0, 1, 8)
    ],
    m['throat'],
    parent,
  )
  seam('Guillotine', [brow(x) for x in xs], 4.7, m['gasket'], parent)
  rows = []
  for x in xs:
    tx, ty, tz = flap(x, 1)
    ht = 27 + 14 * ease(0.38, 0.51, abs(x) / W)
    rows.append(
      [
        (tx, ty + y, tz + z)
        for y, z in (
          (-11, -23),
          (-9, 2),
          (-5, 5),
          (ht - 4, 11),
          (ht, 9),
          (ht - 1, 2),
          (5, -9),
          (-6, -33),
        )
      ]
    )
  molded('Wicker', rows, m['weave'], parent)


def scoop(parent, m):
  for s, k in ((-1, 'L'), (1, 'R')):
    seam('DeckGap' + k, [arc(z, s, 1) for z in run(1563, 1960, 36)], 2.4, m['gasket'], parent)
    skin(
      'DeckRail' + k,
      [[arc(z, s * u) for u in run(0.719, 1, 23)] for z in run(1563, 1960, 42)],
      m['coat'],
      parent,
      s > 0,
    )
    skin(
      'DeckFold' + k,
      [
        [arc(1563 + (1 - u) * 212 * t, s * u, 2) for u in run(0.719, 0.999, 26)]
        for t in run(0, 1, 9)
      ],
      m['weave'],
      parent,
      s > 0,
    )
    sections = []
    for z in run(1563, 1960, 49):
      f = ease(1563, 1822, z) * ease(1960, 1849, z)
      sections.append(
        [
          arc(z, s * x, y * (0.1 + 0.9 * f))
          for x, y in (
            (0.549, -31),
            (0.567, 3),
            (0.633, 71),
            (0.648, 77),
            (0.672, 78),
            (0.704, 49),
            (0.726, 12),
            (0.731, -16),
          )
        ]
      )
    molded('Ram' + k, sections, m['weave'], parent)
  skin(
    'Ledge',
    [[arc(z, u) for u in run(-0.725, 0.725, 55)] for z in run(1563, 1685, 18)],
    m['weave'],
    parent,
    True,
  )

  def ramp(u, v, d):
    z = 1682 + (v + 1) * 139
    return arc(z, u * 0.664, -7 - d - 16 * sin((v + 1) * pi / 2))

  screen('Engine', parent, ramp, m['rim'], m['throat'], 336, 146, 9, 1.27)
  for z in (1685, 1959):
    skin(
      'VentWall' + str(z),
      [[arc(z, u, h) for u in run(-0.72, 0.72, 50)] for h in (0, -41)],
      m['dry'],
      parent,
      z > 1700,
    )
  # Narrow third stop inset facing rearward in the upper transverse bar.
  for key, half, h, d, z, mat in [
    ('DecelBase', 197, 18, 13, 1705, 'gloss'),
    ('UpperLamp', 183, 9, 3, 1719, 'stop'),
  ]:
    centre(
      molded(
        key,
        [
          [arc(z + p, u, 14 + v) for p, v in boxpath(0, 0, d, h, 2.5)]
          for u in run(-half / 498, half / 498, 38)
        ],
        m[mat],
        parent,
      )
    )
  molded(
    'DecelFrame',
    [[arc(z, u, y) for y, z in boxpath(0, 1695, 15, 18, 6)] for u in run(-0.395, 0.395, 32)],
    m['dry'],
    parent,
  )
  for j in range(-2, 3):
    seam(
      'VentBrace' + str(j), [ramp(j * 0.433, v, 3) for v in run(-1, 1, 33)], 4.3, m['fast'], parent
    )


def lid(waist, m):
  parent = mount('EngineLid', parent=waist)
  shelf(parent, m)
  scoop(parent, m)
