"""The A pillar follows the screen. A separate arch belongs to each door."""

from math import pi, sin

from kit import block, material, mount, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .deck import crown
from .flanks import belt
from .prow import surface

# Centerline roof height and half width at the cant rail.
crown_line = stations(
  [
    (-0.212, 1.441, 0.645),
    (-0.1, 1.469, 0.649),
    (0.04, 1.494, 0.654),
    (0.24, 1.507175, 0.658),
    (0.456, 1.504, 0.656),
    (0.686, 1.483, 0.647),
    (0.875, 1.441, 0.633),
  ]
)


def top(u, t, drop=0):
  z = mix(-0.212 + 0.087 * u * u, 0.875 - 0.09 * u * u, t)
  h, width = crown_line(z)
  return width * u, h - 0.029 * u * u - 0.009 * u**6 - drop, z


def screen(u, t):
  x, y, z = blend(surface(u, 1), top(u, 0), t)
  return x * (1 + 0.013 * sin(pi * t)), y + 0.029 * sin(pi * t), z - 0.023 * sin(pi * t)


def back(u, t):
  x, y, z = blend(top(u, 1), crown(u, 1), t)
  return x * (1 + 0.014 * sin(pi * t)), y + 0.023 * sin(pi * t), z + 0.018 * sin(pi * t)


def border(part, a, b, lo, hi):
  return (
    [(part(u, lo)) for u in samples(a, b, 50)]
    + [part(b, t) for t in samples(lo, hi, 22)[1:]]
    + [part(u, hi) for u in samples(b, a, 50)[1:]]
    + [part(a, t) for t in samples(hi, lo, 22)[1:]]
  )


def roof(shell, trim, m):
  def zone(tag, parent, a, b, start, end, drop, mat, out=True):
    sheet(
      tag,
      [[top(u, t, drop) for u in samples(a, b, 46)] for t in samples(start, end, 16)],
      m[mat],
      parent,
      flip=out,
    )

  # Factory tilt/slide panel closed. The shade is drawn across its tracks.
  for label, a, b, t0, t1 in [
    ('Header', -1, 1, 0, 0.176),
    ('Tail', -1, 1, 0.78, 1),
    ('L', -1, -0.703, 0.176, 0.78),
    ('R', 0.703, 1, 0.176, 0.78),
  ]:
    zone('Roof' + label, shell, a, b, t0, t1, 0, 'coat')
    zone('Headliner' + label, trim, a, b, t0, t1, 0.022, 'pearl', False)
  zone('Slide', shell, -0.703, 0.703, 0.176, 0.78, 0, 'glass')
  zone('MeshShade', trim, -0.703, 0.703, 0.176, 0.78, 0.015, 'grain')
  zone('ShadeLining', trim, -0.703, 0.703, 0.176, 0.78, 0.018, 'pearl', False)
  rail('WeatherSeal', border(top, -0.703, 0.703, 0.176, 0.78), 0.0063, m['seal'], shell)
  rail(
    'SlideGuide',
    border(lambda u, t: top(u, t, 0.021), -0.703, 0.703, 0.176, 0.78),
    0.005,
    m['cord'],
    trim,
  )
  for name, f in [('Screen', screen), ('Backlight', back)]:

    def pane(title, x0, x1, t0, t1, mat, n=38, r=23, *, name=name, f=f):
      sheet(
        name + title,
        [[f(u, t) for u in samples(x0, x1, n)] for t in samples(t0, t1, r)],
        m[mat],
        shell,
        flip=True,
      )

    pane('Glass', -0.963, 0.963, 0.053, 0.951, 'glass' if f == screen else 'sash', 60)
    pane('FritLow', -1, 1, 0, 0.053, 'gasket', 56, 6)
    pane('FritTop', -1, 1, 0.951, 1, 'gasket', 56, 6)
    for s in [-1, 1]:
      pane('FritSide' + str(s), *sorted([s, 0.963 * s]), 0.053, 0.951, 'gasket', 6)
    rail(name + 'Seal', border(f, -0.963, 0.963, 0.053, 0.951), 0.004, m['gasket'], shell)

  def blue(u, v):
    x, y, z = screen(u, v)
    return x, y - 0.002, z + 0.002

  sheet(
    'TintBand',
    [[blue(u, t) for u in samples(-0.998, 0.998, 54)] for t in samples(0.858, 0.996, 10)],
    m['sash'],
    trim,
  )
  # Fine heating traces are visible through the backlight, below the parcel ledge.
  for n, t in enumerate(samples(0.205, 0.826, 9)):
    rail(
      'Demister' + str(n),
      [(x, y - 0.002, z - 0.002) for x, y, z in [back(u, t) for u in samples(-0.942, 0.942, 34)]],
      0.00064,
      m['dark'],
      trim,
      steps=5,
    )
  for j, s in enumerate([-1, 1]):

    def blade(u, t, height):
      x, y, z = screen(u, t)
      return x, y + height, z - height * 0.38

    for name, span, lift, r, mat in [
      ('Rubber', 0.383, 0.006, 0.0056, 'seal'),
      ('Beam', 0.347, 0.014, 0.0048, 'dark'),
    ]:
      rail(
        'Wiper' + name + str(j),
        [
          blade(0.493 * s + u, 0.091 + 0.048 * u + 0.012 * s, lift)
          for u in samples(-span, span, 26)
        ],
        r,
        m[mat],
        shell,
      )
    rail(
      'WiperArm' + str(j),
      [
        blade(0.493 * s + u, v, h)
        for u, v, h in [
          (0.239, 0.011, 0.014),
          (0.219, 0.025, 0.023),
          (0.141, 0.055, 0.026),
          (0.021, 0.092 + 0.012 * s, 0.024),
          (-0.054, 0.087 + 0.012 * s, 0.021),
        ]
      ],
      0.009,
      m['black'],
      shell,
    )


# See side-on study K8. The base rises only 85 mm between the mirror and dogleg.
arch = stations(
  [
    (-0.971, 0.963),
    (-0.919, 1.016),
    (-0.595, 1.242),
    (-0.303, 1.376),
    (-0.122, 1.422),
    (0.221, 1.45),
    (0.537, 1.448),
    (0.815, 1.42),
    (1.037, 1.357),
    (1.223, 1.249),
    (1.342, 1.136),
    (1.358, 1.081),
  ]
)


def glassline(s, z, t, inset=0):
  x, h, _ = belt(s, z)
  y = mix(h, arch(z)[0], t)
  d = y - h
  return x - s * (d * (0.226 + 0.235 * d) + inset), y, z


def post(tag, s, part, a, b, title, shell, trim, m):
  # Outer metal and headlining share the same boundary but not the same roll.
  path = []
  cloth = []
  for v in samples(0, 1, 48):
    z = mix(a, b, v)
    p = part(s, v)
    q = glassline(s, z, 1)
    curve = []
    row = []
    for t in samples(0, 1, 14):
      x, y, w = blend(p, q, t)
      bend = sin(pi * t)
      curve.append((x + s * 0.025 * bend, y + 0.009 * bend, w))
      row.append(
        (x - s * (0.029 + 0.006 * bend), y - 0.021, w + (0.012 if part == screen else -0.012))
      )
    path.append(curve)
    cloth.append(row)
  sheet(title + tag, path, m['coat'], shell, flip=s > 0)
  sheet('Liner' + title + tag, cloth, m['pearl'], trim, flip=s < 0)
  rail('Rail' + title + tag, [part(s, v) for v in samples(0, 1, 48)], 0.005, m['seal'], shell)
  for j in [0, -1]:
    sheet(
      'Fold' + title + tag + str(j),
      [[x[j], y[j]] for x, y in zip(path, cloth, strict=True)],
      m['grain'],
      trim,
      flip=(s > 0) == (j == 0),
    )


def quarter(idx, s, parent, leaf, m):
  # Vertical edge follows the door cut at the waist, inclining towards the roof.
  def panel(name, node, a, b, material, depth=0):
    def at(u, v):
      z = mix(a, b, u)
      dz = 0.05 * v * smooth((z + 0.84) / 0.78) * (1 - smooth((z - 0.36) / 0.88))
      return glassline(s, z + dz, v, depth)

    n = 43 if b - a > 0.22 else 8
    sheet(
      name + idx,
      [[at(u, v) for u in samples(0, 1, n)] for v in samples(0, 1, 21)],
      m[material],
      node,
      flip=s > 0,
    )
    if material == 'sash':
      for q in [0, 1]:
        rail(
          name + 'Weather' + idx + str(q),
          [at(q, t) for t in samples(0, 1, 23)],
          0.007,
          m['gasket'],
          node,
        )
    else:
      sheet(
        'Interior' + name + idx,
        [
          [(x - 0.038 * s, y, z) for x, y, z in [at(u, v) for u in samples(0, 1, n)]]
          for v in samples(0, 1, 16)
        ],
        m['grain'],
        node,
        flip=s < 0,
      )
    for j in [0, 1]:
      run = [at(u, j) for u in samples(0, 1, n)]
      rail(name + 'Channel' + idx + str(j), run, 0.0126, m['gasket'], node)
      rail(
        name + 'Bright' + idx + str(j),
        [(x + 0.009 * s, y + 0.003 * (2 * j - 1), z) for x, y, z in run],
        0.0091,
        m['foil'],
        node,
        steps=14,
      )

  panel('Sail', leaf, -0.971, -0.816, 'gloss')
  # Corner garnish carries the mirror stalk into the door at the foot of the pillar.
  closed(
    'SailGarnish' + idx,
    [
      [(s * (x + a * w), y, z + b * h) for a, b in oval(32, 0.526)]
      for x, y, z, w, h in [
        (0.796, 0.939, -0.856, 0.049, 0.103),
        (0.787, 0.977, -0.85, 0.044, 0.089),
        (0.777, 1.016, -0.836, 0.033, 0.061),
        (0.765, 1.053, -0.823, 0.019, 0.032),
        (0.751, 1.066, -0.822, 0.014, 0.012),
      ]
    ],
    m['grain'],
    leaf,
  )
  panel('DriverWindow', leaf, -0.816, 0.203, 'sash', 0.005)
  panel('BPillarFront', leaf, 0.203, 0.264, 'gloss')
  panel('BPillarRear', parent, 0.264, 0.308, 'gloss')
  panel('RearWindow', parent, 0.308, 1.065, 'sash', 0.005)
  panel('Division', parent, 1.065, 1.084, 'black')
  panel('FixedGlass', parent, 1.084, 1.358, 'sash', 0.005)
  rail('EndCap' + idx, [glassline(s, 1.358, v) for v in samples(0, 1, 8)], 0.011, m['foil'], parent)


def build(waist, trim, leaves, m):
  shell = mount('Canopy', parent=waist)
  roof(shell, trim, m)
  furnishing(trim, m)
  for idx, s in [('L', -1), ('R', 1)]:
    post(idx, s, screen, -0.971, -0.125, 'A', shell, trim, m)
    post(idx, s, top, -0.125, 0.785, 'Cant', shell, trim, m)
    post(idx, s, back, 0.785, 1.358, 'C', shell, trim, m)
    quarter(idx, s, mount('QuarterFrame' + idx, parent=shell), leaves[idx], m)
    for k, z0, z1 in [('Foot', -0.996, -0.971), ('Base', 1.625, 1.358)]:
      edge = glassline(s, z1, 1)
      rows = []
      for t in samples(0.001, 1, 16):
        x, y, z = blend(belt(s, z0), edge, t)
        rows.append([belt(s, z), (x + s * 0.025 * sin(pi * t), y + 0.009 * sin(pi * t), z)])
      sheet(k + 'Gusset' + idx, rows, m['coat'], shell, flip=(s < 0) == (z1 > z0))


def furnishing(trim, m):
  # Rolled sunshade edge, folded visors and the binding on the
  # A-pillar carry through to the inner surface of the screen.
  lining = material('Heather', 0x868378, 0.856)
  skin = material('Sand', 0xA29D90, 0.695)

  def lip(u, t):
    x, y, z = screen(u, t)
    return x, y - 0.004, z + 0.011

  closed(
    'ScreenReveal',
    [
      [lip(u, 0.94), lip(u, 0.986), top(u, 0.048, 0.018), top(u, 0.011, 0.024), lip(u, 0.956)]
      for u in samples(-1, 1, 48)
    ],
    m['gasket'],
    trim,
  )
  rail(
    'HeadliningEdge', [top(u, 0.018, 0.026) for u in samples(-0.99, 0.99, 50)], 0.0041, lining, trim
  )
  for tag, s in [('L', -1), ('R', 1)]:
    rows = []
    for t in samples(0, 1, 37):
      x, y, z = screen(s * 0.962, t)
      side = glassline(s, mix(-0.971, -0.125, t), 1, 0.035)
      a, b, c = side
      # Local Z offset makes the upper end continuous with the header.
      rows.append(
        [
          (x, y, z),
          (x - s * 0.004, y - 0.012, z + 0.009),
          (x - s * 0.008, y - 0.02, z + 0.018),
          (x - s * 0.011, y - 0.023, z + 0.041),
          (a - s * 0.014, b - 0.034, c + 0.017),
          (a, b - 0.022, c + 0.021),
          (a + s * 0.012, b - 0.017, c),
          (a + s * 0.007, b - 0.002, c - 0.007),
        ]
      )
    closed('APostBinding' + tag, rows, lining, trim)
    rail('PillarSeal' + tag, [row[1] for row in rows], 0.0054, m['gasket'], trim)
    rail('PillarHem' + tag, [row[5] for row in rows], 0.0041, m['grain'], trim)

    def patch(u, v, r=0, s=s):
      return top(s * mix(0.224, 0.885, u), mix(0.057, 0.206, v), 0.044 + r)

    edge = oval(52, 0.292)
    visor = []
    for d, r in [
      (-0.023, 0.944),
      (-0.021, 0.987),
      (-0.015, 1),
      (-0.008, 0.998),
      (-0.003, 0.991),
      (0, 0.948),
    ]:
      visor.append([patch(0.5 + r * u * 0.5, 0.5 + r * v * 0.5, d) for u, v in edge])
    closed('SunVisor' + tag, visor, skin, trim)
    rail('SunSeam' + tag, [*visor[-1], visor[-1][0]], 0.00147, lining, trim, steps=7)
    rail(
      'VisorPin' + tag,
      [patch(t, 0.025, -0.014) for t in samples(0.095, 0.926, 22)],
      0.006,
      lining,
      trim,
    )
    for j, t in enumerate([0.082, 0.926]):
      block(
        f'PostClip{tag}{j}',
        patch(t, -0.009, -0.006),
        (0.029, 0.019, 0.035),
        m['pearl'],
        trim,
        0.008,
        (-0.13, 0, 0),
      )
    flap = [
      [patch(0.517 + u * 0.18, 0.513 + v * 0.231, r) for u, v in oval(32, 0.298)]
      for r in (-0.005, 0.0053)
    ]
    closed('VisorSlide' + tag, flap, lining, trim)
    rail('VanityRim' + tag, [*flap[1], flap[1][0]], 0.00229, m['pearl'], trim)
    rail(
      'InsetCatch' + tag,
      [patch(t, 0.313, 0.0065) for t in samples(0.483, 0.561, 6)],
      0.0031,
      m['grain'],
      trim,
    )
  block('MapLight', (0, 1.433, -0.072), (0.211, 0.045, 0.104), lining, trim, 0.019, (-0.174, 0, 0))
  for s in [-1, 1]:
    block(
      'Dome' + str(s),
      (s * 0.047, 1.411, -0.073),
      (0.081, 0.011, 0.069),
      m['pearl'],
      trim,
      0.004,
      (-0.174, 0, 0),
    )
