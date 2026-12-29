"""Guard the cabin opening along the side glass, doors and parcel shelf."""

from kit import block, mount, rail, sheet

from .metal import SIDES, press, steps
from .quarters import CUT, POST, brow, edge
from .teardrop import crown, outer, post, span


def cards(s, key, parent, a, b, front, m):
  node = mount('Inner door' + key, parent=parent)
  rings = []
  for z in steps(a, b, 19):
    # Cap the short rear door above the rear tub.
    y = brow(z)
    base = 0.297 if front else 0.322 + 0.327 * max(0, (z - 0.856) / 0.322) ** 0.5
    w = edge(z)
    x = min(0.715, w - 0.033)
    rings.append(
      [
        (s * k, t, z)
        for k, t in [
          (x, base + 0.026),
          (x, base + 0.197),
          (x - 0.012, y - 0.097),
          (x - 0.007, y - 0.036),
          (x + 0.003, y - 0.018),
          (w - 0.004, y - 0.008),
          (w - 0.001, y - 0.037),
          (0.763, base + 0.023),
          (0.75, base + 0.006),
          (x + 0.013, base + 0.005),
        ]
      ]
    )
  press('Vinyl card' + key, rings, m['vinyl'], node)
  z = (a + b) / 2
  block(
    'Door cloth' + key,
    (s * 0.709, 0.706, z),
    (0.036, 0.188, (b - a) * 0.84),
    m['weave'],
    node,
    0.017,
  )
  block(
    'Elbow rest' + key,
    (s * 0.67, 0.613, z + 0.053),
    (0.092, 0.064, (b - a) * 0.562),
    m['crush'],
    node,
    0.023,
  )
  block(
    'Handle recess' + key,
    (s * 0.686, 0.768, z - 0.148),
    (0.023, 0.077, 0.134),
    m['pit'],
    node,
    0.01,
  )
  rail(
    'Door lever' + key,
    [(s * 0.681, 0.758, z - 0.193), (s * 0.661, 0.767, z - 0.17), (s * 0.661, 0.773, z - 0.106)],
    0.009,
    m['steel'],
    node,
  )
  rail(
    'Electric pull' + key,
    [(s * 0.651, 0.625, z - 0.049), (s * 0.647, 0.671, z - 0.08), (s * 0.685, 0.692, z - 0.163)],
    0.018,
    m['vinyl'],
    node,
  )
  n = 4 if key == 'FR' else 1
  for j in range(n):
    block(
      'Door button' + key + str(j),
      (s * (0.645 + 0.032 * (j // 2)), 0.649, z + 0.023 + (j % 2) * 0.046),
      (0.024, 0.012, 0.033),
      m['dot'],
      node,
      0.004,
      (0.106, 0, 0),
    )
  if front:
    block(
      'Storage wing' + key,
      (s * 0.686, 0.383, z - 0.118),
      (0.065, 0.13, 0.63),
      m['crush'],
      node,
      0.028,
    )


def trim(room, doors, m):
  node = mount('Lining', parent=room)
  rows = []
  for t in steps(0.002, 0.998, 25):
    rows.append([(x, y - 0.006, z) for x, y, z in (crown(u, t) for u in steps(-0.987, 0.987, 36))])
  sheet('Head cloth', rows, m['anthracite'], node)
  for edge_row, tag in [(rows[0], 'Fore'), (rows[-1], 'Aft')]:
    rail('Head seal' + tag, [(x, y - 0.013, z) for x, y, z in edge_row], 0.019, m['vinyl'], node)
  block('Parcel shelf', (0, 0.928, 1.391), (1.32, 0.063, 0.496), m['weave'], node, 0.026)
  block('Rear closure', (0, 0.67, 1.248), (1.19, 0.537, 0.111), m['felt'], node, 0.047)
  block('Foot carpet', (0, 0.277, 0.029), (1.392, 0.021, 1.71), m['felt'], node, 0.009)
  for s, key in SIDES:
    cards(s, 'F' + key, doors[key], CUT + 0.049, POST - 0.033, True, m)
    cards(s, 'B' + key, node, POST + 0.03, 1.169, False, m)
    block(
      'Foot mat' + key, (s * 0.391, 0.294, -0.329), (0.487, 0.014, 0.673), m['crush'], node, 0.006
    )
    side = []
    for t in steps(0.007, 0.976, 25):
      x, y, z = span(True, s, t)
      side.append((x - s * 0.027, y - 0.003, z + 0.011))
    rail('Driver pillar' + key, side, 0.028, m['vinyl'], node, steps=16)
    rail(
      'Post trim' + key,
      [outer(s, post(u), u, -0.033) for u in steps(0.003, 1, 20)],
      0.033,
      m['vinyl'],
      node,
    )
    rail(
      'Webbing' + key,
      [
        (s * 0.655, 1.181, 0.357),
        (s * 0.667, 0.913, 0.37),
        (s * 0.684, 0.733, 0.351),
        (s * 0.66, 0.284, 0.347),
      ],
      0.015,
      m['felt'],
      node,
    )
    block(
      'Visor' + key,
      (s * 0.311, 1.342, -0.038),
      (0.366, 0.022, 0.087),
      m['weave'],
      node,
      0.009,
      (0.033, -s * 0.23, 0),
    )
    block(
      'Hinge plate' + key, (s * 0.514, 1.341, 0.015), (0.062, 0.032, 0.043), m['vinyl'], node, 0.011
    )
    rail(
      'Roof handle' + key,
      [
        (s * 0.605, 1.301, 0.525),
        (s * 0.563, 1.293, 0.543),
        (s * 0.569, 1.293, 0.659),
        (s * 0.607, 1.312, 0.67),
      ],
      0.012,
      m['handle'],
      node,
    )
