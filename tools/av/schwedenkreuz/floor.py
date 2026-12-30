"""Shallow belly ahead of the rear axle and the broad upturned throat."""

from math import cos, pi, sin

from flugplatz.form import billet, pair, ribs
from kit import mount
from meuspath.form import curve, molded, run, seam, skin

# Roof of the channel, half width, corner radii. The central exit is
# intentionally unobstructed. Its shoulders support the lamp bridge.
DUCT = [
  (351, 70, 402, 16),
  (738, 75, 479, 21),
  (995, 93, 503, 26),
  (1258, 123, 512, 33),
  (1495, 157, 531, 41),
  (1705, 184, 541, 47),
  (1906, 208, 551, 53),
  (2068, 225, 560, 56),
  (2189, 241, 565, 57),
]


def channel(z):
  h, w, r = curve(DUCT, z)
  y = min(66, h - r - 12)
  return (
    [(w, y)]
    + [(w - r + r * cos(t), h - r + r * sin(t)) for t in run(0, pi * 0.5, 12)]
    + [(w - r - 16, h), (0, h)]
  )


def floor(waist, m):
  p = mount('GroundEffects', parent=waist)
  billet('ForwardPan', (0, 75, -753), (843, 22, 2294), m['tray'], p, 7)
  billet('RunnerPad', (0, 57, -519), (211, 19, 2076), m['well'], p, 7)
  for i, z in enumerate((-1300, -747, -168, 298)):
    billet('RubBlock' + str(i), (0, 49, z), (169, 8, 124), m['straw'], p, 2)
  zs = run(351, 2189, 71)
  for s, k in pair():
    rows = []
    for z in zs:
      pts = channel(z)
      rows.append(
        [(s * x, y, z) for x, y in pts] + [(s * (x + 11), y + 13, z) for x, y in reversed(pts)]
      )
    molded('Venturi' + k, rows, m['tray'], p)
    seam('OutletRim' + k, [(s * x, y + 1, 2189) for x, y in channel(2189)], 3.9, m['carbon'], p)
    for j, x in enumerate((246, 418)):
      fin = []
      for z in run(1015 + j * 94, 2169 - j * 31, 24):
        h, w, _ = curve(DUCT, z)
        u = x * (w / 564)
        fin.append([(s * (u + dx), y, z) for dx, y in ((-4, 73), (4, 73), (4, h + 2), (-4, h + 2))])
      molded('FlowFin' + k + str(j), fin, m['carbon'], p)
    # The stays end ahead of the moving tyre and resume behind it.
    ribs(
      'LowerStay' + k,
      s,
      [(1905, 153), (2132, 192), (2191, 184), (2185, 137), (1920, 119)],
      (568, 585),
      m['carbon'],
      p,
      3,
    )
    ribs(
      'SideStep' + k,
      s,
      [(-984, 91), (1035, 96), (1000, 115), (-947, 117)],
      (421, 678),
      m['tray'],
      p,
      4,
    )
  skin('SkidReturn', [[(-414, 60, z), (414, 60, z)] for z in (212, 398)], m['well'], p, both=True)
