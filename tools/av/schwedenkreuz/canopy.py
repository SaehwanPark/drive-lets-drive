"""A swept single wiperless screen, narrow door sliders and a silver roof rail."""

from math import cos, sin, tau

from flugplatz.form import pair, print_on
from kit import material, mount
from meuspath.form import boxpath, curve, ease, outer, run, seam, skin, tint

# z at the upper rail, width, centre height, transverse curvature (mm at x=300)
ROOF = [
  (-534, 1, 975, 62),
  (-527, 89, 976.8, 62),
  (-501, 182, 981, 64),
  (-458, 248, 986, 67),
  (-388, 281, 989, 66),
  (-317, 303, 994, 65),
  (-168, 313, 999.5, 68),
  (62, 305, 1002.61523185, 79),
  (168, 293, 993, 106),
  (309, 264, 965, 157),
  (421, 214, 931, 204),
  (498, 163, 901, 258),
]

# Circumferential stations: sill x, y, z, upper rail z, extra side bow,
# and forward bow. The corner with the front leg of the door is at u=1.
LOOP = [
  (0, 0, 639, -1187, -534, 0, 121),
  (0.135, 110, 638, -1170, -527, 10, 118),
  (0.29, 229, 636, -1129, -501, 15, 106),
  (0.49, 325, 636, -1058, -458, 24, 87),
  (0.67, 387, 620, -975, -388, 27, 61),
  (0.83, 421, 606, -894, -317, 31, 41),
  (1, 447, 588, -809, -223, 36, 21),
  (1.25, 464, 555, -629, -110, 42, 6),
  (1.5, 467, 559, -462, 17, 43, 0),
  (1.75, 463, 579, -286, 130, 46, -3),
  (2, 455, 604, -104, 246, 49, -5),
  (2.22, 438, 631, 80, 330, 53, -4),
  (2.42, 422, 652, 237, 407, 62, 5),
  (2.6, 403, 664, 381, 468, 75, 22),
  (2.72, 379, 671, 498, 498, 82, 0),
]


def roof(s, z, t, depth=0):
  w, y, slope = curve(ROOF, z)
  return s * w * t, y - (w * t / 300) ** 2 * slope + depth, z


def screen(s, u, v, offset=0):
  x, y, z, z1, bow, forward = curve(LOOP, u)
  x1, y1, _ = roof(1, z1, 1)
  x1 *= min(1, u * 110)
  a = 4 * v * (1 - v)
  mix = ease(0.05, 1.26, u)
  x0, y0, z0 = outer((x, y, z), (x1, y1, z1), v)
  return (
    s * (x0 + a * bow + offset * mix),
    y0 + a * (28 + 16 * (1 - mix)) + offset * 0.47 * v,
    z0 - forward * a - offset * (1 - mix),
  )


def glass(s, k, par, m):
  # Only the outside faces of the transparent panes are rendered. Interior
  # reveals, latch, mechanism and rubber weatherstrips are separate solids.
  spans = [
    (0, 0.926, 0.035, 0.854, 'Bubble', 'screen'),
    (0.926, 1.046, 0, 1, 'AFrame', 'carbon'),
    (1.046, 2.212, 0.066, 0.851, 'DoorGlass', 'slide'),
    (2.212, 2.289, 0, 1, 'Hoop', 'gloss'),
    (2.289, 2.612, 0.068, 0.783, 'Quarter', 'quarter'),
    (2.612, 2.72, 0, 1, 'QuarterEdge', 'tray'),
  ]
  for a, b, v, w, name, mat in spans:
    steps = max(3, round((b - a) * 34))
    us = run(a, b, steps)

    def layer(key, material, h, t, n, name=name, us=us):
      skin(
        name + key + k,
        [[screen(s, u, f) for u in us] for f in run(h, t, n)],
        m[material],
        par,
        flip=s > 0,
      )

    layer('', mat, v, w, 16)
    if mat in ('screen', 'slide', 'quarter'):
      layer('Bottom', 'gloss', 0, v, 3)
      layer('Header', 'mask', w, 1, 5)
      continue
    skin(
      name + 'Lining' + k,
      [[screen(s, u, f, -11) for u in us] for f in run(0, 1, 17)],
      m['well'],
      par,
      both=True,
    )
    for j, u in enumerate((a, b)):
      skin(
        name + 'Depth' + k + str(j),
        [[screen(s, u, f, o) for o in (0, -5, -11)] for f in run(0, 1, 22)],
        m['seal'],
        par,
        both=True,
      )
      seam(
        name + 'Sealer' + k + str(j),
        [screen(s, u, f, 1) for f in run(0, 1, 18)],
        2.1,
        m['gasket'],
        par,
      )
  # Dark windshield surround and the lower rubber moulding.
  for j, v in enumerate((0, 1)):
    seam(
      'LipSeal' + k + str(j),
      [screen(s, u, v, 0.4) for u in run(0, 2.72, 82)],
      3.1,
      m['gasket'],
      par,
    )
  # Silvered edge inside the door roof. Keep the contour taut over the
  # window, taper at the rear where the glazing becomes opaque.
  skin(
    'BrightBrow' + k,
    [[screen(s, u, v, 2.12) for u in run(1.05, 2.47, 49)] for v in run(0.865, 0.996, 5)],
    m['silver'],
    par,
    flip=s > 0,
  )
  seam(
    'BrowJoint' + k, [screen(s, 1.967, v, 3.13) for v in run(0.864, 1, 7)], 1.17, m['dark'], par, 6
  )
  print_on(
    'DoorSeries' + k,
    'PROTOTYPE',
    lambda a, b: screen(s, 1.475 - s * a / 580, 0.925 + b / 344, 4.6),
    17,
    m['ink'],
    par,
    0.149,
    0.132,
    1.021,
  )
  # Lock pins follow the vertical arcs of the door. Don't put a centre
  # mullion in the driver's sight line.
  for i, u in enumerate((1.13, 1.83, 2.441)):
    for j, v in enumerate((0.035, 0.953)):
      a = screen(s, u, v, 2.5)
      seam(f'DzusDoor{k}{i}_{j}', [a, screen(s, u, v, 5.6)], 4.1, m['dark'], par, 9)
  for j, v in enumerate((0.044, 0.816)):
    seam(
      'Track' + k + str(j),
      [screen(s, u, v, 0.25) for u in run(1.153, 2.151, 35)],
      2,
      m['dark'],
      par,
    )

  # The small sliding window follows the compound curve of the fixed pane.
  def slide(y, z, o):
    return screen(s, 1.521 + z / 647 + 0.052 * y / 196, 0.474 + y / 382, o)

  for j, (radius, mat) in enumerate(((6.2, 'tray'), (2.41, 'lip'))):
    pts = [slide(h, z, 6 + j * 5) for z, h in boxpath(0, 0, 159, 66, 35, 24, 10)]
    seam('Slider' + k + str(j), [*pts, pts[0]], radius, m[mat], par)
  skin(
    'SlidingPane' + k,
    [[slide(h, z, 5) for z in run(-140, 140, 16)] for h in run(-63, 63, 11)],
    m['quarter'],
    par,
    flip=s > 0,
  )
  for i, (u, v) in enumerate(((1.828, 0.289), (2.423, 0.477))):
    seam('LatchBezel' + k + str(i), [screen(s, u, v, a) for a in (0, 8)], 19, m['tray'], par, 25)
    pts = [screen(s, u + 0.02 * cos(t), v + 0.042 * sin(t), 12) for t in run(0, tau, 30)]
    seam('EmergencyRing' + k + str(i), pts, 3.76, m['flame'], par, 8)


def flange(s, k, par, m):
  # Fair the lower edge of the clear panel into the nose, then run the
  # cutline below the window over to the rear shoulder.
  rows = []
  for u in run(0, 2.72, 101):
    p = screen(s, u, 0)
    _, _, z = p
    x1 = curve(
      [
        (0, 0),
        (0.13, 144),
        (0.29, 281),
        (0.49, 408),
        (0.67, 442),
        (0.83, 456),
        (1, 474),
        (1.43, 488),
        (2, 492),
        (2.72, 548),
      ],
      u,
    )[0]
    y1 = curve(
      [
        (0, 615),
        (0.29, 607),
        (0.49, 584),
        (0.83, 524),
        (1, 502),
        (1.43, 489),
        (2, 526),
        (2.72, 471),
      ],
      u,
    )[0]
    q = (s * x1, y1, z - 108 * (1 - ease(0.43, 1, u)))
    rows.append([p, outer(p, q, 0.12), outer(p, q, 0.46), outer(p, q, 0.86), q])
  skin('WaistFlange' + k, rows, m['coat'], par, flip=s > 0)
  for i, u in enumerate((1.03, 2.343)):
    seam(
      'DoorJoint' + k + str(i),
      [rows[round(101 * u / 2.72)][j] for j in range(5)],
      1.62,
      m['tray'],
      par,
    )
  # Return into the door aperture, visible around the screen from inside.
  skin(
    'SillFlock' + k,
    [
      [screen(s, u, 0), screen(s, u, -0.086, -21), screen(s, u, -0.16, -24)]
      for u in run(0, 2.72, 88)
    ],
    m['well'],
    par,
    both=True,
  )


def canopy(front, m):
  m.update(
    screen=tint(material('Shield', 0x294354, 0.1, 0.43), 0.292),
    slide=tint(material('Polycarbonate', 0x1B303C, 0.125, 0.419), 0.416),
    quarter=tint(material('Film', 0x142533, 0.102, 0.334), 0.433),
    mask=material('ScreenMask', 0x101623, 0.152, 0.377),
    silver=material('SilverEdge', 0xA9B3BF, 0.147, 0.634),
  )
  # A solid brow also hides the reverse of the small outside lettering.
  m['mask'].use_backface_culling = False
  par = mount('Greenhouse', parent=front)
  zs = sorted(set(run(-534, 498, 81) + [r[0] for r in ROOF]))
  skin(
    'RoofMould', [[roof(1, z, t) for t in run(-1, 1, 38)] for z in zs], m['coat'], par, flip=True
  )
  skin('LinedCrown', [[roof(1, z, t, -12.8) for t in run(-1, 1, 24)] for z in zs], m['well'], par)
  for s, k in pair():
    glass(s, k, par, m)
    flange(s, k, par, m)
    skin('Cant' + k, [[roof(s, z, 1, o) for o in (-15, 0)] for z in zs], m['seal'], par, both=True)
    seam(
      'DoorCrown' + k,
      [roof(s, z, 0.72 + ease(150, 341, z) * 0.28, 0.75) for z in run(-338, 342, 41)],
      1.9,
      m['dark'],
      par,
    )
  print_on(
    'SolarStrip',
    'PROTO',
    lambda u, v: screen(-1 if u > 0 else 1, abs(u) / 577, 0.918 + v / 441, 3.7),
    34,
    m['ice'],
    par,
    0.13,
    0.138,
    1.677,
  )
