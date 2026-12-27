"""Three-dimensional segmented reflectors inside a tapering guide."""

from kit import rail, block
from surface import steps
from . import cells


def lens(p, m, h, k):
  def pos(t, y, d):
    x = 0.303 + 0.488 * t
    return h * x, 0.703 + 0.033 * t + y, 2.211 - 0.226 * t**2.411 + d

  for n, y, d, r, start, end, kind in [
    ('RearBucket', 0, 0, 0.048, 0, 0.984, 'lacquer'),
    ('Brake_', 0.019, 0.045, 0.015, 0, 1, 'stop'),
    ('GuideLight', -0.018, 0.043, 0.006, 0.004, 0.985, 'run'),
    ('Signal_R', -0.003, 0.047, 0.006, 0.603, 0.931, 'signal'),
    ('Reverse', -0.003, 0.047, 0.006, 0.05, 0.253, 'reverse'),
  ]:
    rail(n + k, [pos(t, y, d) for t in steps(44, start, end)], r, m[kind], p)
  for i in range(6):
    t = 0.264 + i * 0.051
    block(
      'Prism' + k + str(i), pos(t, -0.005, 0.05), (0.014, 0.014, 0.008), m['rim'], p, 0.003, (0, h * t, 0)
    )


def build(p, m, panel, at):
  cells.build(p, m, panel, at, lens)
