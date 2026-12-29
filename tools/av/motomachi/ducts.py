"""Intercooler window, indicators, movable front air dam and rear number well."""

from kit import block, mount, rail, sheet
from profiles import oval, samples

from .optical import aperture, origin
from .tooling import brink, face


def liner(frame, m, dies, name, s):
  f = name != 'Tablet'
  rows = []
  for r, d in [(0.849, 0.064), (0.84, 0.094), (0.72, 0.111), (0.354, 0.13), (0.02, 0.132)]:
    rows.append([face(f, *brink(name, s, a, b, r), d) for a, b in dies[name, s]])
  part = 'Inlet' + name + ('R' if s > 0 else 'L')
  sheet(part, rows, m['ash'], frame, flip=f, wrap=True)


def sidelight(frame, m, key, s):
  window = aperture(True, 0.791, 0.408, 0.087, 0.036, s)

  def bead(label, mat, profile):
    return sheet(
      label,
      [[window(k, d, a, b) for a, b in oval(32, 0.595)] for k, d in profile],
      m[mat],
      frame,
      flip=s > 0,
      wrap=True,
    )

  bead(
    'Pocket' + key,
    'gasket',
    [(1.11, 0.096), (1.093, 0.039), (0.973, 0.032), (0.807, 0.047), (0.018, 0.055)],
  )
  origin(
    bead(
      'Signal_F' + key, 'signal', [(0.984, 0.041), (0.829, 0.036), (0.671, 0.034), (0.018, 0.032)]
    ),
    window(0, 0.038, 0, 0),
  )
  bead(
    'MarkerGlass' + key, 'saffron', [(0.989, 0.035), (0.915, 0.029), (0.548, 0.028), (0.026, 0.028)]
  )
  for j in range(9):
    a = (j - 4) * 0.176
    rail(
      f'VerticalRib{key}{j}',
      [window(1, 0.029, a, b) for b in [-0.688, 0.688]],
      0.0015,
      m['pin'],
      frame,
      steps=6,
    )
  for j in range(3):
    rail(
      f'LowerPort{key}{j}',
      [face(True, s * u, 0.321 + j * 0.015, 0.058) for u in samples(0.72, 0.857, 8)],
      0.004,
      m['temper'],
      frame,
    )


def dam(frame, m):
  # The sliding leaf nests behind the fixed lower seal. Its deepest
  # position stays clear of the road even on full ride travel.
  slide = mount('AirDam', (0, 0.227, -2.206), frame)
  line = samples(-1, 1, 60)

  def section(u):
    x, _y, z = face(True, u, 0.19)
    return x, 0.222 + 0.023 * u * u, z

  sheet(
    'LowerValance',
    [
      [(x * k, y + h, z + d) for x, y, z in map(section, line)]
      for k, h, d in [
        (1, 0.058, 0),
        (1, 0.013, -0.007),
        (0.988, 0.004, -0.012),
        (0.968, -0.019, 0.013),
        (0.933, -0.019, 0.053),
        (0.903, -0.008, 0.073),
      ]
    ],
    m['temper'],
    frame,
  )
  sheet(
    'DamLeaf',
    [
      [(k * x, y - 0.227 + h, z + 2.206 + d) for x, y, z in map(section, line)]
      for k, h, d in [
        (0.894, 0.079, 0.054),
        (0.934, 0.017, 0.036),
        (0.938, -0.011, 0.027),
        (0.941, -0.017, 0.019),
        (0.941, -0.022, 0.021),
        (0.884, -0.021, 0.097),
      ]
    ],
    m['rubber'],
    slide,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    block(
      'Actuator' + key, (s * 0.476, 0.278, -2.1), (0.035, 0.096, 0.046), m['gasket'], frame, 0.006
    )
    block('Guide' + key, (s * 0.476, 0.028, 0.098), (0.023, 0.06, 0.024), m['steel'], slide, 0.005)


def plate(frame, m):
  block('Registration', (0, 0.419, 2.266), (0.33, 0.165, 0.009), m['steel'], frame, 0.003)
  block('BackBracket', (0, 0.421, 2.249), (0.354, 0.185, 0.03), m['seal'], frame, 0.011)
  for s, key in [(-1, 'L'), (1, 'R')]:
    block(
      'VentEnd' + key, (s * 0.282, 0.418, 2.24), (0.212, 0.197, 0.045), m['gasket'], frame, 0.016
    )
    for i in range(3):
      block(
        f'Slat{key}{i}',
        (s * 0.281, 0.351 + i * 0.07, 2.27),
        (0.198, 0.035, 0.038),
        m['temper'],
        frame,
        0.013,
      )
    block(
      'PlateLight' + key,
      (s * 0.108, 0.518, 2.268),
      (0.048, 0.009, 0.026),
      m['reflector'],
      frame,
      0.004,
    )
    block('Clamp' + key, (s * 0.116, 0.464, -2.324), (0.036, 0.076, 0.031), m['dark'], frame, 0.004)
  block('FrontPlinth', (0, 0.461, -2.331), (0.342, 0.085, 0.018), m['temper'], frame, 0.007)
  for s, key in [(-1, 'L'), (1, 'R')]:
    block(
      'Bolt' + key, (s * 0.111, 0.463, -2.339), (0.018, 0.009, 0.0018), m['gasket'], frame, 0.00051
    )


def build(frame, m, dies):
  liner(frame, m, dies, 'Tablet', 1)
  liner(frame, m, dies, 'Mouth', 1)
  for s, key in [(-1, 'L'), (1, 'R')]:
    liner(frame, m, dies, 'Cooler', s)
    sidelight(frame, m, key, s)
    block('Collar' + key, (s * 0.263, 0.338, -2.23), (0.068, 0.156, 0.049), m['seal'], frame, 0.018)
  block('Core', (0, 0.349, -2.205), (0.811, 0.167, 0.04), m['ash'], frame, 0.014)
  for i in range(13):
    rail(
      'CoolantTube' + str(i),
      [face(True, q, 0.28 + 0.01 * i, 0.087) for q in samples(-0.442, 0.442, 24)],
      0.0021,
      m['temper'],
      frame,
      steps=6,
    )
  rail(
    'Condenser',
    [
      (x, y, -2.237)
      for x, y in [
        (-0.218, 0.301),
        (0.182, 0.301),
        (0.195, 0.309),
        (0.197, 0.323),
        (0.185, 0.333),
        (-0.241, 0.333),
      ]
    ],
    0.006,
    m['titanium'],
    frame,
  )
  dam(frame, m)
  plate(frame, m)
