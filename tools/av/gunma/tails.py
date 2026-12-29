"""Wraparound stop/indicator/reverse lamps with a clear hooked section and high stop."""

from kit import block, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .notch import tail
from .side import END, half

# Horizontal guide starts at the trunk and turns onto the rear quarter at .57.
aperture = stations(
  [
    (0, 0.691, 0.652, 0.657),
    (0.032, 0.707, 0.647, 0.774),
    (0.095, 0.738, 0.646, 0.815),
    (0.214, 0.805, 0.65, 0.828),
    (0.344, 0.877, 0.657, 0.844),
    (0.457, 0.944, 0.665, 0.861),
    (0.574, 1, 0.679, 0.881),
    (0.724, 1.116, 0.696, 0.891),
    (0.857, 1.206, 0.734, 0.891),
    (0.94, 1.249, 0.777, 0.884),
    (0.986, 1.275, 0.822, 0.866),
    (1, 1.277, 0.842, 0.851),
  ]
)


def lens(s, u, v, d):
  a, lo, hi = aperture(u)
  h = mix(lo, hi, v)
  turn = smooth((u - 0.294) / 0.448)
  t = a + (0.046 * v - 0.012) * (1 - smooth(u / 0.365))
  if t <= 1:
    x, y, z = tail(t, h)
  else:
    z = END - (t - 1)
    x, y = half(h, z), h
  w = d + 0.008 * (1 - (v - 0.5) ** 2 * 4)
  return s * (x + w * turn), y, z + w * (1 - turn)


def lamp(p, m, s, key):
  def surface(name, u0, u1, v0, v1, d, matter, node=None, at=(0, 0, 0)):
    def cell(t, k):
      u = mix(u0, u1, t)
      lo = v0(t) if callable(v0) else v0
      hi = v1(t) if callable(v1) else v1
      x, y, z = lens(s, u, mix(lo, hi, k), d)
      return x - at[0], y - at[1], z - at[2]

    sheet(
      # Bind just the upper emitter in each three-piece VA stop to the
      # existing scatter contract. The parent carries the lamp datum.
      ('OuterStop' if name == 'RedUpper' else 'Rear' + name) + key,
      [[cell(u, v) for u in samples(0, 1, 37)] for v in samples(0, 1, 7)],
      m[matter],
      p if node is None else node,
      flip=s < 0,
    )

  def band(name, u0, u1, v, d, r, matter):
    rail(
      'Rear' + name + key, [lens(s, u, v, d) for u in samples(u0, u1, 27)], r, m[matter], p, steps=7
    )

  surface('Bowl', 0, 1, 0, 1, 0.009, 'lacquer')
  us = samples(0, 1, 52)
  perim = [(u, 0) for u in us] + [(1, 1)] + [(u, 1) for u in us[-2::-1]] + [(0, 0)]
  sheet(
    'TailLip' + key,
    [[lens(s, u, v, d) for u, v in perim] for d in (-0.012, 0.01, 0.029)],
    m['lacquer'],
    p,
    flip=s > 0,
  )
  rail('TailJoint' + key, [lens(s, u, v, 0.014) for u, v in perim], 0.005, m['gasket'], p)

  # The clear return next to the trunk narrows sharply at the bottom.
  def rise(t):
    return 0.04 + 0.302 * smooth((t - 0.17) / 0.389) + 0.036 * t * t

  def cap(t):
    return 0.681 + 0.044 * t - 0.058 * t**8

  surface('Silver', 0.022, 0.38, rise, cap, 0.015, 'reflector')
  surface('White', 0.03, 0.089, 0.053, 0.65, 0.019, 'reverse')
  signal = lens(s, 0.223, 0.51, 0.019)
  indicator = mount('Signal_R' + key, signal, p)
  surface('Turn', 0.158, 0.334, 0.429, 0.562, 0.018, 'signal', indicator, signal)
  for j, y in enumerate([0.406, 0.481, 0.545, 0.609, 0.663]):
    band('Prism' + str(j), 0.038, 0.354, y, 0.022, 0.002, 'foil')
  for j in range(7):
    u = 0.114 + j * 0.036
    rail(
      'VerticalPrism' + key + str(j),
      [lens(s, u, v, 0.021) for v in (0.409, 0.648)],
      0.0013,
      m['edge'],
      p,
      steps=6,
    )
  surface('GlassReturn', 0.013, 0.379, rise, cap, 0.027, 'clear')
  # Upper red strip with a hooked outboard return and a narrow lower reflector.
  at = lens(s, 0.427, 0.583, 0.02)
  brake = mount('Brake_' + key, at, p)
  surface('RedUpper', 0.061, 0.536, 0.793, 0.893, 0.018, 'stop', brake, at)
  surface('RedTurn', 0.409, 0.487, 0.184, 0.814, 0.017, 'stop', brake, at)
  surface(
    'RedLower', 0.153, 0.45, 0.076, lambda t: 0.117 + 0.054 * smooth(t), 0.015, 'stop', brake, at
  )
  band('Position', 0.168, 0.514, 0.113, 0.019, 0.005, 'run')
  band('UpperEdge', 0.08, 0.551, 0.926, 0.021, 0.004, 'run')
  surface('HighCover', 0.031, 0.589, 0.727, 0.996, 0.029, 'red')
  surface('LowCover', 0.096, 0.449, 0.014, lambda t: rise(t + 0.12), 0.029, 'red')
  surface('RedCap', 0.386, 1, 0.015, 0.986, 0.031, 'red')
  surface('CornerRecess', 0.605, 0.95, 0.584, 0.771, 0.017, 'lacquer')
  surface('AmberSide', 0.624, 0.905, 0.318, 0.459, 0.015, 'run')
  for j, v in enumerate([0.271, 0.51, 0.787]):
    band('SideBar' + str(j), 0.595, 0.942, v, 0.02, 0.003, 'pearl' if j == 1 else 'lacquer')


def high(p, m):
  # Behind the backlight. The upper surface turns down to meet the parcel shelf.
  closed(
    'StopPod',
    [
      [(0.159 * u, y + 0.007 * u * u, z + 0.058 * v) for u, v in oval(24, 0.44)]
      for y, z in [(0.982, 1.503), (1.096, 1.509), (1.123, 1.463)]
    ],
    m['seal'],
    p,
  )
  block('HighStop', (0, 1.101, 1.551), (0.245, 0.032, 0.022), m['stop'], p, 0.008, (-0.521, 0, 0))
  block('HighSeal', (0, 1.106, 1.562), (0.264, 0.043, 0.008), m['red'], p, 0.003, (-0.521, 0, 0))
