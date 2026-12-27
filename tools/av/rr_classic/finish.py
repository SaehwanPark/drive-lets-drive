"""Slotted engine hatch, short upright screen and the driver's central rev counter."""

from math import pi, cos, sin
from kit import block, rail, lathe, material
from surface import steps
from arches import HANDS
from street import stitch, mirrors, wiper, barrel
from interior import cabin, vent
from .torches import shape


def panel(spec, p, m, c, w, ring):
  hide = material('Midnight', 0x2F2835, 0.57)
  panel = material('DashInsert', 0x705174, 0.81)
  block('PaddedEdge', (c, -0.351, -0.744), (w * 2, 0.155, 0.301), m['seat'], p, 0.059)
  block('KneeRoll', (c, -0.503, -0.704), (w * 2, 0.186, 0.206), hide, p, 0.041)
  block('Band', (c, -0.395, -0.577), (w * 2, 0.043, 0.055), m['gasket'], p, 0.019)
  block('Lid', (c + 0.321, -0.474, -0.597), (0.448, 0.122, 0.039), panel, p, 0.014)
  block('Pull', (c + 0.297, -0.442, -0.576), (0.076, 0.019, 0.016), m['trim'], p, 0.007)
  block('Bezel', (0, -0.293, -0.644), (0.562, 0.16, 0.119), m['liner'], p, 0.048, (-0.181, 0, 0))
  # Two outside pods frame the speed, RPM and gear readouts.
  for h, k in HANDS:
    x = 0.209 * h
    for i, (mat, r, d) in enumerate([('seal', 0.047, 0.012), ('rim', 0.043, 0.017), ('dark', 0.04, 0.021)]):
      lathe(
        'Aux' + k + str(i),
        [(-0.02, 0.001), (-0.02, r), (d, r), (d, 0.001)],
        m[mat],
        p,
        axis=2,
        center=(x, -0.296, -0.598),
      )
    for j, a in enumerate(steps(14, -0.63, 3.76)):
      block(
        'Tick' + k + str(j),
        (x + 0.031 * cos(a), -0.296 + 0.031 * sin(a), -0.574),
        (0.006, 0.0017, 0.0015),
        m['detail'],
        p,
        0.00051,
        (0, 0, a),
      )
    a = 1.6 - 0.77 * h
    block(
      'Hand' + k,
      (x + 0.013 * cos(a), -0.296 + 0.013 * sin(a), -0.572),
      (0.028, 0.0021, 0.0016),
      m['needle'],
      p,
      0.0004,
      (0, 0, a),
    )
  if ring:
    for j in range(-1, 2):
      lathe(
        'Shadow' + str(j),
        [(-0.02, 0.05), (0.009, 0.054), (0.013, 0.047), (0.013, 0.041), (-0.02, 0.04)],
        m['seal'],
        p,
        axis=2,
        center=(j * 0.109, -0.292, -0.596),
      )
    rail(
      'Brow',
      [(x, -0.198 - 0.082 * (x / 0.277) ** 4, -0.614) for x in steps(60, -0.279, 0.279)],
      0.026,
      m['seat'],
      p,
      steps=22,
    )
  else:
    block('Cowl', (0, -0.214, -0.642), (0.528, 0.052, 0.193), hide, p, 0.025)
  for j in range(5):
    x = c - 0.568 + j * 0.083
    lathe(
      'Switch' + str(j),
      [(-0.011, 0.001), (-0.005, 0.017), (0.014, 0.015), (0.014, 0.001)],
      m['dark'],
      p,
      axis=2,
      center=(x, -0.408, -0.542),
    )
    block('Icon' + str(j), (x, -0.405, -0.525), (0.009, 0.002, 0.003), m['detail'], p, 0.0007)
  vent('Centre', p, m, c + 0.023, -0.332, -0.598, 0.202, 0.069)
  vent('Outboard', p, m, c + w - 0.12, -0.337, -0.603, 0.138, 0.061)
  block('HeadUnit', (c, -0.456, -0.566), (0.19, 0.065, 0.046), m['seal'], p, 0.016)
  block('Readout', (c, -0.455, -0.541), (0.093, 0.021, 0.006), m['display'], p, 0.002)


def common(p, m, skin, deck):
  for h, k in HANDS:
    stitch(
      'Door' + k,
      skin,
      p,
      m,
      h,
      [
        (0.757, -0.679),
        (0.723, -0.732),
        (0.219, -0.761),
        (0.195, -0.72),
        (0.196, 0.452),
        (0.26, 0.519),
        (0.742, 0.513),
      ],
    )
    stitch('Sill' + k, skin, p, m, h, [(0.191, -0.88), (0.194, 0.819)], 0.039, 'coat', 0.004)
    stitch('Line' + k, skin, p, m, h, [(0.23, -0.876), (0.233, 0.824)], 0.006)
    block('Recess' + k, skin(h, 0.672, 0.378, 0.008), (0.027, 0.066, 0.193), m['seal'], p, 0.012)
    block('Pull' + k, skin(h, 0.678, 0.373, 0.024), (0.032, 0.022, 0.151), m['dark'], p, 0.009)
    mirrors(p, m, h, k, 0.867, 0.812, -0.472, 0.93)
    rail(
      'Bonnet' + k,
      [deck(h, 0.497 + t * 0.17, -1.986 + t * 1.357, 0.003) for t in steps(50)],
      0.0036,
      m['gasket'],
      p,
    )
    rail(
      'EngineDeck' + k, [deck(h, 0.642, z, 0.003) for z in steps(24, 1.466, 1.995)], 0.0033, m['gasket'], p
    )
  for j in range(14):
    z = 1.551 + j * 0.024
    rail(
      'Outlet' + str(j),
      [deck(1 if u > 0 else -1, abs(u), z, 0.008) for u in steps(28, -0.539, 0.539)],
      0.011,
      m['gasket'],
      p,
    )
  for h, k in HANDS:
    wiper(
      p,
      m,
      k,
      (h * 0.272 - 0.258, 0.876, -0.551),
      (h * 0.272, 0.858, -0.568),
      (h * 0.272 + 0.164, 0.812, -0.602),
    )
  if m.get('round'):
    from street import silencer

    silencer(p, m, 0.536, 0.192, 2.13, 0.049)
  else:
    barrel('Silencer', p, m, 0.524, 0.153, 2.154, 0.051)


def complete(spec, body, p, m, variant):
  from importlib import import_module

  m['closure'] = True
  if m.get('mould'):
    if variant in ('short', 'bias'):
      m['stopAt'] = variant
    m['lens'] = 'slope' if variant == 'slope' else 'peaks'
    variant = 'saddle' if m['lens'] == 'peaks' else 'ramp'
  part = import_module('rr_classic.' + variant)
  if variant not in ('tubes', 'clasp'):
    m['round'] = True
    m['valley'] = 0.431 if part.ring else 0.304
  if m.get('mould'):
    m['valley'] = 0.473 if part.ring else 0.397
  skin, deck, face = shape(spec, p, m)
  common(p, m, skin, deck)
  part.build(p, m, face, skin)
  if m.get('round'):
    from street import Surround, column

    slope = (0.501 if part.ring else 0.624) if m.get('mould') else (0.22 if part.ring else 0.356)
    group = cabin(
      spec,
      body,
      m,
      lambda *a: panel(*a, True),
      'reach',
      (-slope, pi + slope, pi * 1.5),
      Surround(0.91, 'seat'),
    )
    column(group, 0.465 if part.ring else 0.429, 0.337 if part.ring else 0.344)
  else:
    cabin(spec, body, m, lambda *a: panel(*a, part.ring), 'reach', (0.059, pi - 0.059, pi * 1.5))
