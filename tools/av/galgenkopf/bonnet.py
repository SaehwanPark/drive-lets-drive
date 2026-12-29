"""Two crescent outlets, with four flow dividers crossing each ramp."""

from flugplatz.form import pair
from meuspath.form import ease, run, seam, skin

from .section import centre, steps


def panel(z, t):
  # Bow the cross-car edges into the moving air.
  lead = ease(-1684, -1430, z)
  trail = ease(-1020, -1430, z)
  return z + 127 * t * t * min(lead, trail)


def bonnet(front, m):
  for s, k in pair():
    zs = [z for z in steps(-1684, -1268, -1020, -1430) if -1840 <= z <= -1020]

    # Keep outer edge on the fender root. Bow only the internal cuts.
    def bend(z, t, side=s):
      return centre(side, panel(z, t), t)

    fractions = [*run(0, 0.889, 14), 0.921, 0.963, 1]
    skin(
      'Bow' + k,
      [[centre(s, z, t) for t in fractions] for z in zs if z <= -1684],
      m['coat'],
      front,
      flip=s > 0,
    )
    skin(
      'Cowl' + k,
      [[centre(s, z, t) for t in fractions] for z in steps(-1020) if -1020 <= z <= -908],
      m['coat'],
      front,
      flip=s > 0,
    )
    for i, (lo, hi) in enumerate([(-1684, -1430), (-1430, -1020)]):
      tag = k + str(i)

      def point(z, t, delta=0, start=lo, end=hi):
        f = (z - start) / (end - start)
        x1, y1, v1 = bend(z, t)
        return x1, y1 - 96 * f**1.85 * (1 - 0.67 * t**6) + delta, v1

      # The first and last boundaries land on the painted bridge.
      skin(
        'AirRamp' + tag,
        [[point(z, t) for t in fractions] for z in run(lo, hi, 13)],
        m['carbon'],
        front,
        both=True,
      )
      skin(
        'Cooler' + tag,
        [[point(hi, t) for t in fractions], [bend(hi, t) for t in fractions]],
        m['under'],
        front,
        both=True,
      )
      for side in range(2):
        t = 0.204 + side * 0.188
        blade = []
        for f in run(0.081, 0.977, 13):
          z = lo + (hi - lo) * f
          x, y, v = point(z, t)
          upper = bend(z, t)[1] + (6 if side else 9) * ease(0.05, 0.69, f)
          blade.append(
            [(x - s * 2, y - 1, v), (x - s, upper, v), (x + s, upper, v), (x + s * 2, y - 1, v)]
          )
        skin('Guide' + tag + str(side), blade, m['tray'], front, both=True)
      skin(
        'ShoulderWall' + tag,
        [[point(z, 1), bend(z, 1)] for z in run(lo + 0.4, hi, 13)],
        m['tray'],
        front,
        both=True,
      )
    # The apron widens gently into the forward cooler outlet.
    toe = []
    for w in run(0, 1, 6):
      row = []
      for t in run(0, 0.999, 22):
        z = -1684 - (1 - w) * (164 - 151 * t * t)
        x, y, q = centre(s, z, t)
        row.append((x, y + 1.25, q))
      toe.append(row)
    skin('NoseDuct' + k, toe, m['carbon'], front, flip=s > 0)
    seam('HoodJoin' + k, [centre(s, z, 1) for z in zs if z >= -1684], 1.82, m['gasket'], front)
