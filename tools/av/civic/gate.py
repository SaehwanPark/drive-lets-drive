"""Folding lower gate, recessed plate and two uninterrupted lamp bands."""

from kit import block, rail

from .ends import center, face
from .forms import bead, ellipse, inset, pad, scallop, span
from .roof import screen
from .sides import SIDES


def gate(m, parent):
  fn = lambda u, t, d=0: face(u, t, d, 1)
  aft = (0, 0, 1)
  # The plate is mounted on a flat land at the bottom of a deep stamping.
  scallop(
    'PlatePocket',
    fn,
    (-0.317, 0.317, 0, 1),
    (-0.285, 0.285, 0.109, 0.791),
    4.8,
    0.049,
    m['coat'],
    m['shade'],
    parent,
    aft,
    32,
  )
  block('PlateBacking', (0, 0.718, 1.996), (0.356, 0.184, 0.034), m['seal'], parent, 0.013)
  block('Registration', (0, 0.718, 2.014), (0.329, 0.161, 0.004), m['reflector'], parent, 0.001)
  for h, tag in SIDES:
    ellipse(
      'PlateBolt' + tag,
      (0.122 * h, 0.787, 2.018),
      (0.005, 0.005, 0.003),
      m['zinc'],
      parent,
      steps=12,
      rings=6,
    )
    block(
      'LightHood' + tag, (0.082 * h, 0.831, 2.015), (0.079, 0.016, 0.058), m['shade'], parent, 0.006
    )
    block(
      'NumberLight' + tag,
      (0.082 * h, 0.822, 2.029),
      (0.063, 0.009, 0.026),
      m['plateLight'],
      parent,
      0.004,
    )
    lamp(parent, m, h, tag)
    rail(
      'GateCut' + tag,
      [fn(h * 0.621, t, 0.002) for t in span(0, 1, 30)],
      0.0033,
      m['gasket'],
      parent,
    )
    rail(
      'GateToe' + tag,
      [fn(h * u, 0.039, 0.0005) for u in span(0, 0.621, 32)],
      0.0021,
      m['gasket'],
      parent,
    )
  rail(
    'LiftGlassSeal', [screen(u, 0, 0, True) for u in span(-1, 1, 96)], 0.007, m['gasket'], parent
  )
  # A small folded chevron identifies the fictional hatch, with no marque.
  for h, tag in SIDES:
    rail(
      'Crest' + tag,
      [fn(u * h, 0.867 + u * 1.28, 0.007) for u in span(0, 0.034, 7)],
      0.004,
      m['foil'],
      parent,
      steps=8,
    )
  ellipse(
    'Barrel', fn(0.224, 0.87, 0.003), (0.012, 0.012, 0.005), m['dark'], parent, steps=18, rings=8
  )


def lamp(parent, m, h, tag):
  aft = (0, 0, 1)

  def fn(u, t, d=0):
    # Accelerate the turn onto the quarter. The outer edge ends nearly
    # parallel to the flank, while the gate joint stays vertical.
    k = max(0, (u - 0.68) / 0.32)
    return face(h * (u + 0.32 * k * k * (1 - k)), t, d, 1)

  zone = (0.317, 1, 0, 1)
  cut = (0.329, 0.992, 0.201, 0.725)
  scallop('LampSeat' + tag, fn, zone, cut, 4.3, 0.032, m['coat'], m['gasket'], parent, aft, 40)
  bead('LampSeal' + tag, fn, cut, 4.3, 0.0006, 0.0037, m['gasket'], parent, 32)
  pad('Garnet' + tag, fn, inset(cut, 0.003), 4.3, 0.001, m['garnet'], parent, aft, 40)

  def optic(u, t, d):
    # The red diffuser spans both parts of the gate. The divider clips
    # straight through it. Only the two *outer* edges have a corner radius.
    bottom = max(0, (0.362 - t) / 0.150)
    top = max(0, (t - 0.557) / 0.153)
    amount = 1 - max(0, 1 - max(bottom, top) ** 2) ** 0.5
    margin = amount * (0.052 if u < 0.621 else 0.059)
    side = 0.621 + (u - 0.621) * (1 - margin / (0.28 if u < 0.621 else 0.36))
    return fn(side, t, d)

  for outer in [False, True]:
    a, b = (0.626, 0.980) if outer else (0.341, 0.616)
    suffix = ('Outer' if outer else 'Inner') + tag
    red = (a, b, 0.216, 0.464)
    clear = (a + 0.012, b - 0.015, 0.486, 0.658)
    center(
      pad(
        ('Brake_' if outer else 'InnerStop') + tag,
        optic,
        red,
        0,
        0.004,
        m['stop' if outer else 'garnet'],
        parent,
        aft,
        22,
      ),
      fn((a + b) / 2, 0.348, 0.004),
    )
    center(
      pad(
        ('Signal_R' if outer else 'BackUp') + tag,
        optic,
        clear,
        4.6,
        0.004,
        m['signal' if outer else 'reverse'],
        parent,
        aft,
        20,
      ),
      fn((a + b) / 2, 0.576, 0.004),
    )
    bead('ClearRim' + suffix, optic, clear, 4.6, 0.006, 0.0025, m['garnet'], parent)
    for j, t in enumerate([0.264, 0.303, 0.342, 0.381, 0.42, 0.519, 0.555, 0.591, 0.627]):
      margin = 0.004 if j < 5 else 0.022
      rail(
        'Return' + suffix + str(j),
        [optic(u, t, 0.0052) for u in span(a + margin, b - margin, 24)],
        0.00125,
        m['prism' if j < 5 else 'flute'],
        parent,
        steps=5,
      )
    pad('Ruby' + suffix, optic, red, 0, 0.008, m['ruby'], parent, aft, 22)
    pad('Crystal' + suffix, optic, clear, 4.6, 0.008, m['smoke'], parent, aft, 22)
  rail(
    'Joint' + tag,
    [fn(0.621, t, 0.008) for t in span(0.200, 0.726, 20)],
    0.0044,
    m['gasket'],
    parent,
  )
  rail(
    'Lid' + tag,
    [fn(u, 0.698, 0.003) for u in span(0.413, 0.935, 32)],
    0.0014,
    m['prism'],
    parent,
    steps=6,
  )
