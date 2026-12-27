"""A taller leading shoulder supplies the air for a pair of undercut cheek ducts."""

from kit import rail, sheet, block
from arches import HANDS, projector, door, inset
from surface import steps
from tunnel import mouth
from .flow import floor, spine, airbrake


def cheeks(p, m, at):
  def face(x, y, d):
    return x, y, -2.204 + 0.183 * (x / 0.837) ** 4 - d

  mouth('Water', p, m, face, 0, 0.273, 0.882, 0.204, 0.049, lip='carbon')
  rail('Edge', [face(x, 0.133, 0.044) for x in steps(86, -0.906, 0.906)], 0.028, m['gloss'], p)
  for h, k in HANDS:
    projector(p, m, h, k, (0.652, 0.718, -1.923), 0.127, 0.197, 0.936, 0.226)
    mouth('BrakeAir' + k, p, m, face, h * 0.634, 0.279, 0.304, 0.214, 0.046, lip='gloss', slant=-0.246 * h)
    rail(
      'Signal_F' + k, [face(x * h, 0.427, 0.036) for x in steps(29, 0.502, 0.723)], 0.013, m['signal'], p
    )
    for j in range(2):
      block(
        'Blade' + k + str(j),
        (h * 0.868, 0.212 + j * 0.124, -1.971),
        (0.141, 0.022, 0.426),
        m['carbon'],
        p,
        0.009,
        (-0.231, -h * 0.339, 0),
      )
    hood = []
    for t in steps(30):
      hood.append(
        [(h * x, y + 0.008, z) for x, y, z in (at(u, -1.691 + t * 0.684) for u in steps(24, 0.05, 0.47))]
      )
    sheet('Hood' + k, hood, m['carbon'], p, flip=h > 0)
    for j in range(3):
      rail('Exit' + k + str(j), [(x, y + 0.012, z) for x, y, z in hood[11 + j * 8]], 0.023, m['gloss'], p)
    for j in range(3):
      rail(
        'Gill' + k + str(j),
        [(h * x, y + 0.022, z) for x, y, z in (at(u, -1.253 + j * 0.082) for u in steps(19, 0.675, 0.926))],
        0.026,
        m['carbon'],
        p,
      )


def build(p, m):
  panel, at = floor(p, m)
  spine(p, m)
  cheeks(p, m, at)
  airbrake(p, m)
  for h, k in HANDS:
    door(p, m, panel, h, k, -0.691, 0.293, 0.766, 0.748)
    inset(
      'Slot' + k,
      p,
      m,
      lambda y, z: panel(h, y, z, 0.029),
      [(0.771, 0.461), (0.52, 0.406), (0.495, 0.623), (0.797, 0.735)],
      m['gasket'],
      0.022,
      'carbon',
    )
    block('Sill' + k, (h * 0.857, 0.13, 0), (0.169, 0.107, 1.504), m['carbon'], p, 0.031)
