"""Deep right-hand binnacle with two pointer movements.

G12 supplies the fine ivory markings and the arrangement. The illuminated
windows are the game's own speed, gear and rpm readouts. The speed needle
runs against a physical stop above 180, independent of the HUD scale.
"""

from math import cos, sin

from kit import block, lathe, material, mesh, mount, rail

from .sections import outline, softened, steps

PANEL = (0, -0.333, -0.621)

# Upright figures drawn for the small printed cards. The paths follow the
# slightly rounded, wider-than-tall numerals of the two 1983-era scales.
TYPES = {
  '0': ('216172786929181221',),
  '1': ('234149', '1969'),
  '2': ('132161727465171979',),
  '3': ('116172746576786919', '3565'),
  '4': ('6169', '611777'),
  '5': ('7111146475786919',),
  '6': ('71211218296978766415',),
  '7': ('11717239',),
  '8': ('216172746525141221', '256576786929181625'),
  '9': ('1969787261211214256574',),
  ':': ('4344', '4748'),
  'k': ('1119', '1563', '3479'),
  'm': ('1913243439', '34536469'),
  '/': ('1971',),
  'h': ('1119', '15657679'),
  'x': ('1379', '7319'),
  'r': ('19133473',),
  'p': ('191363746616',),
  'R': ('19116172745515', '4579'),
}


def lettering(tag, word, x, y, z, height, mat, parent):
  marks = []
  faces = []
  k = height / 8
  weight = 0.062 * height

  def point(i, path, offset):
    return x + offset + (int(path[i]) - 4) * k, y + (5 - int(path[i + 1])) * k

  for j, ch in enumerate(word):
    u = (j - (len(word) - 1) / 2) * 8.4 * k
    for path in TYPES[ch]:
      for i in range(2, len(path), 2):
        p, q = point(i - 2, path, u), point(i, path, u)
        a, b = q[0] - p[0], q[1] - p[1]
        length = (a * a + b * b) ** 0.5
        if length < 1e-8:
          continue
        a, b = a / length * weight, b / length * weight
        n = len(marks)
        marks.extend(
          [
            (p[0] - 0.4 * a - b, p[1] - 0.4 * b + a, z),
            (p[0] - 0.4 * a + b, p[1] - 0.4 * b - a, z),
            (q[0] + 0.4 * a + b, q[1] + 0.4 * b - a, z),
            (q[0] + 0.4 * a - b, q[1] + 0.4 * b + a, z),
          ]
        )
        faces.append((n, n + 1, n + 2, n + 3))
  return mesh(tag, marks, faces, mat, parent)


def meter(speed, plate, m):
  tag = 'RoadSpeed' if speed else 'EngineSpeed'
  x = -0.06 if speed else 0.06
  y = 0.009
  start = 3.47 if speed else 3.45
  sweep = 3.69 if speed else 3.655
  n = 45 if speed else 80
  for i in range(n + 1):
    major = i % (5 if speed else 10) == 0
    a = start - i * sweep / n
    c, s = cos(a), sin(a)
    ink = m['scale']
    long = 0.0055 if major else 0.0026
    if not speed and i >= 70:
      ink = m['caution' if i < 75 else 'danger']
      long = 0.006
    r = 0.049 - long * 0.5
    block(
      tag + str(i),
      (x + r * c, y + r * s, -0.012),
      (long, 0.00175 if major else 0.00092, 0.00054),
      ink,
      plate,
      0,
      (0, 0, a),
    )
    if major and i != 0:
      value = str(i * 4 if speed else i // 10)
      r = 0.034 if len(value) > 2 else 0.0367
      lettering(
        tag + 'Label' + value,
        value,
        x + c * r,
        y + s * r,
        -0.01165,
        0.0049 if speed else 0.0062,
        m['scale'],
        plate,
      )
  lettering(
    tag + 'Unit', 'km/h' if speed else 'x1000rpm', x, -0.009, -0.0117, 0.0035, m['scale'], plate
  )
  block(tag + 'Mask', (x, -0.0246, -0.008), (0.049, 0.021, 0.010), m['gloss'], plate, 0.002)
  block(tag + 'Slot', (x, -0.0246, -0.0027), (0.045, 0.018, 0.002), m['gasket'], plate, 0.0006)
  hub = mount(tag, (x, y, -0.0065), plate)
  hub['start'] = start
  hub['sweep'] = sweep * (240 / 180 if speed else 1)
  if speed:
    hub['limitFraction'] = 180 / 240
  hub.rotation_euler[1] = -start
  outline(
    tag + 'Pin',
    [(-0.011, -0.0017, 0), (0.045, -0.00045, 0), (0.045, 0.00045, 0), (-0.011, 0.0017, 0)],
    (0, 0, 0.0012),
    m['needle'],
    hub,
  )
  lathe(
    tag + 'Socket',
    [(0, 0.0005), (0, 0.005), (0.002, 0.0052), (0.003, 0.004), (0.003, 0.0005)],
    m['brow'],
    hub,
    axis=2,
    steps=24,
  )


def boxes(plate, m):
  block('GateWindow', (0, -0.001, -0.009), (0.021, 0.03, 0.006), m['iron'], plate, 0.002)
  block('GateBlack', (0, -0.001, -0.005), (0.018, 0.028, 0.004), m['cove'], plate, 0.0015)
  for j, (x, turn) in enumerate([(-0.124, 0.871), (0.105, 0.462), (0.134, -0.52)]):
    tag = 'Checks' + str(j)
    block(tag, (x, -0.018, -0.011), (0.027, 0.021, 0.002), m['trim'], plate, 0.0008)
    for i, t in enumerate(steps(6, -0.71, 0.71)):
      block(
        tag + 'Arc' + str(i),
        (x + 0.013 * sin(t), -0.026 + 0.013 * cos(t), -0.0097),
        (0.0008, 0.002, 0.0004),
        m['scale'],
        plate,
        0,
        (0, 0, -t),
      )
    block(
      tag + 'Pin',
      (x - 0.006 * sin(turn), -0.026 + 0.006 * cos(turn), -0.009),
      (0.0012, 0.014, 0.0006),
      m['needle'],
      plate,
      0,
      (0, 0, turn),
    )
  for i in range(4):
    block(
      'Annunciator' + str(i),
      (-0.137 + (i % 2) * 0.012, 0.023 + (i // 2) * 0.013, -0.011),
      (0.009, 0.007, 0.002),
      m['oxblood'] if i == 0 else m['brow'],
      plate,
      0.0007,
    )
  for i in (-1, 1):
    block(
      'IdleLamp' + str(i),
      (i * 0.009, 0.047, -0.011),
      (0.011, 0.005, 0.002),
      m['trim'],
      plate,
      0.0007,
    )
  rail(
    'ResetPin',
    [(-0.006, -0.037, -0.01), (-0.006, -0.037, 0.016)],
    0.0026,
    m['brow'],
    plate,
    steps=10,
  )


def hardware(parent, m):
  for s, key in [(-1, 'Wiper'), (1, 'Beam')]:
    x = s * 0.181
    pad = mount(key + 'Block', (x, 0.009, 0.048), parent)
    outline(
      key + 'Housing',
      [
        (s * x, y, 0)
        for x, y in softened(
          [(-0.032, -0.077), (0.043, -0.077), (0.032, 0.072), (-0.034, 0.072)], 0.012
        )
      ],
      (0, 0, -0.051),
      m['trim'],
      pad,
      0.0014,
    )
    for j, y in enumerate((-0.033, 0.036)):
      tag = key + str(j)

      def part(name, profile, mat, tag=tag, y=y, pad=pad):
        lathe(tag + name, profile, m[mat], pad, axis=2, center=(0, y, 0), steps=42)

      part(
        'Bezel',
        [(-0.003, 0.021), (-0.001, 0.029), (0.002, 0.030), (0.003, 0.029), (0.003, 0.023)],
        'reveal',
      )
      part('Ring', [(0, 0.002), (0, 0.026), (0.006, 0.027), (0.008, 0.024), (0.008, 0.002)], 'brow')
      part(
        'Knob',
        [(0.005, 0.001), (0.006, 0.023), (0.015, 0.022), (0.017, 0.019), (0.017, 0.001)],
        'cover',
      )
      tilt = -0.46 if j else 0.117 * s
      block(tag + 'Fin', (0, y, 0.017), (0.009, 0.039, 0.009), m['trim'], pad, 0.003, (0, 0, tilt))
      block(
        tag + 'Index',
        (-0.013 * sin(tilt), y + 0.013 * cos(tilt), 0.0215),
        (0.003, 0.008, 0.0008),
        m['scale'],
        pad,
        0,
        (0, 0, tilt),
      )
      if j:
        continue
      for k, a in enumerate(steps(7, -2.48, 2.48)):
        block(
          tag + 'Index' + str(k),
          (0.027 * sin(a), y + 0.027 * cos(a), 0.004),
          (0.0012, 0.002, 0.0005),
          m['scale'],
          pad,
          0,
          (0, 0, -a),
        )


def binnacle(cabin, m):
  m.update(
    scale=material('Ivory print', 0xD8D5C7, 0.499, 0.05, 0x907E6E),
    needle=material('White enamel', 0xFDF8E6, 0.412, 0.12, 0xDB9764),
    danger=material('Ends', 0xCF3C1A, 0.423, 0.048, 0x892115),
    caution=material('Graduations', 0xD28D29, 0.485, 0.018, 0xB56D18),
  )
  plate = mount('DialMount', PANEL, cabin)
  plate.rotation_euler[0] = -0.19
  block('Division', (0, 0.005, -0.025), (0.414, 0.154, 0.024), m['cove'], plate, 0.008)
  for i in range(39):
    block(
      'Stria' + str(i),
      (-0.138 + i * 0.00726, 0.01, -0.0126),
      (0.0007, 0.124, 0.0004),
      m['brow'],
      plate,
    )
  block('BinnacleRoof', (0, 0.081, 0.008), (0.419, 0.019, 0.161), m['crown'], plate, 0.007)
  block('Shade', (0, 0.071, 0.013), (0.306, 0.008, 0.149), m['belt'], plate, 0.003)
  block('BinnacleEdge', (0, 0.08, 0.086), (0.412, 0.018, 0.016), m['cover'], plate, 0.007)
  block('BinnacleLower', (0, -0.058, 0.02), (0.39, 0.021, 0.129), m['crown'], plate, 0.007)
  for s in (-1, 1):
    block(
      'Tunnel' + str(s), (s * 0.151, 0.007, 0.006), (0.012, 0.145, 0.123), m['gasket'], plate, 0.004
    )
  for speed in (True, False):
    meter(speed, plate, m)
  boxes(plate, m)
  hardware(plate, m)
