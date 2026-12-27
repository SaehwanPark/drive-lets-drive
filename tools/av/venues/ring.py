"""Eifel. A span follows the top of the existing rail, measured from foot to foot.
A positive X extends out from the barrier, Z from 0 to 3. Trees and
seed heads use upright local axes. Everything is authored here in metres.
"""

from math import cos, sin, tau
from random import Random
from forms import Part

names = 'Stay Cap Shelter Rib Needle Bole Leaf Fringe Truss'.split()


def ground():
  # Thin stems in drifts. The roots are buried under the verge, tips
  # lean with the local wind. Colour rises towards the developing seed.
  p = Part('Fringe')
  r = Random(1734)
  for _ in range(19):
    x, z = r.uniform(-0.13, 0.13), r.uniform(0.07, 2.93)
    v = r.uniform(0.7, 1.33)
    for i in range(7):
      w = r.uniform(0.007, 0.024) * v
      a = tau * r.random()
      dx, dz = cos(a) * w, sin(a) * w
      h = v * r.uniform(0.113, 0.394)
      ux, uz = h * 0.33 * sin(a), h * (0.08 + 0.46 * cos(a))
      b = (x + ux, h, z + uz)
      tint = r.choice((0xAD9C46, 0xD6BA65, 0x98983E, 0x8B873B, 0x90A458))
      p.face([(x - dx, -0.068, z - dz), (x + dx, -0.068, z + dz), b], tint, shade=[0.22, 0.43, 1.11])
      if i == 0:
        p.face(
          [
            (b[0] - 0.013, h - 0.09, b[2]),
            (b[0] + 0.022, h - 0.09, b[2] + 0.004),
            (b[0] + 0.009, h + 0.025, b[2] + 0.032),
          ],
          0xE6CD82,
        )
    if r.random() < 0.28:
      x += 0.019
      h = 0.32 * v
      p.rod((x, -0.05, z), (x - 0.06, h, z - 0.038), 0.007, 0.004, 0x899643, 4)
      for k in range(5):
        a = k * tau / 5
        p.face(
          [
            (x - 0.06, h, z - 0.038),
            (x - 0.06 + cos(a) * 0.042, h + 0.027, z - 0.038 + sin(a) * 0.042),
            (x - 0.06 + cos(a + 0.7) * 0.045, h + 0.033, z - 0.038 + sin(a + 0.7) * 0.045),
          ],
          0xFFF9C5,
        )
  return p


def crown(conifer, spread):
  trunk, leaves = (Part(n) for n in (('Rib', 'Needle') if conifer else ('Bole', 'Leaf')))
  r = Random(824 if conifer else 263)
  bark = 0x493930 if conifer else 0x66503F
  h = 15.7 if conifer else 9.6
  trunk.rod((0, -3, 0), (0, h * 0.92, 0), 0.31, 0.072, bark, 9, caps=True)
  n = 47 if conifer else 24
  for k in range(n):
    u = k / n
    y = (0.19 + u * 0.71) * h
    a = k * 2.399 + r.uniform(-0.23, 0.24)
    d = (2.8 * (1 - u) ** 0.62 if conifer else 2.5 + 0.46 * sin(a * 3)) * r.uniform(0.73, 1.07)
    slope = (-0.23 if spread else 0.13) if conifer else r.uniform(0.44, 1.18)

    def at(t, angle=0, dy=0):
      return (cos(a + angle) * d * t, y + d * t * slope + dy, sin(a + angle) * d * t)

    trunk.rod(at(0), at(0.83), 0.052 if conifer else 0.121, 0.021, bark, 5)
    for m in (-1, 0, 1):
      phi = m * (0.28 if conifer else 0.48)
      mid = at(0.74, phi * 0.68)
      if m:
        trunk.rod(at(0.45), mid, 0.034, 0.012, bark, 4)
      tip = at(1.14, phi, r.uniform(-0.55, 0.38) if conifer else r.uniform(0.21, 1.05))
      tint = r.choice(
        (0x6C8E6E, 0x829C78, 0x90A588) if conifer else (0xC3BB64, 0xB1BA63, 0x98B954, 0xD3BC69)
      )
      shade = (0.59 + u * 0.72) * r.uniform(0.79, 1.12)
      width = r.uniform(1.05, 1.58) if conifer else r.uniform(2.1, 3.35)
      leaves.spray(at(0.21), tip, width, tint, r.uniform(-0.34, 0.3), shade)
      leaves.spray(at(0.27, phi * 0.62, -0.39), tip, width, tint, m * 0.36 + 1.21, shade)
  return trunk, leaves


def parts(method):
  finish = method in ('witness', 'glass')
  if finish:
    from corner import post, orchard
  if finish or method == 'larch':
    from lattice import steel, wood, lookout, sheaf
  elif method == 'orchard':
    from weave import steel, wood, lookout, sheaf
  else:
    raise ValueError(method)
  for i, p in enumerate(
    (
      steel(),
      wood(),
      post(method) if finish else lookout(),
      *crown(True, finish or method == 'larch'),
      *(orchard(method) if finish else crown(False, method == 'larch')),
      ground(),
      sheaf(),
    )
  ):
    yield p, ((i % 3) * 11, 0, (i // 3) * 11)
