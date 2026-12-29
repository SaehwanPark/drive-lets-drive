"""Executive audio/navigation stack. Stationary climate page with recessed readout."""

from kit import block, lathe, material, mount, rail
from profiles import closed, oval
from stencil import Ink


def outlet(tag, p, m, x, y, z, w, h):
  block('VentLiner' + tag, (x, y, z), (w, h, 0.024), m['gasket'], p, 0.011)
  for i in range(5):
    v = h * (i - 2) / 5.6
    block(
      f'Louvre{tag}{i}',
      (x, y + v, z + 0.014),
      (w - 0.009, 0.0036, 0.014),
      m['trim'],
      p,
      0.00125,
      (-0.19, 0, 0),
    )
  for i in [-1, 1]:
    block(
      f'Web{tag}{i}',
      (x + i * w * 0.231, y, z + 0.011),
      (0.003, h - 0.011, 0.008),
      m['grain'],
      p,
      0.0012,
    )
  block('VentKnob' + tag, (x, y, z + 0.022), (0.027, 0.006, 0.011), m['cast'], p, 0.002)


def cluster(p, m):
  # This is a static equipment study, not the route map or a second HUD.
  block('DisplayRim', (0, 0.033, 0.012), (0.185, 0.113, 0.012), m['gloss'], p, 0.005)
  block('ClimateLCD', (0, 0.033, 0.019), (0.154, 0.087, 0.005), m['polar'], p, 0.002)
  text = Ink(0.022)
  text.text('CLIMATE', 0, 0.063, 0.0067, weight=0.13)
  text.text('22.0', -0.033, 0.038, 0.014, weight=0.108)
  text.text('21.5', 0.033, 0.038, 0.014, weight=0.108)
  text.text('AUTO', -0.048, 0.005, 0.0071)
  text.text('A/C', 0.054, 0.005, 0.0071)
  for j in range(4):
    x = -0.012 + j * 0.008
    text.line((x, 0.002), (x, 0.002 + 0.002 * (j + 1)), 0.0049)
  text.apply('LCDCharacters', m['backlit'], p)
  bar = Ink(0.0222)
  for h in [0.018, 0.054]:
    bar.line((-0.074, h), (0.074, h), 0.0013)
  bar.apply('Rules', m['cyan'], p)
  block('Recess', (0, 0.173, 0.006), (0.222, 0.038, 0.027), m['liner'], p, 0.011)
  clock = Ink(0.02)
  clock.text('10:24', 0, 0.174, 0.011, aspect=0.537, weight=0.122)
  clock.apply('CrystalClock', m['cyan'], p)
  symbols = Ink(0.029)
  for sign, keys in [(-1, ['TEMP', 'MAP', 'ZOOM', 'SET']), (1, ['INFO', 'MENU', 'ZOOM', 'OFF'])]:
    z = 0.02
    for j, label in enumerate(keys):
      x = sign * 0.109
      y = 0.067 - j * 0.023
      block(label + str(sign), (x, y, z), (0.035, 0.018, 0.014), m['trim'], p, 0.004)
      symbols.text(label, x, y, 0.0042, aspect=0.614, weight=0.148)
    outlet('Central' + str(sign), p, m, sign * 0.077, 0.123, 0.011, 0.109, 0.054)
  block('WarningKey', (0, 0.123, 0.02), (0.032, 0.047, 0.019), m['trim'], p, 0.005)
  triangle = Ink(0.03)
  a = [(-0.008, 0.118), (0, 0.132), (0.008, 0.118)]
  for j in range(3):
    triangle.line(a[j], a[(j + 1) % 3], 0.0016)
  triangle.apply('HazardMark', m['stopRed'], p)
  for i, x in enumerate([-0.106, 0, 0.106]):
    y = -0.045 if x else -0.094
    lathe(
      'Rotor' + str(i),
      [(0.006, 0.001), (0.008, 0.02), (0.031, 0.0195), (0.035, 0.017), (0.034, 0.001)],
      m['graphite'],
      p,
      axis=2,
      center=(x, y, 0),
      steps=48,
    )
    lathe(
      'SelectorRing' + str(i),
      [(0.031, 0.017), (0.031, 0.019), (0.035, 0.019), (0.036, 0.018), (0.036, 0.017)],
      m['foil'],
      p,
      axis=2,
      center=(x, y, 0),
      steps=48,
    )
  for i, t in enumerate(['CD', 'AM', 'FM', 'AUX', 'VOL']):
    x = (i - 2) * 0.032
    block('Stereo' + str(i), (x, -0.04, 0.021), (0.031, 0.019, 0.012), m['grain'], p, 0.004)
    symbols.text(t, x, -0.04, 0.005)
  block('SlotCD', (0, -0.059, 0.015), (0.158, 0.004, 0.008), m['gasket'], p, 0.001)
  for i, t in enumerate(['AUTO', 'DUAL', 'A/C', 'FAN', 'OFF', 'MODE']):
    x = (i - 2.5) * 0.038
    y = -0.137 + abs(x) * 0.166
    block(
      'AirKey' + str(i),
      (x, y, 0.019),
      (0.037, 0.027, 0.017),
      m['seat'],
      p,
      0.005,
      (0, 0, 0.165 if x > 0 else -0.165),
    )
    symbols.text(t, x, y, 0.0051)
  symbols.apply('EquipmentMarkings', m['backlit'], p)


def build(parent, m):
  m.update(
    polar=material('LCDGlass', 0x243D55, 0.226, 0.233, 0x122033),
    backlit=material('Keys', 0xD9DEE4, 0.45, 0.02, 0x757E88),
    cyan=material('VFD', 0xB8E2F4, 0.368, 0.127, 0x75B7D3),
  )
  p = mount('Central', (0, 0.878, -0.484), parent)
  p.rotation_euler.x = -0.199
  closed(
    'CentreBridge',
    [
      [((w + 0.002 * v) * u, y, -0.061 + 0.073 * v) for u, v in oval(38, 0.236)]
      for y, w in [
        (-0.311, 0.12),
        (-0.186, 0.129),
        (-0.116, 0.138),
        (0.032, 0.143),
        (0.122, 0.157),
        (0.173, 0.15),
        (0.195, 0.124),
        (0.199, 0.111),
      ]
    ],
    m['trim'],
    p,
  )
  cluster(p, m)
  rail(
    'CheekStripe',
    [
      (x, y, 0.016)
      for x, y in [
        (-0.121, -0.154),
        (-0.097, -0.162),
        (-0.032, -0.177),
        (0, -0.18),
        (0.032, -0.177),
        (0.097, -0.162),
        (0.121, -0.154),
      ]
    ],
    0.0027,
    m['dark'],
    p,
  )
  block('Cubby', (0, -0.25, 0.011), (0.229, 0.123, 0.028), m['timber'], p, 0.012)
  block('Catch', (0, -0.278, 0.031), (0.056, 0.014, 0.014), m['lip'], p, 0.005)
