"""Cut the long door and glazing independently into the pressed sections."""

from kit import block, rail, sheet
from surface import curve, mix, steps, arc, well

ax = (-1.2, 1.2)
arch = 0.357
shoulder = curve(
  [
    (-2.013, 0.616, 0.758),
    (-1.628, 0.671, 0.781),
    (-1.19, 0.73, 0.792),
    (-0.736, 0.782, 0.78),
    (0.6, 0.808, 0.78),
    (1.21, 0.813, 0.791),
    (1.788, 0.813, 0.767),
    (2.034, 0.808, 0.745),
  ]
)
top = curve(
  [
    (-1.628, 0.691),
    (-1.178, 0.753),
    (-0.736, 0.805),
    (-0.599, 0.889),
    (-0.078, 1.272),
    (0.038, 1.317),
    (0.22, 1.332),
    (0.491, 1.335),
    (0.733, 1.329),
    (0.806, 1.318),
    (1.567, 0.989),
    (1.804, 0.903),
    (1.97, 0.862),
    (2.034, 0.824),
  ]
)


def lat(y, z):
  belt, w = shoulder(z)
  q = min(abs(z - j) for j in ax)
  radius = (q * q + (max(0, y - 0.2946)) ** 2) ** 0.5
  return (
    w
    + 0.0215 * max(0, 1 - abs(radius - 0.369) / 0.061)
    - max(0, 0.512 - y) * 0.147
    - max(0, y - belt) * 0.392
  )


def build(p, m, refine=None):
  line = refine.line if refine else shoulder
  crown = refine.crown if refine else lambda z: 0.014

  def x_at(y, z):
    if not refine:
      return lat(y, z)
    width = refine.width(y, z) if hasattr(refine, 'width') else lat(y, z)
    return width + 0.392 * (max(0, y - shoulder(z)[0]) - max(0, y - line(z)[0]))

  for s, t in [(-1, 'L'), (1, 'R')]:

    def at(y, z, d=0):
      return s * (x_at(y, z) + d), y, z

    if refine:
      refine.finish(p, m, at, t, s)
    for j, (lo, hi) in enumerate([(-2.013, -0.688), (-0.688, 0.568), (0.568, 2.034)]):
      rows = []
      for z in steps(158, lo, hi):
        y = well(z, ax, arch, 0.186, 0.2946)
        h, w = line(z)
        rows.append([at(k, z) for k in steps(32, y, h)])
      sheet('Flank' + t + str(j), rows, m['coat'], p, flip=s < 0)
    for i, z in enumerate(ax):
      if hasattr(refine, 'lining'):
        refine.lining(z, s, arch, 0.2946, x_at, m['liner'], p, t + str(i))
      else:
        arc(z, s, arch, 0.2946, x_at, m['liner'], p, t + str(i))
    for j, (a, b) in enumerate([(-1.993, -1.478), (-0.915, 0.911), (1.485, 1.964)]):
      sheet(
        'Strip' + t + str(j),
        [[at(y, z, 0.004) for y in [0.557, 0.573, 0.593]] for z in steps(59, a, b)],
        m['seal'],
        p,
        flip=s < 0,
      )
    for j, z in enumerate([-0.688, 0.567]):
      rail('Door' + t + str(j), [at(y, z) for y in steps(31, 0.191, line(z)[0])], 0.0029, m['seal'], p)
    block('Pull' + t, (s * 0.78, 0.712, 0.373), (0.019, 0.051, 0.169), m['gasket'], p, 0.009)
    block('Tab' + t, (s * 0.79, 0.719, 0.373), (0.019, 0.02, 0.138), m['dark'], p, 0.007)
    rows = []
    for z in steps(267, -1.628, 2.034):
      rows.append([at(y, z) for y in steps(6, line(z)[0], top(z)[0] - crown(z))])
    sheet('Bow' + t, rows, m['coat'], p, flip=s < 0)
    for j, (a, b, c, d, base, rise) in enumerate(
      [(-0.624, 0.493, 0.027, 0.436, 0.833, 0.44), (0.61, 1.539, 0.552, 0.79, 0.853, 0.417)]
    ):
      glass = []
      for v in steps(31):
        y = base + rise * v
        glass.append([at(y + 0.014 * u, mix(mix(a, c, v), mix(b, d, v), u), 0.006) for u in steps(44)])
      sheet('SideWindow' + t + str(j), glass, m['glass'], p, flip=s > 0)
      rail('FrontSeal' + t + str(j), [r[0] for r in glass], 0.014, m['seal'], p)
      rail('BackSeal' + t + str(j), [r[-1] for r in glass], 0.015, m['seal'], p)
      rail('Sash' + t + str(j), glass[-1], 0.013, m['trim'], p)
      rail('Lower' + t + str(j), glass[0], 0.015, m['gasket'], p)
    rail(
      'Drip' + t, [at(top(z)[0] - 0.033, z, 0.001) for z in steps(116, -0.704, 0.907)], 0.009, m['seal'], p
    )
    rail(
      'Seal' + t, [at(shoulder(z)[0] + 0.005, z) for z in steps(118, -0.693, 1.692)], 0.006, m['trim'], p
    )
    rail(
      'HatchEdge' + t,
      [at(top(z)[0] - 0.032, z, 0.007) for z in steps(48, 0.88, 1.814)],
      0.008,
      m['seal'],
      p,
    )
  for n, (a, b, c) in enumerate(
    [
      (-1.628, -0.723, 'coat'),
      (-0.723, -0.052, 'glass'),
      (-0.052, 0.879, 'coat'),
      (0.879, 1.758, 'glass'),
      (1.758, 2.034, 'coat'),
    ]
  ):
    grid = []
    for z in steps(64, a, b):
      y = top(z)[0]
      grid.append([(u * x_at(y - crown(z), z), y - crown(z) * u * u, z) for u in steps(44, 1, -1)])
    sheet('Top' + str(n), grid, m[c], p)
    if c == 'glass':
      rail('Brow' + str(n), grid[0], 0.013, m['seal'], p)
      rail('Foot' + str(n), grid[-1], 0.013, m['seal'], p)
      for s in [-1, 1]:
        rail('CornerGlass' + str(n) + str(s), [r[0 if s == 1 else -1] for r in grid], 0.022, m['coat'], p)
        rail('Bond' + str(n) + str(s), [r[1 if s == 1 else -2] for r in grid], 0.01, m['seal'], p)
