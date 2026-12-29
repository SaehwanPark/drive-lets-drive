"""White scales with vermilion pointers and the game's digital strip.
All marks are drawn on the inclined instrument plane, in metres."""

from math import cos, radians, sin

from kit import block, lathe, material, mesh, mount
from stencil import Ink


def build(cabin, ref, m):
  dial = mount('DialMount', (0, 0.96 - ref[1], -0.483 - ref[2]), cabin)
  dial.rotation_euler.x = -0.19
  glass = material('InstrumentBlack', 0x0D1019, 0.58)
  ink = material('WhiteEL', 0xEFF6FF, 0.479, 0.047, 0xCBD6DE)
  tick = material('Wheat', 0xDD9B44, 0.42, 0.18, 0xA67131)
  signal = material('SignalRed', 0xEF2926, 0.412, 0.063, 0xDC100A)
  block('InstrumentCover', (0, 0.036, -0.04), (0.389, 0.161, 0.026), m['liner'], dial, 0.012)

  def graduated(label, x, y, r, low, span, marks, scale, window):
    start = radians(low)
    sweep = radians(span)
    dim = Ink(-0.0159)
    major = Ink(-0.0157)
    stop = Ink(-0.0158)
    rev = label == 'EngineSpeed'
    lathe(
      'Face' + label,
      [(-0.027, 0.0001), (-0.027, r), (-0.017, r), (-0.017, 0.0001)],
      glass,
      dial,
      axis=2,
      center=(x, y, 0),
      steps=88,
    )

    def at(q, j):
      a = start - sweep * j / (marks * 10)
      return x + r * q * cos(a), y + r * q * sin(a)

    for j in range(marks * 10 + 1):
      k = j % 10
      if rev and j >= 63:
        stop.line(at(0.992, j), at(0.884, j), 0.0021)
      elif k == 0:
        major.line(at(0.99, j), at(0.878, j), 0.00173)
      else:
        dim.line(at(0.977, j), at(0.904 if k == 5 else 0.94, j), 0.00082)
      if not k:
        u, v = at(0.734 if rev else 0.749, j)
        major.text(
          str(j // 10 if rev else j * 2),
          u,
          v,
          0.00724 if rev else 0.00591,
          aspect=0.68 if rev else 0.555,
          weight=0.126,
          tracking=0.216,
        )
    major.text('X1000R/MIN' if rev else 'KM/H', x, y + 0.0167, 0.00427, aspect=0.584)
    major.apply('Digits' + label, ink, dial)
    dim.apply('Scale' + label, tick, dial)
    if rev:
      stop.apply('LimitBand', signal, dial)
    needle = mount(label, (x, y, -0.0117), dial)
    needle.rotation_euler.y = -start
    needle['start'] = start
    needle['sweep'] = sweep * scale
    needle['limitFraction'] = min(1, 1 / scale)
    needle['windowX'] = window
    needle['windowY'] = -4.6
    mesh(
      'Blade' + label,
      [
        (-0.011, -0.0021, 0),
        (r * 0.896, -0.00069, 0),
        (r * 0.896, 0.00069, 0),
        (-0.011, 0.0021, 0),
      ],
      [(0, 1, 2, 3)],
      signal,
      needle,
    )
    lathe(
      'Pin' + label,
      [(-0.002, 0.0004), (-0.002, 0.0057), (0.003, 0.0054), (0.004, 0.003), (0.004, 0.00036)],
      m['black'],
      needle,
      axis=2,
      steps=24,
    )
    block(
      'Display' + label,
      (window / 1000, -0.0046, -0.0039),
      (0.047, 0.019, 0.0037),
      glass,
      dial,
      0.0012,
    )

  # The 260 km/h scale ends before the existing 280 km/h display range.
  # The seven-thousand virtual instrument reads on a printed 0–8 scale.
  graduated('RoadSpeed', 0, 0.036, 0.0685, 193, 206, 13, 280 / 260, 36)
  graduated('EngineSpeed', -0.119, 0.009, 0.0476, 226, 185, 8, 7 / 8, -37)
  block('GearWindow', (0, -0.001, -0.0032), (0.018, 0.027, 0.003), m['gasket'], dial, 0.0012)
  for i, (label, title, y, a) in enumerate(
    [('Tank', 'E/F', 0.044, 68), ('Heat', 'C/H', -0.004, 95)]
  ):
    x = 0.112
    card = Ink(-0.0151)
    hand = Ink(-0.013)
    for j in range(13):
      a0 = radians(151 - 10 * j)
      r = 0.026

      def at(v, x=x, y=y, w=a0):
        return x + v * cos(w), y + v * sin(w)

      card.line(at(r), at(r - (0.005 if j % 6 == 0 else 0.002)), 0.0009)
      if j % 12 == 0:
        u, v = at(0.017)
        card.text(title[j // 12 * 2], u, v, 0.0059)
    card.apply(label + 'Card', ink, dial)
    hand.line((x, y), (x + 0.023 * cos(radians(a)), y + 0.023 * sin(radians(a))), 0.0019)
    hand.apply(label + 'Hand', signal, dial)
