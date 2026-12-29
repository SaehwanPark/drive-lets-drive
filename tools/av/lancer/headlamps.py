"""Faceted reflectors and clear ribbed lenses, plus the optional circular fog units."""

from math import cos, sin, tau

from kit import lathe, local, mount, rail, sheet
from mathutils import Vector

from .bonnet import front
from .dam import position
from .section import SIDES, glaze, mix, steps


def pivot(part, at):
  delta = Vector(local(at))
  part.location = delta
  for v in part.data.vertices:
    v.co -= delta
  part.data.update()


def bezel(s, u, v, d=0):
  x = mix(0.302 + 0.054 * v, 0.803 - 0.029 * v, u)
  y = 0.554 + v * (0.145 - 0.006 * u) + 0.004 * u
  z = (
    front(x)
    - 0.024 * (1 - v)
    + 0.004 * u * u
    - 0.004
    + (0.006 if u > 0.95 else 0) * (u - 0.95) * 20
  )
  return s * x, y, z + d


def capsule(root, m, s, key, signal):
  title = 'Flash' if signal else 'Road'
  x, y, w, h = (0.706, 0.625, 0.067, 0.053) if signal else (0.48, 0.625, 0.121, 0.054)
  z = front(x) - 0.008

  def point(u, v, d):
    return (s * u, v, front(u) + d - 0.009)

  # A rectangular aperture, clipped to the clear moulding at the ends.
  rings = []
  for r, depth in (
    (0.114, 0.073),
    (0.24, 0.064),
    (0.38, 0.058),
    (0.492, 0.049),
    (0.63, 0.036),
    (0.784, 0.028),
    (0.92, 0.012),
    (0.98, 0.006),
    (1, 0.011),
  ):
    path = []
    for j, a in enumerate(steps(0, tau, 48)[:-1]):
      dx, dy = cos(a), sin(a)
      f = 1 / max(abs(dx), abs(dy))
      f = mix(1, f, 0.69 * r)
      path.append(point(x + dx * r * f * w, y + dy * r * f * h, depth + (0.0036 if j % 2 else 0)))
    rings.append(path)
  sheet(title + 'Cup' + key, rings, m['reflector'], root, wrap=True, flip=s < 0, smooth=False)
  code = 'Signal_F' if signal else 'Head_'
  rad = 0.017 if signal else 0.023
  lamp = lathe(
    code + key,
    [(-0.008, 0.004), (-0.007, 0.013), (0.002, rad), (0.017, rad), (0.025, 0.014), (0.025, 0.003)],
    m['signal' if signal else 'head'],
    root,
    axis=2,
    center=(s * x, y, z + 0.016),
    steps=36,
  )
  lamp['optic'] = 'turn' if signal else 'low'
  if not signal:
    rail(
      'LampShield' + key,
      [point(x - 0.039, 0.583, 0.012), point(x - 0.023, 0.613, 0.006), point(x, 0.626, 0.004)],
      0.003,
      m['dark'],
      root,
    )
    lathe(
      'Deflector' + key,
      [(-0.001, 0.002), (0.001, 0.012), (0.004, 0.017), (0.007, 0.015), (0.003, 0.002)],
      m['foil'],
      root,
      axis=2,
      center=point(x, y, 0.001),
      steps=28,
    )
    lathe(
      'PilotLamp' + key,
      [(0, 0.003), (0.003, 0.012), (0.012, 0.013), (0.013, 0.004)],
      m['head'],
      root,
      axis=2,
      center=point(0.608, 0.61, 0.008),
      steps=26,
    )


def build_head(root, m, s, key):
  vs = steps(0, 1, 12)
  us = steps(0, 1, 28)
  # The housing reaches behind both independent light sources.
  for j, d in enumerate((0.104, 0.101)):
    shade = 'liner' if j == 0 else 'dark'
    sheet(
      'Bucket' + key + str(j),
      [[bezel(s, u, v, d) for u in us] for v in vs],
      m[shade],
      root,
      flip=s > 0,
    )
  for j, edge in enumerate(
    (
      [(u, 0) for u in us],
      [(1, v) for v in vs],
      [(u, 1) for u in us[::-1]],
      [(0, v) for v in vs[::-1]],
    )
  ):
    path = [[bezel(s, u, v, d) for u, v in edge] for d in (-0.004, 0.001, 0.02, 0.10)]
    sheet('HeadRim' + key + str(j), path, m['rim'], root, flip=s < 0)
    rail('Seal' + key + str(j), path[0], 0.0055, m['gasket'], root, steps=8)
  capsule(root, m, s, key, False)
  capsule(root, m, s, key, True)
  for j, a in enumerate((0.608, 0.629)):
    path = [(s * a, y, front(a) - 0.011) for y in steps(0.558, 0.692, 7)]
    rail('Divider' + key + str(j), path, 0.004, m['rim'], root, steps=7)
  sheet(
    'Crystal' + key,
    [[bezel(s, u, v, -0.007 - 0.004 * (1 - (2 * v - 1) ** 2)) for u in us] for v in vs],
    m['crystal'],
    root,
    flip=s > 0,
  )
  for j in range(22):
    x = 0.636 + j * 0.0063
    path = [(s * x, y, front(x) - 0.003) for y in steps(0.568, 0.688, 4)]
    rail('Vertical' + key + str(j), path, 0.0016, m['prism'], root, steps=5)
  for j in range(4):
    rail(
      'Flute' + key + str(j),
      [bezel(s, u, 0.058 + j * 0.045, 0.006) for u in steps(0.026, 0.604, 12)],
      0.0013,
      m['prism'],
      root,
      steps=5,
    )
  # Close the return from the last 30 mm of the hood to the corner lens.
  edge = [bezel(s, 1, v) for v in vs]
  sheet(
    'ReturnLamp' + key,
    [[p, (s * (0.804 - 0.033 * v), p[1], -1.931)] for p, v in zip(edge, vs)],
    m['rim'],
    root,
    flip=s > 0,
  )


def auxiliary(root, m, s, key):
  x, y, z = position(s, 0.674, 0.395, 0.048)
  base = (x, y, z)
  lathe(
    'BarrelLamp' + key,
    [
      (-0.023, 0.088),
      (-0.019, 0.092),
      (0.059, 0.092),
      (0.078, 0.048),
      (0.017, 0.04),
      (-0.02, 0.063),
    ],
    m['seal'],
    root,
    center=base,
    axis=2,
  )
  lathe(
    'FogRim' + key,
    [
      (-0.02, 0.058),
      (-0.018, 0.065),
      (-0.014, 0.071),
      (0.001, 0.071),
      (0.04, 0.042),
      (0.046, 0.008),
      (0.039, 0.006),
      (0.002, 0.052),
    ],
    m['foil'],
    root,
    center=base,
    axis=2,
  )
  lathe(
    'Fog' + key,
    [(-0.018, 0.002), (-0.013, 0.035), (-0.009, 0.055), (0.024, 0.032), (0.026, 0.004)],
    m['reflector'],
    root,
    center=base,
    axis=2,
  )
  lathe(
    'FogGlass' + key,
    [(-0.024, 0.0004), (-0.021, 0.042), (-0.019, 0.056), (-0.017, 0.056), (-0.022, 0.001)],
    m['crystal'],
    root,
    center=base,
    axis=2,
  )
  for i in range(-7, 8):
    dx = i * 0.0068
    dh = (0.054**2 - dx**2) ** 0.5
    rail(
      'FogRib' + key + str(i),
      [(x + dx, y + dy, z - 0.019) for dy in (-dh, dh)],
      0.0014,
      m['prism'],
      root,
      steps=5,
    )


def build(waist, m):
  m.update(
    crystal=glaze('ClearShield', 0xC6D6E3, 0.226, 0.097, 0.29),
    prism=glaze('Prism', 0xC2C9D2, 0.62, 0.11, 0.61),
  )
  root = mount('Optics', parent=waist)
  for key, s in SIDES:
    build_head(root, m, s, key)
    auxiliary(root, m, s, key)
