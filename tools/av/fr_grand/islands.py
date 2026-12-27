"""Three overlapping bowls at the front, individual circular cells at the rear."""

from arches import HANDS
from street import lens, stitch
from surface import steps
from kit import rail


def cells(p, m, f, front, rear, panel):
  for h, k in HANDS:
    lens(
      'Inlet' + k,
      p,
      front,
      -1,
      h * 0.656,
      0.311,
      0.137,
      0.096,
      m['seal'],
      skew=0.031 * h,
      slope=0.009 * h,
      exp=0.691,
    )
    lens(
      'Mask' + k,
      p,
      f,
      -1,
      h * 0.576,
      0.608,
      0.201,
      0.084,
      m['gloss'],
      skew=0.026 * h,
      slope=0.012 * h,
      exp=0.73,
      rim=(0.006, m['gasket']),
    )
    for i, (x, r) in enumerate([(0.448, 0.045), (0.555, 0.061), (0.686, 0.062)]):
      y = 0.589 + 0.021 * i
      lens(
        'Cone' + k + str(i),
        p,
        f,
        -1,
        h * x,
        y,
        r,
        r * 0.958,
        m['reflector'],
        lift=0.023,
        exp=1,
        rim=(0.004, m['rim']),
      )
      lens(
        'Head_' + k if i == 2 else 'Optic' + k + str(i),
        p,
        f,
        -1,
        h * x,
        y,
        r * 0.737,
        r * 0.721,
        m['head' if i else 'lens'],
        lift=0.035,
        exp=1,
      )
    if m.get('trimLens'):
      from .nose import glass

      glass(p, m, front, h, k, m['trimLens'] == 'oval')
    else:
      lens(
        'Signal_F' + k,
        p,
        front,
        -1,
        h * 0.741,
        0.427,
        0.091,
        0.023,
        m['signal'],
        slope=0.008 * h,
        skew=0.008 * h,
        lift=0.026,
        rim=(0.006, m['seal']),
      )
    lens(
      'Cavity' + k,
      p,
      f,
      1,
      h * 0.56,
      0.75,
      0.274,
      0.083,
      m['seal'],
      skew=0.009 * h,
      exp=0.531,
      rim=(0.005, m['trim']),
    )
    for i, (x, r, kind) in enumerate(
      [(0.367, 0.059, 'reverse'), (0.497, 0.064, 'stop'), (0.633, 0.062, 'stop'), (0.764, 0.057, 'signal')]
    ):
      y = 0.743 + i * 0.005
      lens(
        'Socket' + k + str(i),
        p,
        f,
        1,
        h * x,
        y,
        r + 0.004,
        r + 0.002,
        m['lacquer' if i in [1, 2] else 'lens'],
        exp=1,
        lift=0.022,
      )
      lens(
        ['Reverse', 'Brake_', 'Second', 'Signal_R'][i] + k,
        p,
        f,
        1,
        h * x,
        y,
        r - 0.005,
        r - 0.005,
        m[kind],
        exp=1,
        lift=0.032,
        rim=(0.003, m['dark']),
      )
      lens(
        'Hub' + k + str(i),
        p,
        f,
        1,
        h * x,
        y,
        0.019,
        0.019,
        m['reflector' if not i else 'run' if i != 3 else 'signal'],
        exp=1,
        lift=0.045,
        bevel=0.002,
      )
    rail(
      'Shutline' + k,
      [f(1, h * (0.246 + 0.027 * t), 0.618 + 0.281 * t, 0.003) for t in steps(21)],
      0.003,
      m['seal'],
      p,
    )
    stitch('Marker' + k, panel, p, m, h, [(0.561, -1.992), (0.566, -1.885)], 0.01, 'signal', 0.008)
