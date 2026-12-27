"""Twin-scroll saloon, cast split spokes and wide rear pedestals."""

from math import tau
from importlib import import_module
from arches import focus, fin, HANDS
from running import running, blade
from fourdoor import preview, doors
from street import registration
from kit import block, sheet, rail
from surface import steps, mix


def cast(key, h, hub, r, w, m):
  for j in range(5):
    for a in (-1, 1):
      blade(
        'Fork' + key + str(2 * j + (a + 1) // 2),
        tau * j / 5,
        h,
        [
          (0.052, 0.071, 0.035, 0.028, a * 0.016),
          (0.121, 0.094, 0.034, 0.023, a * 0.033),
          (0.165, 0.095, 0.022, 0.024, a * 0.049),
          (r, 0.078, 0.025, 0.022, a * 0.066),
        ],
        m['trim'],
        hub,
        0.004,
      )


def duct(p, m, deck, high):
  # The throat has a rolled top and a distinct, recessed vertical face.
  rise = 0.113 if high else 0.079
  start = -1.729 if high else -1.594
  end = -0.986
  span = 0.314 if high else 0.368

  def edge(h, u, v):
    z = mix(start, end, v) + 0.077 * u**4 * (1 - v)
    x, y, z = deck(h, u * span * (1 - 0.07 * v), z)
    return x, y + rise * (1 - u**5) ** 0.68 * (1 - v) ** 1.46 + 0.001, z

  for h, k in HANDS:
    sheet('DuctRoof' + k, [[edge(h, u, v) for u in steps(24)] for v in steps(24)], m['coat'], p, flip=h > 0)
    top = [edge(h, u, 0) for u in steps(32)]
    lip = [(x, y - 0.009, z + 0.025) for x, y, z in top]
    sheet('Inner' + k, [top, lip], m['coat'], p, flip=h > 0)
    sheet(
      'Throat' + k,
      [lip, [(x, y - rise * (1 - u**5) ** 0.68, z + 0.025) for u, (x, y, z) in zip(steps(32), top)]],
      m['gasket'],
      p,
      flip=h < 0 if m.get('lined') else h > 0,
    )
    rail('Lip' + k, top, 0.0065, m['coat'], p)
    x, y, z = edge(h, 0.65, 0)
    block('Strake' + k, (x, y - 0.045, z + 0.028), (0.009, 0.072, 0.027), m['trim'], p, 0.003)


def wing(p, m, high):
  extent = 0.764 if high else 0.678
  a = (1.316 if m.get('lined') else 1.26) if high else 1.19
  for h, k in HANDS:
    # Leave a window between each support and the trunk.
    fin(
      'Foot' + k,
      h * (extent - 0.131),
      0.103,
      [
        (1.005, 1.749),
        (1.077, 1.786),
        (a - 0.012, 1.987),
        (a + 0.014, 2.154),
        (a - 0.031, 2.167),
        (1.092, 1.981),
        (1.042, 2.079),
        (1.009, 2.057),
      ],
      m['coat'],
      p,
      0.009,
    )
    fin(
      'Tip' + k,
      h * (extent - 0.043),
      0.077,
      [(a - 0.077, 1.924), (a + 0.013, 1.979), (a + 0.039, 2.171), (a - 0.023, 2.157)],
      m['coat'],
      p,
      0.012,
    )
  block('Foil', (0, a, 2.057), (extent * 2, 0.046, 0.219), m['coat'], p, 0.019, (-0.084, 0, 0))
  block('Tab', (0, a - 0.019, 2.165), (0.378, 0.022, 0.015), m['lacquer'], p, 0.006)


def assemble(spec, root, body, p, m, variant):
  m.update(mould=True, closure=True, blackPosts=True)
  running(spec, root, m, cast, (18, 18), studs=5, brakes=(0.163, 0.158))
  if variant in ('rampart', 'sweep'):
    panel, deck, f = import_module('awd_rally.' + variant).shape(spec, p, m)
    preview(p, m, f, 0.883, False)
    registration(p, m, 2.16, 0.72)
    doors(p, m, panel, 0.286, 1.339, -0.86, 0.904, belt_end=0.948)
    duct(p, m, deck, variant == 'rampart')
    wing(p, m, variant == 'rampart')
  else:
    from .finish import complete

    if variant in ('ramp', 'fold', 'split', 'flat'):
      from street import overhang

      complete(spec, body, p, m, 'net')
      overhang(spec, p, variant != 'fold')
      if variant in ('split', 'flat'):
        from .seams import crease

        crease(p, variant == 'split')
    else:
      complete(spec, body, p, m, variant)
  focus(p)
