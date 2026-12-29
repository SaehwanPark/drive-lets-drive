"""Frameless-looking black glazing inside steel door hoops, high-cut rear glass."""

from itertools import pairwise
from math import pi, sin

from kit import block, mount, rail, sheet

from .flanks import cant, shoulder
from .sections import (
  CUT,
  DECK,
  SHUT,
  SIDES,
  glass,
  loop,
  point,
  section,
  softened,
  steps,
)


def rail_width(z):
  return section(z, [(-0.22, 0.589), (0.08, 0.617), (0.43, 0.617), (0.76, 0.603), (0.91, 0.588)])


def tumble(y, z):
  base = cant(z)
  t = (y - base) / (1.297 - base)
  return (shoulder(z) - 0.009) * (1 - t) + rail_width(z) * t + 0.008 * sin(pi * t)


def trim_ring(tag, s, project, layers, parent):
  for i, ((outer, d, tint), (inner, e, _)) in enumerate(pairwise(layers)):
    # Offsets for the rolled paint edge, vent lip, rubber and dark inner
    # return are measured normal to the side elevation.
    profile = [[project(y, z, offset) for y, z in pts] for pts, offset in ((outer, d), (inner, e))]
    sheet('Bead' + tag + str(i), profile, tint, parent, wrap=True, flip=s < 0)


def door_hoop(s, side, m, door, fixed):
  def p(y, z, d):
    return (s * (tumble(y, z) + d), y, z)

  a = (cant(CUT), CUT + 0.002)
  b = (1.293, -0.097)
  c = (1.291, 0.559)
  d = (cant(SHUT), SHUT - 0.002)
  frame = softened([a, b, c, d], 0.023)
  pane = [(0.839, -0.671), (1.261, -0.07), (1.256, 0.525), (0.866, 0.646)]
  bead = softened([(0.830, -0.695), (1.27, -0.078), (1.266, 0.539), (0.855, 0.656)], 0.023)
  rubber = softened(pane, 0.027)
  edge = softened([(0.846, -0.646), (1.253, -0.064), (1.246, 0.517), (0.873, 0.637)], 0.030)
  trim_ring(
    'Window' + side,
    s,
    p,
    [
      (frame, -0.001, m['coat']),
      (bead, 0.003, m['belt']),
      (rubber, -0.002, m['seal']),
      (edge, -0.019, m['gasket']),
      (edge, -0.041, None),
    ],
    door,
  )
  lining = m['foam']
  lining.use_backface_culling = False
  sheet(
    'RevealInner' + side,
    [
      [p(y, z, d) for y, z in ring]
      for ring, d in [(edge, -0.037), (bead, -0.039), (frame, -0.023), (frame, -0.005)]
    ],
    lining,
    door,
    wrap=True,
    flip=s > 0,
  )
  glass('Drop' + side, p, pane, -0.014, m['pane'], door, flip=s < 0)
  loop('Flock' + side, [p(y, z, -0.004) for y, z in bead], 0.003, m['gasket'], door)
  loop('Reveal' + side, [p(y, z, 0.001) for y, z in rubber], 0.002, m['reveal'], door)
  # Upper hinge garnish and structural pillar stay put as the window opens.
  pillar = [(0.791, -0.831), (1.301, -0.151), (1.294, -0.093), (0.81, -0.72)]
  for tag, offset, mat in [
    ('Apost', -0.005, m['coat']),
    ('InnerPost', -0.029, m['crown']),
  ]:
    sheet(
      tag + side,
      [
        [
          p(*point(pillar[0], pillar[1], v), o),
          p(*point(pillar[3], pillar[2], v), o + 0.005),
        ]
        for v in steps(15)
        for o in [offset]
      ],
      mat,
      fixed,
      flip=(s > 0) == (offset > -0.02),
    )
  rail(
    'PostSeal' + side,
    [p(*point(a, b, t), -0.025) for t in steps(19)],
    0.019,
    m['seal'],
    fixed,
  )
  rail(
    'CutLine' + side,
    [p(*point(a, b, t), 0.0005) for t in steps(19)],
    0.0031,
    m['gasket'],
    fixed,
  )
  rail(
    'PostEdge' + side,
    [p(*point(c, d, t), -0.011) for t in steps(13)],
    0.016,
    m['belt'],
    fixed,
  )
  rail(
    'Mullion' + side,
    [p(*point(c, d, t), 0.0005) for t in steps(13)],
    0.0028,
    m['gasket'],
    fixed,
  )
  outer = [
    (cant(SHUT), SHUT + 0.002),
    (1.289, 0.562),
    (1.27, 0.947),
    (cant(DECK), DECK),
  ]
  slit = [(0.863, 0.713), (1.266, 0.581), (1.237, 0.904), (0.899, 1.717)]
  window = [(0.881, 0.729), (1.245, 0.609), (1.222, 0.884), (0.911, 1.66)]
  inner = [(0.887, 0.746), (1.233, 0.625), (1.208, 0.875), (0.92, 1.609)]
  trim_ring(
    'Quarter' + side,
    s,
    p,
    [
      (softened(outer, 0.009), 0, m['coat']),
      (softened(slit, 0.034), -0.002, m['belt']),
      (softened(window, 0.036), -0.005, m['cover']),
      (softened(inner, 0.043), -0.017, m['cove']),
      (softened(inner, 0.043), -0.041, None),
    ],
    fixed,
  )
  glass('SideLight' + side, p, window, -0.016, m['hatch'], fixed, flip=s < 0)
  loop(
    'Lip' + side,
    [p(y, z, -0.005) for y, z in softened(slit, 0.034)],
    0.005,
    m['belt'],
    fixed,
  )
  rail(
    'WaistSqueegee' + side,
    [p(cant(z) + 0.008, z, 0.001) for z in steps(20, CUT, SHUT)],
    0.009,
    m['belt'],
    door,
  )
  for i, (y, z) in enumerate([(0.928, 0.78), (1.189, 0.686), (0.941, 1.485)]):
    block(
      f'Button{i}{side}',
      p(y, z, -0.011),
      (0.012, 0.018, 0.018),
      m['seal'],
      fixed,
      0.004,
    )
  # Close the narrow shelf below each daylight opening.
  for j, (z0, z1, parent) in enumerate([(CUT, SHUT, door), (SHUT, DECK, fixed)]):
    sheet(
      f'Shelf{side}{j}',
      [
        [
          p(cant(z) - 0.006, z, -0.002),
          p(cant(z) + 0.011, z, -0.004),
          p(cant(z) + 0.003, z, -0.032),
        ]
        for z in steps(26, z0, z1)
      ],
      m['coat'],
      parent,
      flip=s > 0,
    )


def bonnet_foot(u):
  return 0.732 * u, 0.813 + 0.031 * (1 - u * u), -0.816 + 0.039 * u * u


def head(u):
  return 0.591 * u, 1.292 + 0.019 * (1 - u * u), -0.148 + 0.043 * u * u


def rear_head(u):
  return 0.591 * u, 1.273 + 0.034 * (1 - u * u), 0.925 - 0.024 * u * u


def bottom(u):
  return 0.724 * u, 0.896 + 0.014 * (1 - u * u), 1.817 - 0.025 * u * u


def glasspoint(rear, u, t):
  a, b = (bottom(u), rear_head(u)) if rear else (bonnet_foot(u), head(u))
  x, y, z = point(a, b, t)
  bow = sin(pi * t) * (0.003 + 0.007 * (1 - u * u))
  return x, y + bow, z + (bow if rear else -bow)


def screen(m, parent, rear=False):
  tag = 'Back' if rear else 'Front'

  def pt(u, t):
    return glasspoint(rear, u, t)

  tint = m['hatch' if rear else 'screen']
  tint.use_backface_culling = False
  us = steps(40, -1, 1)
  sheet(
    tag + 'Pane',
    [[pt(u, t) for u in us] for t in steps(21)],
    tint,
    parent,
    flip=not rear,
  )
  for i, t in enumerate((0.007, 0.982)):
    rail(
      tag + 'Gasket' + str(i),
      [pt(u * 0.992, t) for u in us],
      0.0078,
      m['gasket'],
      parent,
    )
  for s, side in SIDES:
    sidepath = [pt(s * 0.995, t) for t in steps(24, 0.006, 0.986)]
    rail(tag + 'Sash' + side, sidepath, 0.0085, m['belt'], parent)
    # Join the curved glass to the straight inner steel, over a folded seal.
    shoulder = []
    for t in steps(24):
      y, z = (
        point((0.869, DECK), (1.269, 0.941), t)
        if rear
        else point((0.805, -0.776), (1.299, -0.125), t)
      )
      shoulder.append((s * tumble(y, z), y, z))
    sheet(
      tag + 'Skin' + side,
      [sidepath, shoulder],
      m['coat'],
      parent,
      flip=(s > 0) == rear,
    )
    rail(tag + 'Rail' + side, shoulder[1:-1], 0.009, m['coat'], parent)
  if rear:
    for i, t in enumerate(steps(11, 0.12, 0.92)):
      rail(
        'Heater' + str(i),
        [(x, y - 0.001, z - 0.002) for x, y, z in (pt(u, t) for u in steps(24, -0.93, 0.93))],
        0.00056,
        m['heater'],
        parent,
        steps=5,
      )


def pavilion(waist, m, doors):
  fixed = mount('Pavilion', parent=waist)
  hatch = mount('Liftback', parent=waist)
  for s, side in SIDES:
    door_hoop(s, side, m, doors[side], fixed)
  screen(m, fixed)
  screen(m, hatch, True)
  rows = []
  for t in steps(25):
    row = []
    for u in steps(42, -1, 1):
      _, y, z = point(head(u), rear_head(u), t)
      row.append(
        (
          rail_width(z) * u,
          y + 0.02597 * sin(pi * t) + 0.008 * u * u * sin(pi * t),
          z,
        )
      )
    rows.append(row)
  sheet('RoofCrown', rows, m['coat'], fixed, flip=True)
  for s, side in SIDES:
    edge = [r[0 if s < 0 else -1] for r in rows]
    base = [(s * (rail_width(z) + 0.005), y - 0.014, z) for x, y, z in edge]
    sheet('Gutter' + side, [edge, base], m['coat'], fixed, flip=s < 0)
    rail('Weather' + side, base, 0.007, m['belt'], fixed)
    rail('Cap' + side, edge, 0.005, m['coat'], fixed)
  return hatch
