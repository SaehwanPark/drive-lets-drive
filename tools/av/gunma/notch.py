"""B4, 5 and 16. Deck, pressed registration pocket and the bumper cut-outs."""

from math import pi, sin

from kit import block, rail, sheet
from profiles import blend, closed, mix, oval, samples, smooth, stations

from .glass import TRUNK, screen
from .side import END, datum, half, skin, toe

# Height on the outboard section. Backwards throw and rise of the mid-line.
edge = stations(
  [
    (toe(END), 0.171, 0.011),
    (0.264, 0.188, 0.005),
    (0.312, 0.198, 0.002),
    (0.422, 0.212, 0),
    (0.459, 0.214, 0),
    (0.493, 0.207, 0),
    (0.506, 0.194, 0),
    (0.514, 0.171, 0),
    (0.525, 0.139, 0),
    (0.533, 0.136, 0),
    (0.546, 0.15, 0.001),
    (0.585, 0.151, 0.003),
    (0.703, 0.154, 0.006),
    (0.786, 0.15, 0.008),
    (0.818, 0.147, 0.012),
    (0.872, 0.157, 0.016),
    (0.903, 0.158, 0.019),
    (0.926, 0.16, 0.038),
    (0.942, 0.162, 0.058),
    (0.953, 0.151, 0.076),
    (0.959, 0.129, 0.082),
  ]
)


def tail(t, h, out=0):
  a = abs(t)
  length, rise = edge(h)
  q = max(0, (a - 0.752) / 0.248)
  x = (t + (0.251 if t > 0 else -0.251) * q * q * (1 - q)) * half(h, END)
  y = h + rise * (1 - a**4)
  z = END + length * (1 - a**4.2)
  # The stamped number recess flares out towards the lamp overhang.
  r = smooth((h - 0.572) / 0.022) * smooth((0.824 - h) / 0.019)
  width = 0.332 + 0.585 * (h - 0.565)
  z -= 0.068 * smooth((width - abs(x)) / 0.066) * r
  return x, y, z + out


def deck(t, v):
  a = abs(t)
  s = 1 if t >= 0 else -1
  p = screen(False, s * min(1, a / 0.917), 0)
  z = mix(TRUNK, END, v)
  if a > 0.917:
    y, w, _ = datum(TRUNK)
    p = blend(p, (s * w, y, TRUNK), (a - 0.917) / 0.083)
  x, y, z1 = blend(p, tail(t, 0.959), v)
  b, w, _ = datum(z)
  x += s * (w - mix(datum(TRUNK)[1], datum(END)[1], v)) * a**8
  y += (b - mix(datum(TRUNK)[0], datum(END)[0], v)) * a**8
  return x, y + 0.005 * sin(pi * v) * (1 - a**7), z1


def lid(p, m):
  sheet(
    'Deck',
    [[deck(t, v) for t in samples(-1, 1, 86)] for v in samples(0, 1, 31)],
    m['coat'],
    p,
    flip=True,
  )
  u = samples(-1, 1, 136)
  h = sorted(
    set(
      samples(toe(END), 0.959, 78)
      + [
        0.226,
        0.267,
        0.459,
        0.506,
        0.514,
        0.525,
        0.529,
        0.534,
        0.546,
        0.572,
        0.579,
        0.597,
        0.786,
        0.799,
        0.82,
        0.926,
        0.942,
        0.953,
      ]
    )
  )

  def limit(t):
    a = abs(t)
    return (
      toe(END)
      + 0.043 * (1 - smooth((a - 0.91) / 0.084))
      + 0.029 * smooth((a - 0.57) / 0.064) * (1 - smooth((a - 0.864) / 0.047))
    )

  sheet(
    'ClippedRear',
    [
      [tail(t, q + (limit(t) - toe(END)) * max(0, (0.364 - q) / (0.364 - toe(END)))) for t in u]
      for q in h
    ],
    m['coat'],
    p,
  )
  sheet(
    'LipReturn',
    [[tail(t, limit(t) + d, -v) for t in u] for d, v in [(0, 0), (0.004, 0.035), (0.021, 0.115)]],
    m['seal'],
    p,
  )
  for s, key in ((-1, 'L'), (1, 'R')):
    path = [deck(s * 0.929, v) for v in samples(0.007, 1, 28)]
    for q, t in [
      (0.948, 0.943),
      (0.919, 0.894),
      (0.895, 0.853),
      (0.853, 0.807),
      (0.803, 0.762),
      (0.717, 0.708),
      (0.661, 0.682),
      (0.599, 0.625),
      (0.568, 0.584),
      (0.553, 0.535),
      (0.548, 0.468),
      (0.545, 0.298),
      (0.544, 0),
    ]:
      path.append(tail(s * t, q, 0.002))
    rail('LidSplit' + key, path, 0.0042, m['seal'], p)
    rail(
      'FasciaJoin' + key,
      [
        (s * min(0.937, half(y, z) + 0.001), y, z)
        for y, z in [
          (0.555, 1.636),
          (0.554, 1.712),
          (0.552, 1.787),
          (0.563, 1.849),
          (0.636, 1.951),
          (0.655, END),
        ]
      ]
      + [tail(s * a, 0.655, 0.002) for a in samples(0.993, 0.683, 18)],
      0.0028,
      m['pearl'],
      p,
    )
  block('BlackPlate', (0, 0.69, 2.077), (0.365, 0.186, 0.025), m['gasket'], p, 0.007)
  block('Registration', (0, 0.691, 2.092), (0.33, 0.168, 0.009), m['foil'], p, 0.0035)
  closed(
    'PlateBrow',
    [
      [(x, 0.839 + 0.026 * a * u, z + 0.032 * a * v) for u, v in oval(20, 0.48)]
      for x, z, a in [
        (-0.46, 2.115, 0.06),
        (-0.447, 2.117, 0.69),
        (-0.404, 2.12, 0.93),
        (-0.25, 2.13, 1),
        (0, 2.131, 1),
        (0.25, 2.13, 1),
        (0.404, 2.12, 0.93),
        (0.447, 2.117, 0.69),
        (0.46, 2.115, 0.06),
      ]
    ],
    m['coat'],
    p,
  )
  for s in [-1, 1]:
    block(
      'PlateLight' + str(s),
      (0.222 * s, 0.808, 2.132),
      (0.056, 0.009, 0.022),
      m['reflector'],
      p,
      0.003,
    )
  # A generic slash repeats the nose motif.
  closed(
    'Medallion',
    [
      [(0.068 * a * u, 0.921 + 0.035 * a * v, z) for u, v in oval(28)]
      for a, z in ((0.92, 2.141), (1, 2.147), (0.95, 2.154))
    ],
    m['gloss'],
    p,
  )
  ring = [(0.069 * u, 0.921 + 0.035 * v, 2.15) for u, v in oval(32)]
  rail('MedallionEdge', ring + [ring[0]], 0.0037, m['foil'], p)
  rail(
    'Slash',
    [(-0.023, 0.903, 2.156), (0.005, 0.91, 2.156), (0.024, 0.938, 2.156)],
    0.0033,
    m['foil'],
    p,
  )
  # Passenger side fuel door, just below the handle crease.
  loop = [skin(1, 0.831 + 0.084 * u, 1.494 + 0.092 * v, 0.002) for u, v in oval(48, 0.896)]
  rail('FuelCut', loop + [loop[0]], 0.0029, m['seal'], p)
