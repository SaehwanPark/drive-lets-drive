"""A shallow centre pressing between the flush corner lamps and a drop gate."""

from math import pi
from kit import block, rail, lathe, material
from surface import steps
from arches import HANDS
from interior import cabin, vent
from street import stitch, mirrors, barrel, registration, wiper
from .brow import shape


def cockpit(spec, p, m, c, w, tall):
  grey = material('Storm', 0x414B55, 0.58)
  block('PaddedRail', (c, -0.382, -0.761), (w * 2, 0.192, 0.346), m['seat'], p, 0.053)
  block('GloveBox', (c + 0.387, -0.518, -0.68), (0.568, 0.204, 0.238), grey, p, 0.062)
  block('Pull', (c + 0.328, -0.467, -0.556), (0.112, 0.023, 0.012), m['gasket'], p, 0.005)
  block('Radios', (c, -0.5, -0.64), (0.237, 0.268, 0.156), m['trim'], p, 0.028)
  block('Bin', (c, -0.508, -0.555), (0.19, 0.068, 0.021), m['gasket'], p, 0.01)
  block('Cassette', (c, -0.495, -0.544), (0.132, 0.009, 0.006), m['dark'], p, 0.002)
  for i in range(5):
    block('Tune' + str(i), (c + (i - 2) * 0.03, -0.524, -0.542), (0.024, 0.008, 0.007), m['trim'], p, 0.002)
  vent('Centre', p, m, c + 0.013, -0.347, -0.605, 0.205, 0.076)
  vent('Left', p, m, c - w + 0.128, -0.346, -0.608, 0.116, 0.064)
  vent('Far', p, m, c + w - 0.13, -0.346, -0.608, 0.14, 0.068)
  block('Pod', (0, -0.291, -0.677), (0.398, 0.189, 0.167), m['liner'], p, 0.056, (-0.19, 0, 0))
  block('Shadow', (0, -0.287, -0.597), (0.34, 0.15, 0.019), m['gasket'], p, 0.009, (-0.19, 0, 0))
  if tall:
    block('Binnacle', (0, -0.201, -0.663), (0.387, 0.036, 0.23), grey, p, 0.017, (0.032, 0, 0))
  else:
    path = [
      (x, -0.194 - 0.081 * (x / 0.214) ** 4, -0.575 - 0.039 * (x / 0.216) ** 2)
      for x in steps(41, -0.215, 0.215)
    ]
    rail('Arc', path, 0.014, grey, p, steps=20)
    rail('Seam', [(x, y - 0.009, z + 0.011) for x, y, z in path], 0.002, m['trim'], p)
  for i in range(3):
    lathe(
      'Slider' + str(i),
      [(-0.006, 0.001), (-0.006, 0.019), (0.014, 0.017), (0.016, 0.001)],
      m['dark'],
      p,
      axis=2,
      center=(c + (i - 1) * 0.066, -0.431, -0.558),
    )


def common(p, m, panel, deck):
  smooth = m.get('round')
  for h, k in HANDS:
    stitch(
      'Door' + k,
      panel,
      p,
      m,
      h,
      [
        (0.803, -0.785),
        (0.766, -0.828),
        (0.686, -0.853),
        (0.183, -0.846),
        (0.174, -0.786),
        (0.177, 0.56),
        (0.189, 0.618),
        (0.71, 0.656),
        (0.851, 0.643),
      ],
    )
    stitch(
      'Strip' + k, panel, p, m, h, [(0.449, -0.943), (0.458, -0.2), (0.472, 0.856)], 0.017, 'seal', 0.004
    )
    stitch('Rocker' + k, panel, p, m, h, [(0.155, -0.924), (0.152, 0.856)], 0.021, 'dark', 0.009)
    block('Recess' + k, panel(h, 0.769, 0.482, 0.007), (0.022, 0.057, 0.187), m['seal'], p, 0.009)
    block('Grip' + k, panel(h, 0.776, 0.481, 0.019), (0.02, 0.024, 0.159), m['coat'], p, 0.009)
    block('Marker' + k, panel(h, 0.632, -0.884, 0.004), (0.018, 0.043, 0.084), m['pin'], p, 0.008)
    rail(
      'FenderLine' + k,
      [deck(h, 0.633 + 0.106 * t, -2.057 + 1.219 * t, 0.001) for t in steps(43)],
      0.0031,
      m['seal'],
      p,
    )
    mirrors(p, m, h, k, 0.885, 0.925, -0.537, 0.93, 'trim')
  if smooth:
    from street import silencer

    silencer(p, m, 0.559, 0.181, 2.114, 0.046)
  else:
    barrel('Outlet', p, m, 0.565, 0.152, 2.116, 0.048)
  a = 0.022 if m.get('tuck') == 'crop' else 0
  wiper(p, m, 'Rear', (-0.406, 1.09, 1.805 - a), (-0.154, 1.024, 1.866 - a), (0.012, 0.95, 1.925 - a))
  for j, h in enumerate([-1, 1]):
    if smooth:
      a = h * 0.291
      wiper(p, m, str(j), (a - 0.272, 0.883, -0.849), (a, 0.894, -0.846), (a + 0.187, 0.857, -0.9))
    else:
      wiper(
        p,
        m,
        str(j),
        (h * 0.318 - 0.294, 0.967, -0.734),
        (h * 0.318, 0.943, -0.772),
        (h * 0.318 + 0.222, 0.836, -0.92),
      )
  for j in [-1, 1]:
    block(
      'Bridge' + str(j),
      (j * 0.572, 1.332, 1.513),
      (0.071, 0.064, 0.171),
      m['seal'],
      p,
      0.022,
      (-0.319, 0, 0),
    )
  block('HatchCap', (0, 1.367, 1.547), (1.261, 0.047, 0.139), m['coat'], p, 0.023, (-0.141, 0, 0))
  block('ThirdStop', (0, 1.353, 1.616), (0.419, 0.023, 0.016), m['stop'], p, 0.007)
  registration(p, m, 2.018, 0.726)
  block('Handle', (0, 0.836, 2.009), (0.22, 0.031, 0.03), m['trim'], p, 0.012)


def complete(spec, body, p, m, variant):
  from importlib import import_module

  m['closure'] = True
  m['round'] = variant not in ('satin', 'crystal')
  m['lens'] = variant if variant in ('corner', 'inlay') else ''
  if m['lens']:
    variant = 'lip'
  if variant in ('crease', 'lip'):
    m['tuck'] = 'crop' if variant == 'lip' else 'drop'
  panel, deck, face = shape(spec, p, m)
  common(p, m, panel, deck)
  part = import_module('ff_compact.' + ('pearl' if m.get('tuck') else variant))
  part.build(p, m, face, panel)
  if m['round']:
    from street import Surround, column

    panel = lambda *a: cockpit(*a, False)
    inset = part.inset
    spokes = (-0.194, pi + 0.194, 1.354 * pi, 1.646 * pi) if inset else (0.036, pi - 0.036, 1.5 * pi)
    if m.get('tuck'):
      spokes = (
        (-0.588, pi + 0.588, 1.5 * pi) if variant == 'lip' else (-0.418, pi + 0.418, 1.322 * pi, 1.678 * pi)
      )
    group = cabin(spec, body, m, panel, 'reach', spokes, Surround(1.04, 'fabric'))
    column(group, 0.474 if inset else 0.426, 0.335 if inset else 0.329)
  else:
    cabin(
      spec, body, m, lambda *a: cockpit(*a, part.shelf), 'reach', (0.06, pi - 0.06, pi * 1.32, pi * 1.68)
    )
