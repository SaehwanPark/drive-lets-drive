"""Open rear wheel backs, a split lighting bridge and a central rear camera."""

from flugplatz.form import billet, pair, print_on
from kit import lathe, mount
from meuspath.form import boxpath, centre, molded, run, seam, skin, xyz

from .arches import U, pod
from .bonnet import cover
from .floor import channel


def cameras(parent, front, m):
  billet('CameraBracket', (0, 686, 2121), (63, 49, 162), m['tray'], parent, 10)
  for i, (z, r, mat) in enumerate(
    ((2198, 22, 'mg'), (2204, 17, 'lip'), (2209, 15, 'gloss'), (2211, 11, 'lens'))
  ):
    lathe(
      'CameraEye' + str(i),
      [(a * 0.001, b * 0.001) for a, b in ((z - 6, 0.2), (z - 6, r), (z, r), (z, 0.2))],
      m[mat],
      parent,
      2,
      xyz((0, 686, 0)),
      33,
    )
  barrel = mount('TailCamera', xyz((0, 686, 2212)), front)
  lathe(
    'TailFocus',
    [(-0.004, 0.008), (-0.004, 0.009), (0.001, 0.008), (0.001, 0.007)],
    m['lens'],
    barrel,
    2,
    steps=23,
  )
  billet('VisorCap', (0, 710, 2203), (58, 6, 51), m['carbon'], parent, 2.1)


def lip(s, k, p, m):
  # Roll the opening round the hot outlets. The rear face falls inward to
  # meet the beam over the diffuser and stops inboard of the tyre.
  top = [cover(s, x, 2125) for x in run(0, 548, 49)]
  edge = [(x, 257 + min(1, abs(x) / 534) ** 4 * 4, 2142) for x, y, z in top]
  skin('BarrelFace' + k, [top, edge], m['tray'], p, both=True)
  seam('CoverRoll' + k, top, 2.2, m['carbon'], p)
  skin(
    'BarrelBottom' + k, [edge, [(x, y - 6, 2184) for x, y, _ in edge]], m['carbon'], p, both=True
  )
  lip = [pod(s, 2125, u) for u in U]
  roll = [(s * (abs(x) + 9 if abs(x) < 601 else abs(x) - 8), y - 11, z - 59) for x, y, z in lip]
  skin('ArchHem' + k, [lip, roll], m['tray'], p, both=True)
  seam('RolledArch' + k, lip, 3.4, m['mg'], p, 7)
  skin(
    'Wall' + k,
    [[pod(s, z, 0), (s * 564, 246, z), (s * 566, 182, z)] for z in run(1108, 2125, 39)],
    m['well'],
    p,
    both=True,
  )
  seam(
    'OutsideTie' + k,
    [(s * 914, 172, 2165), (s * 917, 347, 2146), (s * 921, 579, 2072)],
    8,
    m['mg'],
    p,
  )
  billet('DiffuserFace' + k, (s * 580, 192, 2159), (18, 118, 58), m['tray'], p, 3)
  seam('CapBrow' + k, [(s * x, y + 11, 2186) for x, y in channel(2189)], 4, m['tray'], p)
  # Riveted rear width blades carry a brake strip at either side,
  # leaving the centre and the space behind the rear tyre open.
  molded(
    'Blade' + k,
    [
      [
        (s * x, y, z)
        for z, y in (
          (1877, 146),
          (1996, 143),
          (2067, 145),
          (2145, 153),
          (2206, 160),
          (2206, 224),
          (2199, 228),
          (2102, 209),
          (1902, 162),
        )
      ]
      for x in (573, 606, 848, 942, 948)
    ],
    m['carbon'],
    p,
    1.7,
  )
  print_on(
    'WingID' + k,
    'EVO',
    lambda u, v: (s * (648 + s * u), 190 + v, 2208),
    32,
    m['ice'],
    p,
    0.194,
    0.154,
    1.012,
  )
  for j, x in enumerate((588, 711, 934)):
    seam('DockBolt' + k + str(j), [(s * x, 194, 2201), (s * x, 194, 2209)], 3.55, m['lip'], p, 7)


def lamps(s, k, p, m):
  block = mount('LampBridge' + k, xyz((s * 821, 191, 2207)), p)

  def plate(name, x, y, w, h, d, t, mat, r=3):
    return centre(
      molded(
        name + k,
        [[(s * a, b, z) for a, b in boxpath(x, y, w / 2, h / 2, r)] for z in (d, t)],
        m[mat],
        block,
      )
    )

  plate('LightCase', 0, 0, 206, 57, -12, 4, 'gloss', 8)
  plate('BrakeLens', -19, 0, 149, 44, 3, 7, 'lacquer', 6)
  plate('Brake_', -19, 3, 136, 23, 6, 9, 'stop')
  plate('Clear', 81, 0, 29, 44, 3, 6, 'dark')
  plate('Reverse_', 76, 10, 20, 14, 5, 9, 'reverse')
  plate('Signal_R', 76, -9, 19, 17, 6, 9, 'signal')
  plate('SideTrace', -19, -14, 136, 5, 6, 9, 'run', 1.9)
  for j, x in enumerate(run(-76, 38, 11)):
    seam('Prism' + k + str(j), [(s * x, -9, 9.8), (s * x, 15, 9.8)], 1.67, m['lacquer'], block, 6)
  seam('LensEquator' + k, [(s * -87, 3, 9.8), (s * 48, 3, 9.8)], 1.27, m['lacquer'], block, 6)


def transom(waist, front, m):
  p = mount('Transom', parent=waist)
  for s, k in pair():
    lip(s, k, p, m)
    lamps(s, k, p, m)
  # Compact timing tag above the tunnel, to retain the game's plate.
  billet('TimingCase', (0, 308, 2145), (188, 72, 17), m['mg'], p, 5)
  billet('Registration', (0, 308, 2154), (171, 60, 4), m['disc'], p, 1.1)
  for j in (-1, 1):
    seam('TimingFix' + str(j), [(j * 89, 309, 2154), (j * 89, 309, 2158)], 2.28, m['lip'], p)
  cameras(p, front, m)
