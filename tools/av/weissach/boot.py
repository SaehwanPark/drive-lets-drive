"""Low aluminium lid with an intake below the screen and two fading press lines."""

from math import exp

from kit import mount, rail, sheet
from profiles import mix, samples, smooth

from .press import edge, nose


def divider(x):
  v = abs(x) / 0.85
  return 0.534, -2.075 + 0.048 * v * v + 0.070 * v**10


def bonnet(z):
  w, h = edge(z)
  return w, h if z >= nose else mix(divider(w)[0], h, (z - divider(w)[1]) / (nose - divider(w)[1]))


def slope(x, z):
  width, h = bonnet(z)
  vent = 0.26 + 0.029 * (z + 0.866)
  near = smooth((z + 1.375) / 0.548)
  rebate = (
    0.013
    * smooth((z + 0.919) / 0.041)
    * (1 - smooth((z + 0.841) / 0.024))
    * (1 - smooth((abs(x) - vent + 0.007) / 0.025))
  )
  crease = (
    0.0093
    * exp(-(((abs(x) - vent - 0.018) / 0.013) ** 2))
    * near
    * (1 - smooth((z + 0.862) / 0.084))
  )
  return (
    h
    + 0.022 * (1 - (x / width) ** 2) * (0.47 + 0.53 * smooth((z + 2.06) / 0.443))
    + crease
    - rebate
  )


def vent(parent, m):
  rows = []
  for z in samples(-0.876, -0.84, 4):
    w = 0.259 + 0.21 * (z + 0.876)
    rows.append([(x, slope(x, z) + 0.002, z) for x in samples(-w, w, 38)])
  sheet('Plenum', rows, m['liner'], parent, flip=True)
  for i, z in enumerate((-0.871, -0.861, -0.85)):
    rail(
      'Louvre' + str(i),
      [(x, slope(x, z) + 0.003, z) for x in samples(-0.255, 0.255, 20)],
      0.0014,
      m['lug'],
      parent,
      steps=6,
    )
  for i, x in enumerate((-0.22, -0.093, 0.093, 0.22)):
    rail(
      'Brace' + str(i),
      [(x, slope(x, z) + 0.003, z) for z in samples(-0.875, -0.843, 5)],
      0.002,
      m['gasket'],
      parent,
      steps=7,
    )


def lid(parent, m):
  rows = []
  for t in samples(0, 1, 5)[:-1]:
    row = []
    for x in samples(-0.482, 0.482, 68):
      h, z = divider(x)
      u = mix(z, nose, t)
      row.append((x, mix(h, slope(x, nose), t), u))
    rows.append(row)
  # Terminate on the bowed screen seal, leaving a clear skin inside the front glass.
  for z in samples(nose, -0.661, 122):
    row = []
    for u in samples(-1, 1, 68):
      s = smooth((z + 0.956) / 0.295)
      stop = -0.77 + 0.124 * u * u
      rear = z + (stop + 0.661) * s
      x = u * edge(rear)[0]
      j = 1 - u * u
      sill = 0.854 + 0.006 * (0.37 * j + 0.63 * (1 - u**8))
      row.append((x, mix(slope(x, rear), sill, smooth((z + 0.741) / 0.08)), rear))
    rows.append(row)
  sheet('FrontLid', rows, m['coat'], parent, flip=True)
  for s, k in ((-1, 'L'), (1, 'R')):
    rail(
      'LidGap' + k, [row[-1 if s > 0 else 0] for row in rows], 0.00285, m['gasket'], parent, steps=7
    )
  rail(
    'CowlLine',
    [(x, slope(x, -0.805) + 0.0008, -0.805 + 0.022 * x * x) for x in samples(-0.668, 0.668, 48)],
    0.0025,
    m['seal'],
    parent,
  )
  vent(parent, m)


def inner(body, spec):
  eye = spec['cameras']['Eye']
  origin = [eye[0], eye[1] + spec['ride'], eye[2]]
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  surround = mount('DriverSurround', [-v for v in origin], cabin)
  trim = mount('InnerTrim', [-v for v in origin], cabin)
  return cabin, surround, trim, origin
