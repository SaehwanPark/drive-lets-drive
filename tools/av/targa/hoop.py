"""A broad brushed hoop and a one-piece rear screen. No added C pillar."""

from math import pi, sin

from kit import block, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .flank import BACK, upper

# Centre to sill. Offset is relative to the leading edge over the seats.
profile = stations(
  [
    (0, 0, 1.254089, 0, 0.248),
    (0.208, 0.294, 1.25, -0.002, 0.246),
    (0.34, 0.465, 1.241, -0.006, 0.242),
    (0.417, 0.551, 1.228, -0.009, 0.239),
    (0.465, 0.594, 1.211, -0.011, 0.235),
    (0.514, 0.628, 1.178, -0.014, 0.23),
    (0.59, 0.659, 1.129, -0.02, 0.228),
    (0.758, 0.712, 1.018, -0.046, 0.228),
    (0.926, 0.756, 0.925, -0.072, 0.232),
    (1, 0.776, 0.874, -0.079, 0.237),
  ]
)
cut = (0.38, 0.528, 0.676)


def bow(s, u, v, inside=0):
  x, y, tilt, breadth = profile(u)
  foot = smooth((u - 0.884) / 0.116)
  turn = smooth((u - 0.332) / 0.29)
  z = 0.665 + tilt + breadth * v
  X, Y, _ = upper(1, z)
  x = (x - 0.007 * v * turn) * (1 - foot) + X * foot
  y -= 0.0235 * (1 - 0.27 * turn) * v**1.78
  y = mix(y, Y, foot)
  lip = 0.009 * smooth((0.061 - min(1 - v, v)) / 0.061)
  return s * (x - (inside + lip) * turn), y - (inside + lip) * (1 - turn), z


def slots(u, v):
  d = min(abs(v - x) for x in cut)
  edge = smooth((u - 0.593) / 0.032) * smooth((0.894 - u) / 0.034)
  return 0.009 * edge * smooth((0.028 - d) / 0.021)


def hoop(p, m):
  # Separate weatherstrip, exterior cover and dark trim between the locking ends.
  levels = sorted(
    set(samples(0, 0.52, 22)[:-1] + samples(0.52, 0.91, 46)[:-1] + samples(0.91, 1, 12))
  )
  width = sorted(
    set(samples(0, 0.31, 12)[:-1] + samples(0.31, 0.754, 60)[:-1] + samples(0.754, 1, 12))
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    skin = [[bow(s, u, v, slots(u, v)) for v in width] for u in levels]
    sheet('SatinBridge' + k, skin, m['alloy'], p, flip=s < 0)
    # The inner face rounds into the dark front weatherstrip.
    liner = []
    for u in levels:
      liner.append(
        [
          bow(s, u, v, d)
          for v, d in [
            (0, 0),
            (0.003, 0.016),
            (0.024, 0.038),
            (0.066, 0.046),
            (0.17, 0.051),
            (0.87, 0.051),
            (0.962, 0.041),
            (0.997, 0.022),
            (1, 0),
          ]
        ]
      )
    sheet('ArchLining' + k, liner, m['hide'], p, flip=s > 0)
    rail('FrontGum' + k, [bow(s, t, 0.013, 0.006) for t in levels], 0.007, m['seal'], p)
    rail('BarSplit' + k, [bow(s, 0.433, t, 0.0001) for t in width], 0.0019, m['gasket'], p)
    for i, c in enumerate(cut):
      web = []
      for u in samples(0.602, 0.884, 18):
        h = 0.0116 * (1 - 0.58 * (abs(u - 0.743) / 0.141) ** 10)
        web.append([bow(s, u, c + j * h, slots(u, c + j * h) - 0.0011) for j in (-1, 0, 1)])
      sheet(f'Fin{i}' + k, web, m['gasket'], p, flip=s < 0)
    for i, t in enumerate([0.917, 0.936]):
      rail(
        f'Inlay{i}' + k,
        [bow(s, t, v, -0.001) for v in samples(0.246 + 0.096 * i, 0.572 + 0.15 * i, 14)],
        0.0019,
        m['jacket'],
        p,
      )
    edge = [upper(s, z) for z in samples(0.567, 0.836, 32)]
    rail('Heel' + k, [(x, y - 0.001, z) for x, y, z in edge], 0.006, m['gasket'], p)


spine = stations([(1.093, 0.919), (1.365, 0.92), (1.483, 0.915), (1.685, 0.88), (BACK, 0.82)])


def seat(s, u, z):
  x, y, _ = upper(s, z)
  return x * u, mix(spine(z)[0], y, u * u), z


def screen(s, u, v):
  x, y, z = bow(s, u, 1, 0.002)
  t = 1.706 - 0.595 * (0.086 * u * u + 0.914 * u**3.57)
  b = seat(s, 1 - (1 - u) ** 2.51, t)
  X, Y, Z = blend((x, y, z), b, v)
  low = upper(s, Z)
  back = smooth((u - 0.823) / 0.177)
  rise = sin(pi * v)
  X += s * rise * 0.014 * u
  Y += rise * 0.014 * (1 - u)
  return (mix(X, low[0], back), mix(Y, low[1], back), Z)


def glass(p, m):
  long = samples(0, 1, 48)
  width = samples(0, 1, 52)
  for s, k in [(-1, 'L'), (1, 'R')]:
    panel = [[screen(s, u, v) for v in long] for u in width]
    sheet('Canopy' + k, panel, m['smoke'], p, flip=s < 0)
    sheet('InsideGlass' + k, panel, m['smoke'], p, flip=s > 0)

    def stripe(a, b, s=s):
      x, y, z = screen(s, a, b)
      return (x - 0.0018 * s * a, y - 0.002, z - 0.0015)

    sheet(
      'DotMatrix' + k,
      [[stripe(u, t) for t in samples(0, 0.024 + 0.073 * u**3, 8)] for u in width],
      m['gloss'],
      p,
      flip=s < 0,
    )
    sheet(
      'FootTrim' + k,
      [[stripe(u, t) for t in samples(0.969 - 0.022 * u**3, 1, 5)] for u in width],
      m['gloss'],
      p,
      flip=s < 0,
    )
    rail('BottomBead' + k, [row[-1] for row in panel], 0.0068, m['seal'], p)
    rail('SideBead' + k, panel[-1], 0.0064, m['seal'], p)
    rail('ArchBead' + k, [row[0] for row in panel], 0.0065, m['seal'], p)
    # Stowed top and cover stay within the glass footprint. Paint resumes
    # only beyond the lower rubber. A removable slot leads to the engine.
    stow = []
    arch = []
    for u in width:
      fraction = 1 - (1 - u) ** 2.51
      _, _, z = screen(s, u, 1)
      stow.append([seat(s, fraction, w) for w in samples(1.092, z, 27)])
      arch.append([seat(s, fraction, w) for w in samples(z, BACK, 20)])
    sheet('TopPocket' + k, stow, m['liner'], p, flip=s < 0)
    sheet('Tray' + k, arch, m['coat'], p, flip=s < 0)
    for j, a in enumerate((1.133, 1.167, 1.199)):
      rail(
        f'FrameLip{j}' + k, [seat(s, u, a) for u in samples(0, 0.793, 25)], 0.006, m['gasket'], p
      )
    rail('PocketLip' + k, [seat(s, u, 1.095) for u in samples(0, 1, 43)], 0.017, m['seat'], p)
    # De-mister wires follow the curved inside surface.
    for j in range(9):
      path = [stripe(u, 0.234 + 0.081 * j - 0.115 * u * u) for u in samples(0, 0.586, 43)]
      rail(f'Filament{j}' + k, path, 0.00043, m['hat'], p, steps=4)
  closed(
    'RearWasher',
    [
      [(0.019 * u, y, z + 0.013 * v) for u, v in oval(22)]
      for y, z in ((0.868, 1.739), (0.881, 1.739), (0.893, 1.738))
    ],
    m['jacket'],
    p,
  )
  block('Nozzle', (0, 0.889, 1.731), (0.024, 0.008, 0.013), m['gasket'], p, 0.002)
