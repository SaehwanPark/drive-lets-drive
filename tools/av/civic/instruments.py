"""Three pale instrument faces. Only the two measured values have needles."""

from itertools import pairwise
from math import cos, pi, sin, sqrt

from kit import block, lathe, material, mesh, mount

from .forms import ellipse

DIAL = (0, -0.277, -0.618)
START, SWEEP = -0.79 * pi, 1.42 * pi
# Short strokes engraved in the plates. Numbers match the game scales.
GLYPHS = {
  '0': ('163645413010010516',),
  '1': ('042620', '1030'),
  '2': ('0516364544010040',),
  '3': ('063645443342413000', '1333'),
  '4': ('3630', '360242'),
  '5': ('4606033342413000',),
  '6': ('36160501103041423303',),
  '7': ('064610',),
  '8': ('163645443313040516', '133342413010010213'),
  '9': ('1030414536160504133344',),
  'K': ('0600', '460340'),
  'M': ('0006234640',),
  'H': ('0600', '4640', '0343'),
  'R': ('00063645443303', '2340'),
  'P': ('00063645443303',),
  'X': ('0640', '4600'),
  '/': ('0046',),
  'E': ('46060040', '0333'),
  'F': ('000646', '0333'),
  'C': ('461605011040',),
}


class Ink:
  def __init__(self):
    self.points, self.faces = [], []

  def line(self, a, b, width, z=-0.0047):
    x, y = a
    u, v = b
    dx, dy = u - x, v - y
    length = sqrt(dx * dx + dy * dy)
    if length < 1e-7:
      return
    q = width / (2 * length)
    start = len(self.points)
    for px, py, side in [(x, y, 1), (x, y, -1), (u, v, -1), (u, v, 1)]:
      self.points.append((px - dy * q * side, py + dx * q * side, z))
    self.faces.append((start, start + 1, start + 2, start + 3))

  def print(self, words, x, y, scale):
    for i, char in enumerate(words):
      for path in GLYPHS[char]:
        pts = [
          (
            x + ((i + 0.5 - len(words) / 2) * 6 + int(path[j]) - 2) * scale,
            y + (int(path[j + 1]) - 3) * scale,
          )
          for j in range(0, len(path), 2)
        ]
        for a, b in pairwise(pts):
          self.line(a, b, 1.02 * scale)

  def apply(self, name, m, parent):
    mesh(name, self.points, self.faces, m, parent)


def card(name, x, radius, m, frame):
  lathe(
    name + 'Rim',
    [
      (-0.016, radius + 0.004),
      (-0.001, radius + 0.004),
      (0.001, radius + 0.002),
      (0.001, radius),
      (-0.005, radius - 0.001),
      (-0.013, radius - 0.001),
    ],
    m['seal'],
    frame,
    axis=2,
    center=(x, 0, 0),
    steps=72,
  )
  lathe(
    name + 'Card',
    [(-0.011, 0.001), (-0.011, radius), (-0.005, radius), (-0.005, 0.001)],
    m['card'],
    frame,
    axis=2,
    center=(x, 0, 0),
    steps=72,
  )


def major(name, speed, m, frame, ink, danger):
  x = -0.06 if speed else 0.06
  card(name, x, 0.055, m, frame)
  mount(name, (x, 0, 0.009), frame)

  def point(a, r):
    return x + cos(a) * r, sin(a) * r

  divisions = 60 if speed else 40
  for i in range(divisions + 1):
    angle = START - SWEEP * i / divisions
    major = i % 5 == 0
    brush = danger if not speed and i >= 33 else ink
    brush.line(
      point(angle, 0.043 if major else 0.047), point(angle, 0.052), 0.0014 if major else 0.00064
    )
    if major and (not speed or i % 10 == 0):
      brush.print(str(i * 4 if speed else i // 5), *point(angle, 0.036), 0.00116)
  if not speed:
    for i in range(33, 40):
      danger.line(
        point(START - SWEEP * i / 40, 0.050), point(START - SWEEP * (i + 1) / 40, 0.050), 0.0038
      )
  ink.print('KM/H' if speed else 'X1000RPM', x, 0.017, 0.00071)
  block(
    name + 'Counter',
    (x, -0.0246, -0.003),
    (0.043 if speed else 0.047, 0.018, 0.003),
    m['seal'],
    frame,
    0.0012,
  )
  needle = mount('RoadSpeed' if speed else 'EngineSpeed', (x, 0, -0.001), frame)
  needle['start'], needle['sweep'] = START, SWEEP
  needle.rotation_euler.y = -(START if speed else START - SWEEP * 850 / 8000)
  mesh(
    name + 'Needle',
    [(-0.010, -0.002, 0), (0.048, -0.0007, 0), (0.048, 0.0007, 0), (-0.010, 0.002, 0)],
    [(0, 1, 2, 3)],
    m['needle'],
    needle,
  )
  ellipse(
    name + 'Boss', (0, 0, 0.001), (0.006, 0.006, 0.0023), m['black'], needle, steps=20, rings=9
  )


def cluster(cabin, m):
  m.update(
    card=material('Warm ivory', 0xCECDC4, 0.48, 0, 0x66523A),
    ink=material('Carbon', 0x15191C, 0.58),
    needle=material('Vermilion', 0xDC2D0E, 0.34, 0.08, 0xDD310B),
  )
  frame = mount('DialMount', DIAL, cabin)
  frame.rotation_euler.x = -0.19
  ink, danger = Ink(), Ink()
  block('DialPan', (-0.032, -0.001, -0.025), (0.385, 0.144, 0.027), m['seal'], frame, 0.012)
  major('Speedometer', True, m, frame, ink, danger)
  major('Tachometer', False, m, frame, ink, danger)
  card('Services', -0.165, 0.041, m, frame)
  # A single auxiliary face for the period fuel and temperature graphics.
  # Leave these unmeasured scales unpopulated instead of faking telemetry.
  for k, legend in [(-1, 'CH'), (1, 'EF')]:
    for i in range(9):
      t = i / 8
      x = -0.165 + (t - 0.5) * 0.049
      y = k * (0.015 + 0.006 * sin(t * pi))
      ink.line((x, y), (x, y + k * (0.0048 if i % 4 == 0 else 0.0025)), 0.001)
    for side, char in zip([-1, 1], legend):
      ink.print(char, -0.165 + side * 0.024, k * 0.008, 0.00093)
  ink.apply('DialPrinting', m['ink'], frame)
  danger.apply('RedBand', m['needle'], frame)
  block('GearWindow', (0, -0.001, -0.0025), (0.016, 0.025, 0.004), m['seal'], frame, 0.001)
  for index in range(5):
    block(
      'CheckWindow' + str(index),
      (0.134, 0.031 - index * 0.016, -0.009),
      (0.019, 0.009, 0.004),
      m['black'],
      frame,
      0.0018,
    )
