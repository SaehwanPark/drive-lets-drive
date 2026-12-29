"""Overhead inlet and the swept stabiliser grown from its central ridge."""

from flugplatz.form import pair, print_on
from meuspath.form import curve, ease, run, seam, skin

from .cover import upper

# Transverse thickness at the root, lower lip, leading crown and waist.
# Around the opening there is daylight between the lip and the canopy.
SECTIONS = [
  (89, 149, 1155, 1257, 0),
  (96, 156, 1151, 1261, 0),
  (149, 158, 1144, 1256, 0.012),
  (228, 158, 1134, 1247, 0.029),
  (314, 155, 1113, 1233, 0.048),
  (416, 151, 1084, 1215, 0.113),
  (514, 148, 1030, 1197, 0.178),
  (612, 139, 989, 1178, 0.244),
  (711, 129, 948, 1160, 0.333),
  (809, 108, 911, 1144, 0.483),
  (913, 78, 882, 1132, 0.673),
  (1032, 48, 870, 1121, 0.807),
  (1173, 32, 870, 1110, 0.947),
  (1302, 24, 861, 1101, 1),
  (1639, 19, 833, 1092, 1),
  (1796, 18, 795, 1089, 1),
  (1935, 17, 752, 1086, 1),
  (1952, 11, 750, 1083, 1),
]
LIP = [
  (0, 0, 1),
  (0.079, 0.21, 0.982),
  (0.218, 0.49, 0.902),
  (0.339, 0.729, 0.74),
  (0.44, 0.908, 0.567),
  (0.55, 0.991, 0.376),
  (0.623, 1, 0.275),
  (0.69, 0.947, 0.16),
  (0.762, 0.81, 0.073),
  (0.84, 0.615, 0.03),
  (1, 0, 0),
]
FIN = [
  (0, 0, 1),
  (0.042, 0.29, 0.994),
  (0.081, 0.43, 0.955),
  (0.218, 0.457, 0.823),
  (0.461, 0.5, 0.498),
  (0.678, 0.559, 0.241),
  (0.82, 0.733, 0.073),
  (0.921, 0.981, 0.017),
  (1, 1.48, 0),
]
TRAIL = [
  (0, 2096),
  (0.07, 2139),
  (0.142, 2155),
  (0.222, 2097),
  (0.329, 2012),
  (0.412, 1964),
  (0.566, 1942),
  (0.799, 1948),
  (1, 1978),
]


def air(s, z, t):
  w, base, h, k = curve(SECTIONS, z)
  dx, dy = curve(LIP, t)
  fx, fy = curve(FIN, t)
  spread = k * ease(469, 656, z)
  x = w * (dx * (1 - spread) + fx * spread)
  n = dy * (1 - k) + fy * k
  v = z + (curve(TRAIL, t)[0] - 1952) * ease(1344, 1952, z)
  root = base + (upper(min(v, 2020)) - 5 - base) * ease(910, 1212, z)
  y = root + (h - root) * n
  return s * x, y, v


def opening(s, k, par, m):
  rim = run(0, 1, 41)
  zs = sorted({*run(89, 1952, 83), *[r[0] for r in SECTIONS]})
  skin('Dorsal' + k, [[air(s, z, t) for t in rim] for z in zs], m['carbon'], par, flip=s > 0)

  def cowl(z, t, recess):
    x, y, q = air(s, z, t)
    _, low, high, _ = curve(SECTIONS, z)
    mid = 0.5 * (low + high)
    return x * (1 - recess), mid + (y - mid) * (1 - 2.24 * recess), q

  skin(
    'ScoopLip' + k,
    [
      [cowl(z, t, d) for t in rim]
      for z, d in [
        (89, 0),
        (87, 0.009),
        (89, 0.034),
        (94, 0.046),
        (104, 0.061),
        (138, 0.07),
        (218, 0.113),
      ]
    ],
    m['tray'],
    par,
    both=True,
  )
  rows = []
  for z in [218, 276, 380, 438, 522]:
    rows.append([cowl(z, t, 0.113) for t in rim])
  skin('IntakeThroat' + k, rows, m['under'], par, both=True)
  skin('TrunkEnd' + k, [[p, (0, p[1], p[2])] for p in rows[-1]], m['darken'], par, both=True)
  # The edge curls forward to clear the wing mounts. It has depth
  # even from directly behind the car.
  skin(
    'FinCut' + k,
    [[p, (0, p[1], p[2])] for p in [air(s, 1952, t) for t in rim]],
    m['tray'],
    par,
    both=True,
  )
  seam('FinSeam' + k, [air(s, z, 0.876) for z in run(1194, 1951, 39)], 1.91, m['tray'], par)

  def legend(u, v):
    z = 1793 - s * u
    x = 10.84 + 1.61 * ease(1760, 1555, z)
    return s * x, 1016 + v + 0.014 * (1793 - z), z

  print_on('ApexFin' + k, 'APEX ONE', legend, 51, m['frost'], par, 0.193, 0.153, 0.922)

  def mark(u, v):
    z = 1754 - s * u
    return s * 12.33, 967 + v + 0.014 * (1793 - z), z

  print_on('EnergyLegend' + k, 'E HYBRID', mark, 22, m['accent'], par, 0.164, 0.154, 0.991)


def spine(par, m):
  for s, k in pair():
    opening(s, k, par, m)
