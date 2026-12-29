"""An asymmetric cruise-switch pod on the right spoke of the 368 mm SRS wheel."""

from math import cos, pi, sin, tau

from kit import block, lathe, material, mount, rail, sheet
from profiles import closed, oval, samples, smooth
from stencil import Ink

RAKE = -0.27
REACH = 0.433


def ring(parent, r, m):
  paths = []
  for a in samples(0, tau, 168):
    t = sin(a)
    thumb = smooth((t - 0.049) / 0.251) * smooth((0.616 - t) / 0.281)
    profile = []
    for b in samples(-pi, pi, 22)[:-1]:
      d = r + 0.011 * cos(b) - 0.0041 * thumb * (1 - cos(b))
      z = 0.016 * sin(b) + 0.0018 * sin(b) * thumb
      profile.append((d * cos(a), d * sin(a), z))
    paths.append(profile)
  sheet('HideRim', paths, m['grained'], parent, wrap=True, flip=True)
  for i in [17, 67, 88, 120, 132, 164]:
    path = paths[i]
    rail('Join' + str(i), path + [path[0]], 0.00089, m['seal'], parent, steps=6)
  seam = []
  for i, a in enumerate(samples(0, tau, 390)):
    r0 = r - 0.01 + 0.0017 * (i % 2)
    seam.append((r0 * cos(a), r0 * sin(a), 0.0075 + 0.0036 * (i % 2)))
  rail('TopStitch', seam, 0.0008, m['line'], parent, steps=5)


def cushion(parent, m):
  rows = []
  for z, r in [
    (-0.046, 0.907),
    (-0.027, 0.991),
    (0.002, 1),
    (0.013, 0.973),
    (0.022, 0.846),
    (0.028, 0.562),
    (0.032, 0.201),
  ]:
    row = []
    for u, v in oval(48, 0.551):
      row.append((u * (0.081 + 0.027 * v) * r, (-0.012 + 0.073 * v) * r, z))
    rows.append(row)
  closed('SRS', rows, m['hide'], parent)
  rail('AirbagLine', rows[2] + rows[2][:1], 0.00129, m['welting'], parent)
  block('Inset', (0, 0.012, 0.032), (0.046, 0.04, 0.006), m['seat'], parent, 0.0025)
  monogram = Ink(0.0355)
  monogram.text('N', 0, 0.012, 0.029, aspect=0.81, weight=0.101)
  monogram.apply('Badge', m['iron'], parent)
  label = Ink(0.0282)
  label.text('SRS', 0, -0.039, 0.0058, weight=0.137)
  label.apply('SRSMark', m['line'], parent)
  for key, s in [('L', -1), ('R', 1)]:
    spoke = []
    for x, h, d, y, z in [
      (0.053, 0.053, 0.025, 0.004, -0.018),
      (0.078, 0.041, 0.034, 0.004, -0.011),
      (0.119, 0.032, 0.028, 0.004, -0.006),
      (0.147, 0.027, 0.023, 0.004, -0.006),
      (0.159, 0.03, 0.016, 0.007, -0.004),
      (0.171, 0.037, 0.012, 0.006, -0.001),
    ]:
      spoke.append([(s * x, y + u * h, z + t * d) for u, t in oval(24, 0.625)])
    closed('Spoke' + key, spoke, m['grained'], parent)
    node = mount('Thumb' + key, (s * 0.106, 0.005, 0.022), parent)
    node.rotation_euler.y = -s * 0.106
    node.rotation_euler.z = s * 0.246
    block('HornWell' + key, (0, 0, 0), (0.03, 0.04, 0.008), m['seat'], node, 0.003)
    block('Horn' + key, (0, 0, 0.003), (0.023, 0.033, 0.012), m['trim'], node, 0.005)
    rail(
      'Bugle' + key,
      [
        (-0.003, -0.003, 0.009),
        (0.004, -0.005, 0.009),
        (0.004, 0.001, 0.009),
        (-0.003, -0.001, 0.009),
        (-0.003, -0.003, 0.009),
      ],
      0.00054,
      m['ivory'],
      node,
      steps=5,
    )
  spoke = []
  for y, w, d, z in [
    (-0.059, 0.047, 0.022, -0.017),
    (-0.092, 0.033, 0.021, -0.012),
    (-0.119, 0.025, 0.017, -0.007),
    (-0.156, 0.031, 0.014, -0.003),
    (-0.17, 0.042, 0.012, -0.001),
  ]:
    spoke.append([(w * u, y, z + d * t) for u, t in oval(28, 0.571)])
  closed('Yoke', spoke, m['grained'], parent)
  remote = mount('Cruise', (0.104, -0.058, -0.017), parent)
  remote.rotation_euler.y = -0.44
  block('CruiseBase', (0, 0, 0), (0.047, 0.084, 0.029), m['seat'], remote, 0.011)
  for i, name in enumerate(['RES', 'SET', 'CANCEL']):
    h = 0.024 - i * 0.024
    block('CruiseKey' + str(i), (0, h, 0.017), (0.041, 0.019, 0.009), m['trim'], remote, 0.004)
    words = Ink(0.0216)
    words.text(name, 0, h, 0.0059)
    words.apply('CruiseLabel' + str(i), m['ivory'], remote)


def column(base, m):
  lathe(
    'ColumnRing',
    [
      (-0.153, 0.017),
      (-0.153, 0.041),
      (-0.115, 0.047),
      (-0.085, 0.05),
      (-0.081, 0.049),
      (-0.052, 0.048),
      (-0.049, 0.044),
      (-0.039, 0.042),
      (-0.039, 0.002),
    ],
    m['soft'],
    base,
    axis=2,
    steps=62,
  )
  block('StalkShroud', (0, -0.021, -0.153), (0.144, 0.087, 0.103), m['seat'], base, 0.03)
  for k, s in [('L', -1), ('R', 1)]:
    rail(
      'Wand' + k,
      [(s * 0.058, 0, -0.131), (s * 0.105, 0.011, -0.128), (s * 0.138, 0.024, -0.115)],
      0.011,
      m['soft'],
      base,
    )
    lathe(
      'Stalk' + k,
      [
        (s * x, r)
        for x, r in [
          (0.127, 0.003),
          (0.127, 0.017),
          (0.143, 0.019),
          (0.167, 0.018),
          (0.171, 0.016),
          (0.174, 0.002),
        ]
      ],
      m['seal'],
      base,
      center=(0, 0.024, -0.115),
      steps=36,
    )
    for j, x in enumerate([0.135, 0.149, 0.159]):
      lathe(
        'Mark' + k + str(j),
        [(s * d, r) for d, r in [(x, 0.016), (x, 0.0194), (x + 0.002, 0.0194), (x + 0.002, 0.016)]],
        m['iron'],
        base,
        center=(0, 0.024, -0.115),
        steps=24,
      )
    symbols = Ink(-0.095)
    symbols.text('INT' if s < 0 else 'OFF', s * 0.146, 0.025, 0.0057)
    symbols.apply('StalkWord' + k, m['ivory'], base)


def build(cabin, spec, m):
  m['grained'] = material('StitchedHide', 0x282528, 0.404, 0.019, 0x0E0D0B)
  base = mount('Column', (0, -spec['drop'], -REACH), cabin)
  base.rotation_euler.x = RAKE
  column(base, m)
  wheel = mount('Handwheel', parent=base)
  ring(wheel, spec['rim'], m)
  cushion(wheel, m)
