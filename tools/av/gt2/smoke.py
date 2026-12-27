"""Return the smoked cover into the panel with a curved lip and slim inner guides."""

from kit import rail, sheet
from surface import steps
from . import cells


def lens(p, m, h, k):
  def pos(t, u, d=0):
    x = 0.276 + 0.51 * t
    return (
      h * x,
      0.708 + 0.019 * t + u * (0.05 - 0.024 * t),
      2.2395 - 0.224 * max(0, t) ** 2.89 - 0.02 * u + d,
    )

  for j, (u, v, d, kind, n) in enumerate(
    [
      (-1.03, 1.06, 0.0, 'gloss', 'Housing'),
      (-0.814, -0.612, 0.003, 'lacquer', 'Lower'),
      (0.264, 0.711, 0.006, 'stop', 'Brake_'),
      (-0.212, 0.06, 0.005, 'lacquer', 'Bond'),
    ]
  ):
    sheet(n + k, [[pos(t, u, d), pos(t, v, d)] for t in steps(48)], m[kind], p, flip=h > 0)
  rail('Signal_R' + k, [pos(t, -0.415, 0.007) for t in steps(26, 0.46, 0.91)], 0.005, m['signal'], p)
  rail('Reverse' + k, [pos(t, -0.415, 0.007) for t in steps(15, 0.07, 0.27)], 0.005, m['reverse'], p)
  rail('Seam' + k, [pos(t, 0.98) for t in steps(42)], 0.004, m['carbon'], p)
  rail('LipEdge' + k, [pos(t, -1) for t in steps(42)], 0.004, m['trim'], p)
  sheet(
    'Return' + k,
    [
      [pos(t, u), pos(t, u, -0.064)]
      for t, u in [(t, -1) for t in steps(41)]
      + [(1, u) for u in steps(10, -0.9, 1)]
      + [(t, 1) for t in steps(40, 0.98, 0)]
      + [(0, u) for u in steps(13, 0.879, -1)]
    ],
    m['lacquer'],
    p,
    flip=h > 0,
  )


def build(p, m, panel, at):
  cells.build(p, m, panel, at, lens)
