"""Arc across the four frameless sashes and laminated windshields."""

from math import pi, sin, sqrt

from kit import mount, rail, sheet

from .metal import SIDES, mix, steps
from .quarters import CUT, POST, brow, edge


def post(t):
  return POST - 0.053 * t


def rake(front, t):
  if front:
    return mix(CUT, 0.019, t) - 0.024 * sin(pi * t)
  return mix(1.549, 0.724, t) + 0.035 * sin(pi * t)


def width(z, t):
  q = (z - 0.371) / 0.46
  return mix(edge(z), 0.632 - 0.016 * q * q, t) + 0.022 * sin(pi * t)


def height(z, t):
  return mix(brow(z), 1.364 - 0.012 * ((z - 0.369) / 0.355) ** 2, t) + 0.022 * sin(pi * t)


def outer(s, z, t, d=0):
  return s * (width(z, t) + d), height(z, t), z


def glass(s, front, u, t, d=0):
  a, b = rake(front, t), post(t)
  return outer(s, mix(a, b, u) if front else mix(b, a, u), t, d)


def limits(front, t):
  lo = 1 - sqrt(max(0, 1 - min(1, max(0, (0.107 - t) / 0.079)) ** 2))
  hi = 1 - sqrt(max(0, 1 - min(1, max(0, (t - 0.83) / 0.108)) ** 2))
  near = 0.017 if front else 0.027
  outside = (0.083 + 0.014 * t) if front else 0.236 - 0.028 * t
  return (
    (outside + 0.026 * lo + 0.111 * hi, 1 - near - 0.018 * lo - 0.033 * hi)
    if front
    else (near + 0.016 * lo + 0.031 * hi, 1 - outside - 0.085 * lo - 0.096 * hi)
  )


def apertures(roof, doors, chassis, m):
  for s, key in SIDES:
    for front, letter in ((True, 'Front'), (False, 'Back')):
      name = letter + key
      frame = mount(name + 'Ring', parent=roof)
      window = doors[key] if front else mount('RearGlass' + key, parent=chassis)
      rows = []
      border_a = []
      border_b = []
      left = []
      right = []
      for t in sorted(
        set(
          steps(0.028, 0.938, 27)
          + [0.029, 0.031, 0.039, 0.072, 0.87, 0.911, 0.925, 0.933, 0.936, 0.937]
        )
      ):
        lo, hi = limits(front, t)
        pp = [glass(s, front, u, t, -0.0047) for u in steps(lo, hi, 17)]
        rows.append(pp)
        left.append(glass(s, front, lo, t, 0.0005))
        right.append(glass(s, front, hi, t, 0.0005))
        border_a.append([glass(s, front, u, t, 0.001) for u in steps(0, lo, 9)])
        border_b.append([glass(s, front, u, t, 0.001) for u in steps(hi, 1, 9)])
      sheet('Side pane' + name, rows, m['side'], window, flip=s > 0)
      for line, rows2, tag, paint in (
        (left, border_a, 'A', front),
        (right, border_b, 'B', not front),
      ):
        rail('Channel' + tag + name, line, 0.009, m['cord'], frame)
        rail(
          'Fillet' + tag + name,
          [(x + s * 0.006, y + 0.001, z) for x, y, z in line],
          0.0025,
          m['sill'],
          frame,
          steps=6,
        )
        sheet('Outer post' + tag + name, rows2, m['coat' if paint else 'cord'], frame, flip=s > 0)
        sheet(
          'Inner post' + tag + name,
          [[(x - s * 0.016, y, z) for x, y, z in row] for row in rows2],
          m['vinyl'],
          frame,
          flip=s < 0,
        )
      for t, surround, letter2 in ((0.028, 0, 'Foot'), (0.938, 1, 'Header')):
        rail(
          'Gasket' + letter2 + name,
          [glass(s, front, u, t, 0.001) for u in steps(*limits(front, t), 24)],
          0.008,
          m['cord'],
          frame,
        )
        sheet(
          letter2 + name,
          [
            [glass(s, front, u, h) for u in steps(0, 1, 27)]
            for h in steps(min(t, surround), max(t, surround), 4)
          ],
          m['cord' if not surround else 'coat'],
          window if not surround else frame,
          flip=s > 0,
        )
      rail(
        'Rain bead' + name,
        [glass(s, front, u, 0.97, 0.004) for u in steps(0, 1, 23)],
        0.004,
        m['deep'],
        frame,
      )
      rail(
        'Sweep' + name,
        [glass(s, front, u, 0.014, 0.002) for u in steps(0, 1, 23)],
        0.007,
        m['sill'],
        window,
      )
    rail(
      'B post' + key,
      [outer(s, post(t), t, -0.027) for t in steps(0, 1, 26)],
      0.029,
      m['vinyl'],
      roof,
      steps=14,
    )
    rail(
      'Corner' + key,
      [outer(s, rake(False, t), t, -0.017) for t in steps(0, 1, 34)],
      0.022,
      m['deep'],
      roof,
    )
    rail(
      'Rubber' + key,
      [outer(s, rake(True, t), t, -0.011) for t in steps(0, 1, 32)],
      0.013,
      m['cord'],
      roof,
    )


def crown(u, t):
  z = mix(0.019, 0.724, t)
  a = 1 - u * u
  bow = mix(-0.164, 0.153, t)
  return width(z, 1) * u, height(z, 1) + 0.041 * a, z + bow * a


def span(front, u, t):
  z = rake(front, t)
  a = 1 - u * u
  inset = mix(-0.193, -0.164, t) if front else mix(0.096, 0.153, t)
  lift = mix(0.017, 0.041, t) if front else mix(0.024, 0.041, t)
  return u * width(z, t), height(z, t) + lift * a, z + inset * a


def deckglass(roof, front, m):
  name = 'Screen' if front else 'Backlight'
  zone = mount(name, parent=roof)
  us = steps(-1, 1, 44)
  ts = steps(0, 1, 31)

  def point(u, t, d):
    x, y, z = span(front, u, t)
    return x, y + d * 0.69, z + d * (-0.724 if front else 0.724)

  sheet(
    name + ' laminate',
    [[point(u, t, 0) for u in us] for t in ts],
    m['windscreen' if front else 'back'],
    zone,
    flip=front,
  )
  for t, sym in ((0, 'Base'), (1, 'Edge')):
    rail(name + sym, [point(u, t, 0.0007) for u in us], 0.0107, m['cord'], zone)
    band = steps(0, 0.041, 3) if t == 0 else steps(0.956, 1, 4)
    sheet(
      name + sym + ' frit',
      [[point(u, q, -0.0016) for u in us] for q in band],
      m['cord'],
      zone,
      flip=front,
    )
  for s, key in SIDES:
    rail(name + ' drip' + key, [point(s, t, 0.002) for t in ts], 0.009, m['cord'], zone)
    sheet(
      name + ' frit' + key,
      [[point(s * u, t, -0.002) for u in steps(0.975, 1, 4)] for t in ts],
      m['cord'],
      zone,
      flip=(s > 0) == front,
    )
    rail(
      name + ' edge' + key,
      [point(s * 0.956, t, -0.014) for t in ts],
      0.023 if front else 0.032,
      m['vinyl'],
      roof,
    )
  if not front:
    for i, t in enumerate(steps(0.156, 0.876, 13)):
      rail(
        'Rear filament' + str(i),
        [point(u, t, -0.0012) for u in steps(-0.946, 0.946, 30)],
        0.00059,
        m['steel'],
        zone,
        steps=5,
      )
    for s, k in SIDES:
      rail(
        'Terminal' + k, [point(s * 0.946, t, -0.0013) for t in ts[3:-2]], 0.0024, m['dark'], zone
      )
  else:
    sheet(
      'Blue cut',
      [[point(u, t, -0.001) for u in us] for t in [0.892, 0.934, 0.955]],
      m['neutral'],
      zone,
      flip=True,
    )


def canopy(waist, doors, m):
  roof = mount('RoofFrame', parent=waist)
  sheet(
    'Roof skin',
    [[crown(u, t) for u in steps(-1, 1, 40)] for t in steps(0, 1, 20)],
    m['coat'],
    roof,
    flip=True,
  )
  for s, key in SIDES:
    rail('Weather' + key, [crown(0.957 * s, t) for t in steps(0, 1, 20)], 0.004, m['deep'], roof)
  apertures(roof, doors, waist, m)
  for front in (True, False):
    deckglass(roof, front, m)
