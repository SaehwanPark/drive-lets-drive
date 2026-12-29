"""Anonymous track driver. S2184 provides the helmet and harness fit only."""

from math import cos, pi, sin

from kit import block, lathe, material, mount

from .form import boxpath, curve, ease, molded, run, seam, skin, xyz

# Height, half-width, chin / brow extension, back of shell.
PROFILE = (
  (-144, 76, -79, 88),
  (-132, 96, -105, 113),
  (-103, 117, -129, 135),
  (-72, 124, -122, 140),
  (-21, 126, -104, 144),
  (17, 124, -96, 146),
  (43, 122, -101, 143),
  (68, 115, -91, 134),
  (98, 96, -67, 112),
  (121, 65, -37, 87),
  (133, 33, -3, 54),
  (136, 9, 16, 36),
)


def shell(h, t, offset=0):
  w, a, b = curve(PROFILE, h)
  return (w + offset) * sin(t), h, (b + a) * 0.5 - ((b - a) * 0.5 + offset) * cos(t)


def helmet(hip, m):
  p = mount('Helmet', (0, 1.045, 0.258), hip)
  m['porcelain'] = material('HelmetWhite', 0xE9E9E4, 0.205, 0.32)
  m['visor'] = material('SmokedVisor', 0x182537, 0.081, 0.592)
  m['sash'] = material('Band', 0xFFA90F, 0.316, 0.264)
  m['seam'] = material('CarbonSeal', 0x292A32, 0.472, 0.127)
  molded(
    'HelmetShell',
    [[shell(h, t) for t in run(0, 2 * pi, 68)[:-1]] for h in run(-144, 136, 63)],
    m['porcelain'],
    p,
  )

  # A neutral tinted visor avoids using anyone's face or livery.
  def glass(t, b, a):
    d = abs(t / 1.44)
    h = (-44 + 27 * d**3) * (1 - b) + (47 - 34 * d**4) * b
    return shell(h, t, a + 13 * (1 - d * d))

  def ribbon(name, base, top, mat, depth):
    rows = [[glass(t, b, depth) for t in run(-1.44, 1.44, 49)] for b in run(base, top, 11)]
    skin(name, rows, mat, p, True)

  ribbon('SealBand', -0.07, 1.05, m['seam'], 2)
  ribbon('FaceShield', 0, 1, m['visor'], 3.5)
  ribbon('BrowIndex', 0.91, 1, m['sash'], 4)
  for j, b in enumerate((0, 1)):
    seam('LensRoll' + str(j), [glass(t, b, 3.5) for t in run(-1.44, 1.44, 53)], 2.4, m['gasket'], p)
  for i, (y, a, key) in enumerate(
    ((-136, 5, 'seam'), (-86, 10, 'sash'), (-72, 4, 'piping'), (69, 6, 'sash'))
  ):
    rows = [
      [shell(h + 13 * sin(t) ** 2, t, 1.34) for t in run(0, 2 * pi, 73)[:-1]]
      for h in run(y, y + a, 5)
    ]
    skin('Circumference' + str(i), rows, m[key], p, True, True)
  for s, k in ((-1, 'L'), (1, 'R')):
    for key, r, mat, x in (
      ('Boss', 22, 'trim', 125),
      ('Screw', 14, 'forged', 131),
      ('Pin', 6, 'fast', 134),
    ):
      lathe(
        'Shield' + key + k,
        [
          (s * u * 0.001, v * 0.001) for u, v in ((-8, 0.1), (-7, r), (-1, r), (1, r - 1), (1, 0.2))
        ],
        m[mat],
        p,
        0,
        xyz((s * x, -2, 7)),
        steps=20,
      )
    for j in range(3):
      a = s * (0.073 + 0.095 * j)
      seam(
        'Breath' + k + str(j), [shell(h, a, 1.4) for h in run(-119, -99, 8)], 3.7, m['gasket'], p
      )
  seam(
    'Lead',
    [(116, -73, 71), (142, -113, 84), (132, -174, 78), (128, -218, 56), (155, -282, -39)],
    7,
    m['seal'],
    p,
    12,
  )


def body(hip, m):
  shape = (
    (326, 114, 130, 313),
    (384, 145, 121, 344),
    (468, 147, 123, 363),
    (542, 131, 169, 376),
    (635, 149, 166, 385),
    (734, 173, 154, 411),
    (795, 192, 169, 403),
    (839, 183, 211, 379),
    (858, 142, 252, 357),
    (881, 77, 261, 345),
  )
  rows = []
  for y in run(330, 881, 52):
    w, a, b = curve(shape, y)
    rows.append([(x, y, z) for x, z in boxpath(0, (a + b) / 2, w, (b - a) / 2, 78, 54, 7)])
  molded('Suit', rows, m['suit'], hip)
  for s in (-1, 1):
    seam(
      'Zip' + str(s),
      [(s * 9, h, curve(shape, h)[1] - 1.5) for h in run(439, 843, 50)],
      2.7,
      m['seam'],
      hip,
    )
  lathe(
    'Collar',
    [xyz((h, r)) for h, r in ((798, 40), (818, 86), (852, 104), (903, 88), (926, 74), (936, 43))],
    m['scuff'],
    hip,
    1,
    (0, 0, 0.29),
  )
  for s, k in ((-1, 'L'), (1, 'R')):
    seam(
      'NeckSupport' + k,
      [
        (s * 57, 872, 402),
        (s * 86, 865, 368),
        (s * 105, 867, 313),
        (s * 124, 851, 222),
        (s * 123, 818, 182),
        (s * 123, 742, 159),
        (s * 102, 704, 156),
      ],
      31,
      m['seat'],
      hip,
      16,
    )
    # A thigh turns downward well before the knee. A shoe sits beside
    # the brake or on the gas pedal at rest.
    leg = []
    for z in run(-251, 298, 51):
      d = ease(-124, 273, z)
      w = 70 + 3 * d - 24 * ease(-188, -251, z)
      h = 474 - 80 * d - 44 * ease(-131, -250, z)
      leg.append([(s * x, y, z) for x, y in boxpath(91 + 15 * ease(16, -222, z), h, w, 78, 63, 66)])
    molded('ThighSuit' + k, leg, m['suit'], hip)
    support = []
    for u in run(0, 1, 27):
      x = 101 + (54 if s < 0 else 17) * u
      z = -192 - (231 if s < 0 else 285) * u
      y = 451 - 206 * u
      support.append(
        [
          (s * a, b, z + (b - y) * (-0.74))
          for a, b in boxpath(x, y, 58 - 14 * u, 58 - 12 * u, 49, 49, 6)
        ]
      )
    molded('Shin' + k, support, m['suit'], hip)
    x = -172 if s < 0 else 115
    z = -424 if s < 0 else -544
    shoe = mount('Boot' + k, xyz((x, 246, z)), hip)
    shoe.rotation_euler.x = -0.47
    for key, w, t, base, mat in (('Sole', 43, 8, -40, 'gasket'), ('Upper', 42, 38, -1, 'ultra')):
      molded(
        key + 'Boot' + k,
        [
          [(a, h, b) for a, b in boxpath(0, base, w * (1 - 0.19 * ease(65, 130, h)), t, 21, 13)]
          for h in (-46, -28, 51, 102, 125)
        ],
        m[mat],
        shoe,
      )
    seam(
      'BootThread' + k,
      [(s * 41, -38, 19), (s * 38, 12, 14), (s * 38, 68, -16)],
      2.8,
      m['porcelain'],
      shoe,
    )


def harness(hip, m):
  for s, k in ((-1, 'L'), (1, 'R')):
    # These paths enter the lower shoulder slots at x=91 and y=847,
    # return over the collar, pass through adjusters and meet at the cam.
    stations = (
      (33, 477, 96, 0),
      (67, 572, 142, -0.4),
      (96, 665, 137, 0.1),
      (117, 738, 119, 0),
      (121, 791, 117, -0.32),
      (120, 838, 140, -0.7),
      (119, 875, 192, -1.3),
      (103, 905, 302, -1.57),
      (95, 896, 399, -1.94),
      (91, 849, 470, -1.79),
      (91, 847, 526, -1.71),
      (91, 796, 607, -1.97),
      (91, 792, 631, -2.16),
      (91, 777, 641, -3.14),
      (91, 759, 629, -4),
      (91, 757, 613, -4.71),
    )
    rows = []
    for x, h, z, a in stations:
      rows.append(
        [(s * (x + u), h + v * sin(a), z + v * cos(a)) for u, v in boxpath(0, 0, 31, 3.6, 3)]
      )
    molded('ShoulderBelt' + k, rows, m['pull'], hip)
    for i in (5, 15):
      seam('Selvedge' + k + str(i), [r[i] for r in rows], 1.5, m['lacquer'], hip, 5)
    strap = mount('AdjusterBelt' + k, xyz((s * 108, 709, 120)), hip)
    strap.rotation_euler.z = 0.21 * s
    block('Slider' + k, (0, 0, 0), (0.079, 0.068, 0.014), m['seal'], strap, 0.005)
    block('StitchPatch' + k, (0, -0.007, -0.008), (0.056, 0.014, 0.004), m['sash'], strap, 0.001)
    block('Lock' + k, (0, 0.019, -0.01), (0.063, 0.012, 0.006), m['forged'], strap, 0.002)
    molded(
      'LapBelt' + k,
      [
        [(s * x, y + u, z + v) for u, v in boxpath(0, 0, 29, 3.5, 3)]
        for x, y, z in (
          (13, 474, 97),
          (81, 473, 102),
          (132, 466, 116),
          (166, 438, 178),
          (178, 386, 225),
        )
      ],
      m['pull'],
      hip,
    )
  lathe(
    'CamBuckle',
    [(0.062, 0.002), (0.071, 0.039), (0.085, 0.043), (0.114, 0.041), (0.124, 0.004)],
    m['piping'],
    hip,
    2,
    (0, 0.475, 0),
    steps=28,
  )
  block('ReleaseTurn', (0, 0.478, 0.065), (0.055, 0.024, 0.016), m['hot'], hip, 0.006)


def occupant(cabin, m, origin):
  m['suit'] = material('Nomex', 0xD6D8D8, 0.769)
  pilot = mount('Pilot', (0, -origin[1], -origin[2]), cabin)
  hip = mount('Hip', parent=pilot)
  helmet(hip, m)
  body(hip, m)
  harness(hip, m)
  return pilot
