"""Dark padded ledge, separate gauge canopy and the radio/shift towers."""

from kit import block, lathe, material, mount, rail, sheet

from .cluster import lettering
from .sections import SIDES, steps


def louvres(tag, parent, m, w, h):
  block('Reveal' + tag, (0, 0, -0.003), (w + 0.012, h + 0.01, 0.026), m['cove'], parent, 0.004)
  block('Mouth' + tag, (0, 0, 0.006), (w, h, 0.016), m['trim'], parent, 0.004)
  block('Well' + tag, (0, 0, 0.013), (w - 0.009, h - 0.01, 0.008), m['gasket'], parent, 0.003)
  for j, y in enumerate(steps(4, 0.36 * h, -0.36 * h)):
    block(
      tag + 'Leaf' + str(j),
      (0, y, 0.017),
      (w - 0.01, 0.003, 0.011),
      m['cover'],
      parent,
      0.001,
      (0.27, 0, 0),
    )
  for j, x in enumerate((-0.32 * w, -0.26 * w, 0.3 * w)):
    block(
      tag + 'Louver' + str(j), (x, 0, 0.016), (0.002, h - 0.011, 0.009), m['cover'], parent, 0.0008
    )
  block(tag + 'Thumb', (0.21 * w, 0, 0.024), (0.017, 0.005, 0.007), m['trim'], parent, 0.002)
  block(tag + 'Tick', (0.21 * w, 0, 0.027), (0.012, 0.002, 0.002), m['raw'], parent)


def shelf(m, cabin):
  f = mount('Fascia', parent=cabin)
  rows = []
  # Preserve the sweep to the right-hand instrument recess, lowering
  # both outside corners to meet the stock door pads under the mirrors.
  for h, z in [
    (0.643, -0.729),
    (0.774, -0.762),
    (0.811, -0.723),
    (0.837, -0.685),
    (0.884, -0.589),
    (0.889, -0.493),
    (0.886, -0.435),
    (0.879, -0.397),
    (0.871, -0.383),
    (0.857, -0.373),
    (0.842, -0.37),
    (0.77, -0.356),
    (0.749, -0.357),
    (0.744, -0.363),
    (0.738, -0.382),
    (0.719, -0.416),
    (0.669, -0.439),
  ]:
    row = []
    for x in (
      steps(34, -0.682, 0.09)
      + [0.098, 0.102, 0.106]
      + steps(18, 0.108, 0.524)
      + [0.532, 0.536, 0.54]
      + steps(9, 0.545, 0.682)
    ):
      u = x / 0.682
      edge = max(0, min(1, (x - 0.098) / 0.01, (0.536 - x) / 0.012))
      depth = max(0, z + 0.565) * edge
      row.append((x, h - 0.027 * u * u, z - 0.048 * u * u - depth))
    rows.append(row)
  m['crown'].use_backface_culling = False
  sheet('CrashPad', rows, m['crown'], f)
  for i, k in enumerate((4, 10, 13)):
    rail('DashSeam' + str(i), rows[k], 0.0019, m['trim'], f, steps=6)
  block('DashCore', (0, 0.667, -0.564), (1.341, 0.149, 0.267), m['liner'], f, 0.036)
  block(
    'PassengerBin',
    (-0.35, 0.645, -0.408),
    (0.459, 0.169, 0.102),
    m['boot'],
    f,
    0.012,
    (-0.073, 0, 0),
  )
  block('BinCatch', (-0.329, 0.687, -0.352), (0.062, 0.037, 0.013), m['foam'], f, 0.004)
  block('BinPull', (-0.329, 0.69, -0.344), (0.048, 0.016, 0.015), m['trim'], f, 0.004)
  for s, side in SIDES:
    block('EdgeFinish' + side, (s * 0.615, 0.63, -0.45), (0.114, 0.181, 0.133), m['foam'], f, 0.009)
    for i in range(16):
      block(
        'Sound' + side + str(i),
        (s * (0.581 + 0.005 * i), 0.63, -0.381),
        (0.002, 0.135, 0.004),
        m['boot'],
        f,
      )
    for i in range(9):
      block(
        'Demist' + side + str(i),
        (s * (0.187 + 0.031 * i), 0.855, -0.637),
        (0.023, 0.009, 0.029),
        m['brow'],
        f,
        0.002,
        (-0.44, 0, 0),
      )
    sidevent = mount('End' + side, (s * 0.608, 0.781, -0.376), f)
    sidevent.rotation_euler[0] = -0.193
    louvres('Edge' + side, sidevent, m, 0.079, 0.054)
    block(
      'SmallOutlet' + side, (0, 0.044, -0.002), (0.076, 0.024, 0.019), m['cove'], sidevent, 0.006
    )
    for i, x in enumerate([-0.023, 0, 0.023]):
      block(
        'Tilt' + side + str(i),
        (x, 0.044, 0.009),
        (0.003, 0.021, 0.007),
        m['trim'],
        sidevent,
        0.001,
        (0, 0, 0.181),
      )
    feed = mount('Outlet' + side, (-0.014 + s * 0.045, 0.79, -0.36), f)
    feed.rotation_euler[0] = -0.19
    louvres('Face' + side, feed, m, 0.083, 0.057)
  clock = mount('Clock', (-0.014, 0.853, -0.374), f)
  clock.rotation_euler[0] = -0.23
  block('TimeCase', (0, 0, 0), (0.179, 0.042, 0.033), m['brow'], clock, 0.006)
  block('TimeGlass', (0, 0, 0.015), (0.108, 0.029, 0.011), m['gloss'], clock, 0.005)
  for i in [-1, 1]:
    block(
      'AdjustTime' + str(i), (i * 0.064, 0, 0.018), (0.012, 0.016, 0.007), m['trim'], clock, 0.002
    )
  clockmat = material('Lime segments', 0xBBE7D7, 0.471, 0.02, 0x74AB98)
  lettering('Time', '10:00', 0, 0, 0.021, 0.012, clockmat, clock)
  block('Firewall', (0, 0.456, -0.701), (1.331, 0.45, 0.046), m['liner'], f, 0.02)
  block('UnderDash', (0, 0.562, -0.512), (1.267, 0.087, 0.332), m['liner'], f, 0.029)
  block('PillarPad', (0.591, 0.802, -0.501), (0.154, 0.112, 0.15), m['crown'], f, 0.023)
  block('DashEnd', (0.541, 0.776, -0.456), (0.084, 0.105, 0.088), m['crown'], f, 0.019)
  block(
    'Kneeboard', (0.343, 0.646, -0.388), (0.442, 0.163, 0.114), m['foam'], f, 0.018, (-0.144, 0, 0)
  )
  lathe(
    'KeyRing',
    [(-0.016, 0.004), (-0.021, 0.02), (-0.01, 0.021), (-0.008, 0.016), (-0.008, 0.004)],
    m['raw'],
    f,
    axis=2,
    center=(0.437, 0.686, -0.305),
    steps=32,
  )
  block(
    'Key', (0.437, 0.677, -0.3), (0.025, 0.044, 0.038), m['seal'], f, 0.009, (0.062, -0.163, 0.297)
  )
  return f


def center(m, f):
  stack = mount('CentreStack', (-0.012, 0.638, -0.331), f)
  stack.rotation_euler[0] = -0.109
  block('Tower', (0, -0.043, -0.064), (0.243, 0.287, 0.159), m['cover'], stack, 0.015)
  block('Climate', (0, 0.016, 0.018), (0.217, 0.073, 0.016), m['brow'], stack, 0.006)
  block('AirPanel', (0, 0.019, 0.023), (0.196, 0.059, 0.011), m['trim'], stack, 0.004)
  # Manual sliders on the selected AT2 style console.
  for j, (x, y, length, knob) in enumerate(
    [
      (-0.036, 0.034, 0.108, -0.079),
      (0.061, 0.034, 0.055, 0.072),
      (-0.044, 0.002, 0.091, -0.02),
      (0.026, 0.002, 0.043, 0.031),
    ]
  ):
    tag = 'Rail' + str(j)
    block(tag, (x, y, 0.029), (length, 0.004, 0.003), m['gasket'], stack, 0.001)
    block(tag + 'Cover', (knob, y, 0.033), (0.009, 0.013, 0.009), m['brow'], stack, 0.002)
    block(tag + 'Tab', (knob, y, 0.038), (0.003, 0.009, 0.003), m['scale'], stack, 0.0006)
    for k in range(6):
      block(
        tag + 'Dash' + str(k),
        (x + length * (k / 5 - 0.47), y + 0.009, 0.029),
        (0.002, 0.003, 0.002),
        m['caution'] if j == 2 and k > 3 else m['raw'],
        stack,
      )
  for j, key in enumerate(('cove', 'lens')):
    block(
      'Cool' + str(j), (0.06 + j * 0.02, 0.002, 0.031), (0.017, 0.012, 0.006), m[key], stack, 0.002
    )
  block('Ash', (0, -0.045, 0.015), (0.131, 0.044, 0.021), m['belt'], stack, 0.005)
  block('AshLip', (0, -0.029, 0.026), (0.113, 0.009, 0.004), m['trim'], stack, 0.001)
  for j, x in enumerate([-0.087, 0.085]):
    lathe(
      'Fittings' + str(j),
      [(0, 0.003), (0, 0.021), (0.012, 0.02), (0.014, 0.017), (0.014, 0.003)],
      m['brow'],
      stack,
      axis=2,
      center=(x, -0.044, 0.016),
      steps=32,
    )
    if j:
      lathe(
        'Lighter',
        [(0, 0.002), (0, 0.013), (0.012, 0.013), (0.014, 0.01), (0.014, 0.002)],
        m['trim'],
        stack,
        axis=2,
        center=(x, -0.044, 0.025),
        steps=36,
      )
    else:
      for i in range(7):
        block(
          'LeftAir' + str(i), (x, -0.056 + i * 0.004, 0.03), (0.028, 0.002, 0.004), m['trim'], stack
        )
  block('Stereo', (0, -0.11, 0.016), (0.194, 0.062, 0.028), m['brow'], stack, 0.005)
  block('Tuner', (0, -0.106, 0.031), (0.113, 0.027, 0.005), m['gloss'], stack, 0.002)
  for i in range(14):
    block(
      'BandMark' + str(i),
      (-0.048 + 0.0074 * i, -0.104, 0.034),
      (0.0014, 0.013 if i % 3 == 0 else 0.008, 0.002),
      m['danger' if i == 4 else 'scale'],
      stack,
    )
  for k in range(5):
    block(
      'Preset' + str(k),
      (-0.044 + 0.022 * k, -0.13, 0.033),
      (0.02, 0.009, 0.014),
      m['trim'],
      stack,
      0.002,
    )
  for j, x in enumerate((-0.074, 0.074)):
    block(
      'SilverEdge' + str(j),
      (x * 1.41, -0.127, 0.021),
      (0.009, 0.101, 0.016),
      m['raw'],
      stack,
      0.003,
    )
    lathe(
      'Tune' + str(j),
      [(0, 0.003), (0, 0.013), (0.015, 0.014), (0.019, 0.011), (0.02, 0.002)],
      m['trim'],
      stack,
      axis=2,
      center=(x, -0.102, 0.026),
      steps=40,
    )
  block('Packet', (0, -0.165, 0.006), (0.18, 0.04, 0.023), m['gasket'], stack, 0.004)
