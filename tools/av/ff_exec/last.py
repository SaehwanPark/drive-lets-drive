"""Choose a rolled side lens or a return assembled from separate cells."""

from arches import HANDS
from street import turnback, stitch, lens
from kit import rail, block
from surface import steps


def roll(p, m, face, panel, deck, sweep):
  rail(
    'LidEdge',
    [face(1, x, 0.642 + 0.021 * (x / 0.528) ** 4, 0.004) for x in steps(48, -0.53, 0.53)],
    0.0036,
    m['seal'],
    p,
  )
  block('RearStop', (0, 1.076, 1.773), (0.325, 0.025, 0.033), m['stop'], p, 0.009, (-0.362, 0, 0))
  for h, k in HANDS:
    if sweep:
      turnback(p, m, h, k, face, panel, 0.733, 2.022, 2.194, 0.811, 0.958, False)
      rail(
        'LowerRim' + k,
        [face(-1, h * x, 0.514 + 0.196 * (x / 0.356) ** 2, 0.023) for x in steps(35, 0, 0.353)],
        0.009,
        m['foil'],
        p,
      )
      lens('SideFlash' + k, p, face, -1, h * 0.745, 0.675, 0.034, 0.024, m['pin'], lift=0.038)
    else:
      for i in range(3):
        stitch(
          'SidePanel' + k + str(i),
          panel,
          p,
          m,
          h,
          [(0.861 + 0.031 * i, 2.013), (0.856 + 0.031 * i, 2.157), (0.842 + 0.031 * i, 2.26)],
          0.012,
          'lacquer' if i != 1 else 'run',
          0.003,
        )
      for j in [0, 1]:
        rail(
          'Brow' + k + str(j),
          [
            face(-1, h * x, 0.572 + 0.113 * j + 0.065 * (x / 0.795) ** 2, 0.024)
            for x in steps(22, 0.405, 0.789)
          ],
          0.0055,
          m['foil'],
          p,
        )
    rail('BladeLip' + k, [deck(h, u, 2.283, 0.008) for u in steps(25, 0, 0.854)], 0.012, m['coat'], p)
