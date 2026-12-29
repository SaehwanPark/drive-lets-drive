"""A narrow bridge, inset segmented indicators and wrap at the corners."""

from math import pi, sin

from kit import mount, rail, sheet
from profiles import mix, samples
from stencil import Ink

from .cap import skin
from .flank import BACK, elevation


def path(s, u, v, d=0):
  # The leading tip reaches past the seam between side and tail.
  h = mix(0.593 + 0.039 * u * u + 0.042 * u**6 + 0.016 * (1 - u) ** 8, 0.699 - 0.009 * u**2, v)
  a = 0.52 + 0.077 * (1 - v) + 0.008 * (1 - v) ** 6
  angle = mix(a, 1.745, u)
  q = sin(min(pi / 2, angle))
  x, y, z = skin(s * q, h, d, fixed=False)
  if angle > pi / 2:
    x, y, z = elevation(s, BACK - 0.568 * (angle - pi / 2), y)
    x += s * d * 0.52
  return x, y, z


def rear_light(p, m, s, k):
  ctr = (s * 0.524, 0.652, 2.035)
  brake = mount('Brake_' + k, ctr, p)
  repeater = mount('Signal_R' + k, (s * 0.641, 0.642, 2.012), p)

  def strip(tag, a, b, c, e, d, mat, parent=p, n=53):
    ox, oy, oz = (
      (0, 0, 0) if parent == p else (ctr if parent == brake else (s * 0.641, 0.642, 2.012))
    )
    bands = []
    for v in samples(c, e, 9):
      band = []
      for u in samples(a, b, n):
        x, y, z = path(s, u, v, d)
        band.append((x - ox, y - oy, z - oz))
      bands.append(band)
    return sheet(tag + k, bands, m[mat], parent, flip=s < 0)

  strip('Cup', 0, 1, 0, 1, 0.003, 'gasket')
  strip('Injection', 0.005, 0.998, 0.03, 0.972, 0.0061, 'lacquer')
  strip('OuterStop', 0.028, 0.53, 0.663, 0.907, 0.01, 'stop', brake)
  strip('ClearReverser', 0.048, 0.365, 0.24, 0.341, 0.0105, 'reverse')
  strip('Flash', 0.023, 0.536, 0.38, 0.492, 0.011, 'signal', repeater)
  # Horizontal light guide and return along the short inner edge.
  strip('Link', 0.014, 0.882, 0.069, 0.155, 0.0113, 'run')
  strip('Curl', 0.009, 0.022, 0.115, 0.953, 0.0116, 'run')
  strip('TopEdge', 0.023, 0.984, 0.914, 0.954, 0.0119, 'run')
  for i in range(12):
    u = 0.043 + i * 0.039
    rail(
      'Emitter' + str(i) + k,
      [path(s, u, v, 0.013) for v in samples(0.676, 0.88, 5)],
      0.0022,
      m['run'],
      p,
      steps=6,
    )
  for i in range(7):
    u = 0.563 + i * 0.057
    strip('Chevron' + str(i), u, u + 0.023, 0.198, 0.839, 0.011, 'lacquer', n=5)
    rail(
      'CutLens' + str(i) + k,
      [path(s, u, v, 0.014) for v in samples(0.206, 0.823, 7)],
      0.0025,
      m['run'],
      p,
      steps=6,
    )
  strip('Polycarbonate', 0.001, 0.999, 0.006, 0.998, 0.016, 'red')
  # End return around the edge of the transparent cover.
  end = (
    [(u, 0) for u in samples(0, 1, 42)]
    + [(1, v) for v in samples(0.056, 1, 11)]
    + [(u, 1) for u in samples(0.976, 0, 41)]
    + [(0, v) for v in samples(0.93, 0.07, 11)]
  )
  sheet(
    'EdgeLens' + k,
    [[path(s, u, v, d) for u, v in end] for d in (0.001, 0.006, 0.013, 0.016)],
    m['lacquer'],
    p,
    flip=s < 0,
    wrap=True,
  )
  rail('LowerSeal' + k, [path(s, u, 0, 0.005) for u in samples(0, 1, 63)], 0.0018, m['seal'], p)


def bands(p, m):
  for s, k in [(-1, 'L'), (1, 'R')]:
    rear_light(p, m, s, k)
  for tag, low, high, d, mat in [
    ('RedBridge', 0.659, 0.699, 0.006, 'lacquer'),
    ('LightBar', 0.668, 0.68, 0.009, 'run'),
    ('StopBar', 0.685, 0.697, 0.008, 'stop'),
    ('StripGlass', 0.66, 0.699, 0.013, 'red'),
  ]:
    # Slight splay where the centre strip meets each assembly.
    sheet(
      tag,
      [
        [skin(u * sin(0.52 + 0.77 * (0.699 - h)), h, d, fixed=False) for u in samples(-1, 1, 97)]
        for h in samples(low, high, 7)
      ],
      m[mat],
      p,
    )
  # Individual cast capitals follow the curved deck below the red band.
  for i, letter in enumerate('RITTENHOUSE'):
    x = (i - 5) * 0.041
    a = Ink(0.004)
    a.text(letter, 0, 0, 0.016, aspect=1.22, tracking=0.43, weight=0.185)
    place = skin(x / 0.845, 0.608, 0.003)
    mark = a.apply('Type' + str(i), m['foil'], mount('Tag' + str(i), place, p))
    mark.rotation_euler = (-0.564, 0, 0.367 * x)
