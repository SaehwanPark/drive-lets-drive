"""Wheel travel envelope and cockpit sighting references."""

from kit import rail, sheet, block
from surface import steps
from arches import HANDS
from .forms import pod
from math import sin, pi


def rim(z, base, narrow):
  d = min(abs(z + 1.385), abs(z - 1.465))
  if narrow:
    # Round shoulder at full bump, transition to a vertical cut at the sill.
    if d < 0.407:
      return 0.398 + 0.377 * (1 - (d / 0.407) ** 2.36) ** (1 / 2.36)
    return base + (0.398 - base) * max(0, 1 - (d - 0.407) / 0.018)
  if d < 0.411:
    return 0.38 + 0.397 * (1 - (d / 0.411) ** 2) ** 0.5
  return base + (0.38 - base) * max(0, 1 - (d - 0.411) / 0.023)


def liner(label, h, z, width, p, m, narrow):
  edge = []
  for t in steps(92, -pi / 2, pi / 2):
    v = z + (0.406 if narrow else 0.409) * sin(t)
    x = width(v) - 0.0055
    y = rim(v, 0.125, narrow) - 0.001
    edge.append((h * x, y, v))
  sheet('Well' + label, [[a, (a[0] - h * 0.314, a[1], a[2])] for a in edge], m['liner'], p, flip=h > 0)
  rail('Welt' + label, edge, 0.004, m['seal'], p)


def shroud(spec, p, m, variant, surface):
  # The external shell is culled in the driver's view. Carry the sighting tips into that view.
  x = -spec['cameras']['Eye'][0]
  if variant == 'pan':
    from .forms import solid

    def sample(z):
      return [
        (a + x, b - spec['ride'] - spec['cameras']['Eye'][1], c - spec['cameras']['Eye'][2])
        for a, b, c in surface(z)
      ]

    solid('Bonnet', [sample(z) for z in steps(171, -2.502, -0.654)], m['coat'], p, divided=True)
  if variant == 'sill':
    pod(
      'Guard',
      [
        (-1.959, x, 0.711, -0.426, 0.066),
        (-1.492, x, 0.893, -0.374, 0.13),
        (-1.221, x, 0.992, -0.329, 0.127),
        (-0.79, x, 0.857, -0.324, 0.105),
      ],
      m['coat'],
      p,
      0.34,
    )
  if variant in ('pan', 'sill'):
    rail(
      'CowlSeal',
      [(x + a, -0.226 + 0.044 * abs(a), -0.894 + 0.352 * a * a) for a in steps(41, -0.711, 0.711)],
      0.011,
      m['seal'],
      p,
    )
    rail(
      'Wiper',
      [
        (x + a, y, z)
        for a, y, z in [(0.262, -0.231, -0.781), (0.143, -0.207, -0.863), (-0.152, -0.205, -0.895)]
      ],
      0.005,
      m['seat'],
      p,
    )
    rail(
      'BladeRubber',
      [(x + a, -0.202 + 0.014 * abs(a), -0.904 + 0.256 * a * a) for a in steps(11, -0.398, 0.136)],
      0.005,
      m['satin'],
      p,
    )
  for h, k in HANDS:
    u = x + h * 0.906
    if variant != 'pan':
      pod(
        'Sight' + k,
        [
          (-2.074, u, 0.146, -0.269, 0.055),
          (-1.761, u, 0.208, -0.149, 0.108),
          (-1.442, u, 0.246, -0.13, 0.132),
          (-1.196, u, 0.224, -0.166, 0.121),
          (-0.821, u, 0.179, -0.273, 0.067),
          (-0.513, u, 0.109, -0.333, 0.066),
        ],
        m['coat'],
        p,
        0.728,
      )
    block('Rearview' + k, (x + h * 0.648, -0.083, -0.449), (0.148, 0.064, 0.086), m['carbon'], p, 0.028)
    block('DarkLens' + k, (x + h * 0.648, -0.08, -0.405), (0.132, 0.047, 0.009), m['lens'], p, 0.003)
    rail(
      'MirrorStem' + k,
      [(x + h * 0.458, -0.264, -0.537), (x + h * 0.57, -0.097, -0.448), (x + h * 0.644, -0.089, -0.446)],
      0.012,
      m['black'],
      p,
    )
  block('SightSill', (x, -0.287, -0.878), (1.648, 0.103, 0.383), m['hide'], p, 0.046)
