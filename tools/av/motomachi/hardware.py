"""Recessed pulls, fuel flap, aerial and front wing repeaters."""

from kit import lathe, mount, rail, sheet
from profiles import closed, oval

from .shoulders import outline, point


def pull(node, key, s, m):
  z = outline(0.739)[1] - 0.14
  x, y, _ = point(s, z, 0.739)
  mount('PullPoint' + key, (x + s * 0.018, y, z), node)

  def surface(u, v, h):
    a, b, c = point(s, z + 0.132 * u, 0.737 + 0.034 * v)
    return a + s * h, b, c

  sheet(
    'Opener' + key,
    [
      [surface(u * r, v * r, d) for u, v in oval(48, 0.728)]
      for r, d in [(1, 0.0004), (0.984, 0.004), (0.825, 0.006), (0.549, 0.004), (0.009, 0.005)]
    ],
    m['coat'],
    node,
    wrap=True,
    flip=s > 0,
  )
  sheet(
    'OpenerBowl' + key,
    [
      [surface(-0.18 + 0.764 * u * r, 0.106 + 0.79 * v * r, d) for u, v in oval(44, 0.817)]
      for r, d in [(1, 0.007), (0.907, 0.008), (0.75, 0.007), (0.01, 0.006)]
    ],
    m['temper'],
    node,
    wrap=True,
    flip=s > 0,
  )
  rail(
    'HandleSeam' + key,
    [surface(u, v, 0.001) for u, v in oval(56, 0.719) + [(1, 0)]],
    0.00178,
    m['gasket'],
    node,
    steps=6,
  )
  closed(
    'Handle' + key,
    [
      [(x + s * (d + 0.006 * u), y - 0.006 + 0.0127 * v, z + t) for u, v in oval(14, 0.644)]
      for t, d in [
        (-0.121, 0.006),
        (-0.105, 0.016),
        (-0.068, 0.019),
        (0.008, 0.0185),
        (0.039, 0.016),
        (0.055, 0.009),
      ]
    ],
    m['coat'],
    node,
  )
  lathe(
    'BarrelLock' + key,
    [(s * a, b) for a, b in [(0.001, 0.003), (0.005, 0.014), (0.011, 0.012), (0.012, 0.001)]],
    m['rim'],
    node,
    center=(x, y, z + 0.087),
    steps=24,
  )
  rail(
    'Keyway' + key,
    [(x + s * 0.0121, y + dy, z + 0.087) for dy in [-0.007, 0.007]],
    0.0023,
    m['gasket'],
    node,
  )


def build(frame, doors, m):
  for key, s in [('L', -1), ('R', 1)]:
    pull(doors[key], key, s, m)
    for label, mat, size, out in [
      ('Inset', 'dark', 0.032, 0.001),
      ('Blinker', 'signal', 0.028, 0.003),
    ]:
      shape = oval(28, 0.487)
      rows = []
      for k, d in [(1, out), (0.898, out + 0.003), (0.776, out + 0.005), (0.03, out + 0.007)]:
        row = []
        for a, b in shape:
          x, y, z = point(s, -0.856 + k * size * a, 0.709 + 0.016 * k * b)
          row.append((x + s * d, y, z))
        rows.append(row)
      sheet(label + key, rows, m[mat], frame, wrap=True, flip=s > 0)
  panel = [point(1, 1.814 + 0.101 * u, 0.718 + 0.091 * v, True) for u, v in oval(48, 0.376)]
  rail('TankFlap', panel + [panel[0]], 0.00217, m['gasket'], frame)
  lathe(
    'AerialSocket',
    [(0.914, 0.001), (0.917, 0.03), (0.943, 0.022), (0.948, 0.003)],
    m['rubber'],
    frame,
    axis=1,
    center=(0.746, 0, 1.693),
    steps=28,
  )
  rail(
    'Aerial',
    [(0.746, 0.943, 1.693), (0.748, 1.052, 1.711), (0.752, 1.23, 1.74)],
    0.0024,
    m['steel'],
    frame,
    steps=8,
  )
