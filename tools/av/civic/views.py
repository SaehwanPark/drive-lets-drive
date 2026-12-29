"""Cabin and door mirrors. Silvering vertices are in eye or hinge space."""

from kit import block, local, material, mount, rail, sheet
from mathutils import Vector

from .forms import bead, ellipse, grid, inset, pad, perimeter, span
from .roof import post, ridge, screen
from .sides import SIDES, A, wing


def pane(name, centre, target, eye, parent, size, m, side=False):
  # The normal bisects the rays towards the eye and the reflected road.
  distance = Vector(centre) - Vector(eye)
  n = (Vector(target).normalized() - distance.normalized()).normalized()
  right = Vector((n.z, 0, -n.x)).normalized()
  up = n.cross(right)

  def mirror(u, v, depth):
    sag = (u * u + v * v) / (2 * 1.235) if side else 0
    return Vector(centre) + right * u + up * v + n * (depth - sag)

  w, h = size
  bounds = (-w, w, -h, h)
  thickness = 0.091 if side else 0.026
  corner = 3.3 if side else 6.7
  finish = m['coat'] if side else m['seal']
  # The curved shell behind the silver reaches around the rubber bezel.
  outer = inset(bounds, -0.009)
  back = inset(bounds, 0.026 if side else 0.008)
  # Wind the shell from the back towards the silver. The land folds
  # over itself, so the midpoint normal alone cannot orient the return.
  rings = [
    (back, -thickness),
    (inset(bounds, 0.012), -thickness * 0.91),
    (bounds, -thickness * 0.71),
    (outer, -thickness * 0.42),
    (outer, -0.009),
    (inset(bounds, -0.006), -0.002),
    (bounds, -0.001),
  ]
  sheet(
    name + 'Cover',
    [perimeter(mirror, rect, corner, z, 22) for rect, z in rings],
    finish,
    parent,
    wrap=True,
  )
  pad(name + 'Back', mirror, back, corner, -thickness, finish, parent, -n, 22)
  bead(name + 'Boot', mirror, bounds, corner, 0, 0.0042, m['seal'], parent, 22)
  pad(name + 'Silver', mirror, bounds, corner, -0.001, m['silver'], parent, n, 26)


def fit(spec, body, doors, m):
  eye = Vector(spec['cameras']['Eye'])
  base = mount('DriverEye', eye, body)
  cabin = mount('Cabin', parent=base)
  trim = mount('InnerTrim', parent=cabin)
  eye.y += spec['ride']
  floor = mount('FloorDatum', -eye, cabin)
  m['silver'] = material('Silvering', 0x8896A1, 0.081, 0.87)
  pane(
    'InteriorMirror', (0.189, 0.041, -0.285), (0.01, -0.069, 1), (0, 0, 0), cabin, (0.093, 0.024), m
  )
  rail(
    'MirrorFoot',
    [
      (0.182, 0.055, -0.307),
      (0.183, 0.069, -0.303),
      (0.184, 0.091, -0.276),
      (0.185, 0.122, -0.221),
    ],
    0.008,
    m['seal'],
    cabin,
  )
  block('Antiglare', (0.186, 0.007, -0.292), (0.030, 0.009, 0.019), m['seal'], cabin, 0.003)
  for h, tag in SIDES:
    door = doors[tag]
    pivot = door.parent
    datum = Vector((h * 0.835, 0.595, A))
    pivot.parent = cabin
    pivot.location = local(datum - eye)
    centre = Vector((h * 0.924, 0.943, -0.693))
    pane(
      'DoorMirror' + tag,
      centre - datum,
      (0.154 * h, -0.075, 1),
      eye - datum,
      pivot,
      (0.085, 0.049),
      m,
      True,
    )
    rail(
      'MirrorLeg' + tag,
      [wing(h, -0.742, 0.842), (h * 0.855, 0.898, -0.755), (h * 0.895, 0.933, -0.748)],
      0.024,
      m['seal'],
      door,
    )
    ellipse(
      'MirrorGusset' + tag, (h * 0.825, 0.886, -0.740), (0.029, 0.064, 0.083), m['seal'], door
    )
    rail(
      'AInner' + tag,
      [post(ridge(t) + 0.044, t, h, -0.044) for t in span(0, 0.951, 36)],
      0.027,
      m['trim'],
      floor,
      steps=18,
    )
    rail(
      'ASeal' + tag,
      [post(ridge(t) + 0.034, t, h, -0.058) for t in span(0, 0.96, 36)],
      0.015,
      m['seal'],
      floor,
    )
    rail(
      'BInner' + tag,
      [post(0.536 + t * 0.073, t, h, -0.044) for t in span(0, 0.953, 25)],
      0.033,
      m['trim'],
      floor,
    )
    rail(
      'CInner' + tag,
      [post(ridge(t, True) - 0.069, t, h, -0.065) for t in span(0, 0.935, 25)],
      0.038,
      m['fabric'],
      floor,
    )
  rail(
    'HeaderPad',
    [Vector(screen(u, 0.999)) + Vector((0, -0.013, 0.034)) for u in span(-0.998, 0.998, 50)],
    0.011,
    m['trim'],
    floor,
  )
  grid(
    'WiperTray',
    lambda u, t: screen(u, t, -0.0008),
    span(-1, 1, 58),
    span(0, 0.055, 7),
    m['seal'],
    floor,
    (0, 1, -1),
  )
  for h, tag in SIDES:
    grid(
      'PostCap' + tag,
      lambda u, t, h=h: (
        h * (0.567 + 0.046 * u),
        1.295 + t * 0.030,
        -0.033 + 0.008 * t + 0.007 * u,
      ),
      span(0, 1, 4),
      span(0, 1, 3),
      m['trim'],
      floor,
      (0, 0, 1),
    )

    # The headlining narrows into the A-post and closes the corner behind
    # the rubber seal without bulging across the upper sight line.
    def junction(u, t, h=h):
      low = Vector(post(ridge(0.91) + 0.012 + 0.071 * u, 0.91, h, -0.046))
      high = Vector(screen(h * (0.916 + 0.079 * u), 0.991)) + Vector((0, -0.018, 0.042 + 0.026 * u))
      return low.lerp(high, t)

    grid(
      'HeaderCorner' + tag,
      junction,
      span(0, 1, 10),
      span(0, 1, 10),
      m['trim'],
      floor,
      (-h, -0.3, 0.5),
    )
  for j, (lo, hi, base) in enumerate([(-0.902, -0.125, -0.279), (-0.085, 0.852, 0.608)]):

    def wiper(t, offset=0, lo=lo, hi=hi, j=j):
      return screen(lo + (hi - lo) * t, 0.049 + 0.041 * (1 - t) + j * 0.009, 0.012 + offset)

    rail('Wiper' + str(j), [wiper(t) for t in span(0, 1, 35)], 0.0062, m['seal'], floor)
    rail(
      'BladeEdge' + str(j),
      [wiper(t, 0.006) for t in span(0.035, 0.965, 28)],
      0.0017,
      m['trim'],
      floor,
    )
    rail(
      'Arm' + str(j),
      [
        screen(base, 0.018, 0.008),
        screen(base, 0.022, 0.026),
        wiper(0.719, 0.014),
        wiper(0.478, 0.012),
      ],
      0.0054,
      m['seal'],
      floor,
    )
    ellipse(
      'ArmBolt' + str(j),
      screen(base, 0.022, 0.015),
      (0.014, 0.014, 0.013),
      m['seal'],
      floor,
      steps=14,
      rings=7,
    )
  return cabin, trim, floor
