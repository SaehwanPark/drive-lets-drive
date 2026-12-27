"""Rear guide in a continuous return or a row of individual prisms."""

from kit import rail
from street import lens
from surface import cubic, steps


def light(p, m, h, k, f, braid):
  if braid:
    path = [(0.394, 0.794), (0.52, 0.845), (0.782, 0.918), (0.771, 0.823), (0.686, 0.818)]
    if m.get('shelf'):
      # Let the guides fade into the side panel instead of turning inside their radius.
      path = [(0.395, 0.788), (0.555, 0.855), (0.739, 0.885), (0.757, 0.832)]
    for i in (0, 1):
      rail(
        ('Brake_' if i == 0 else 'Light') + k,
        [f(1, h * x, y - i * 0.029, 0.027) for t in steps(39) for x, y in [cubic(path, t)]],
        0.009,
        m['stop'],
        p,
      )
  else:
    lens(
      'Brake_' + k, p, f, 1, h * 0.591, 0.845, 0.17, 0.023, m['stop'], skew=0.03 * h, exp=0.52, lift=0.024
    )
    for i in range(6):
      lens(
        'Prism' + k + str(i),
        p,
        f,
        1,
        h * (0.442 + i * 0.056),
        0.795 + i * 0.009,
        0.019,
        0.012,
        m['run'],
        exp=0.47,
        lift=0.026,
      )
