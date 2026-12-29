"""Wraparound chambers. A tilted cover, the pockets behind it and the
live elements follow different sections of the nose and rear quarters."""

from math import cos, sin, tau

from kit import mount, rail, sheet
from profiles import mix, samples, stations

from .stamp import panel

# fraction across bumper, lower and upper edges of each bonded lens
clear = stations(
  [
    (0.403, 0.467, 0.473),
    (0.414, 0.458, 0.503),
    (0.476, 0.455, 0.583),
    (0.535, 0.455, 0.601),
    (0.656, 0.46, 0.606),
    (0.759, 0.471, 0.615),
    (0.896, 0.49, 0.62),
    (0.939, 0.508, 0.615),
    (0.982, 0.532, 0.594),
    (0.998, 0.554, 0.573),
  ]
)
red = stations(
  [
    (0.39, 0.687, 0.696),
    (0.416, 0.681, 0.713),
    (0.513, 0.68, 0.781),
    (0.651, 0.681, 0.86),
    (0.723, 0.682, 0.882),
    (0.846, 0.684, 0.89),
    (0.94, 0.692, 0.878),
    (0.991, 0.716, 0.85),
    (0.999, 0.748, 0.809),
  ]
)


def form(back, s, t, v, d):
  a, b = (red if back else clear)(t)
  return panel(back, s * t, mix(a, b, v), d, False)


def local(p, c):
  return tuple(u - v for u, v in zip(p, c, strict=True))


def band(body, name, mat, back, s, lo, hi, ways, depth, res=34):
  ts = samples(lo, hi, res)
  c = form(back, s, (lo + hi) / 2, 0.5, depth)
  base = mount(name, c, body)
  sheet(
    name + 'Panel',
    [[local(form(back, s, t, mix(*ways(t), u), depth), c) for t in ts] for u in samples(0, 1, 8)],
    mat,
    base,
    flip=(s > 0) != back,
  )


def rim(body, a, s, m, back, lo, hi):
  k = ('RearLamp' if back else 'Headlamp') + a
  ts = samples(lo, hi, 71)
  band(body, k + 'Gasket', m['gasket'], back, s, lo, hi, lambda t: (0, 1), 0.006)
  rail(
    k + 'Roll',
    [form(back, s, t, 0, 0.009) for t in ts]
    + [form(back, s, t, 1, 0.009) for t in ts[::-1]]
    + [form(back, s, lo, 0, 0.009)],
    0.0051,
    m['gasket'],
    body,
  )
  cover = []
  for q in samples(0.007, 0.993, 16):
    cover.append(
      [
        form(
          back,
          s,
          t,
          q,
          0.011 + 0.023 * sin(q * 3.14159) ** 0.61 * sin((t - lo) / (hi - lo) * 3.14159) ** 0.36,
        )
        for t in ts
      ]
    )
  sheet(k + 'Shell', cover, m['clear'], body, flip=(s > 0) != back)


def roundel(body, a, s, m, code, t, v, tw, bh, signal):
  name = ('Signal_F' if signal else 'Head_') + a
  c = form(False, s, t, v, 0.018)
  pod = mount(name, c, body)
  for key, material, profile in [
    ('Seal', 'gasket', [(1.14, 0.008), (1.09, 0.014), (0.98, 0.016)]),
    ('Reflector', 'face', [(1, 0.015), (0.88, 0.021), (0.78, 0.019), (0.71, 0.016)]),
    ('Sink', 'dark', [(0.76, 0.019), (0.67, 0.015), (0.59, 0.013)]),
    (
      'Glass',
      'signal' if signal else 'head',
      [(0.655, 0.015), (0.591, 0.019), (0.426, 0.024), (0.22, 0.025), (0.006, 0.026)],
    ),
  ]:
    sheet(
      code + key + a,
      [
        [
          local(form(False, s, t + tw * r * cos(u), v + bh * r * sin(u), d), c)
          for u in [j * tau / 40 for j in range(40)]
        ]
        for r, d in profile
      ],
      m[material],
      pod,
      wrap=True,
      flip=s > 0,
    )
  rail(
    code + 'Core' + a,
    [
      local(form(False, s, t + tw * 0.76 * cos(u), v + bh * 0.76 * sin(u), 0.021), c)
      for u in samples(0, tau, 38)
    ],
    0.002,
    m['shine'],
    pod,
    steps=6,
  )


def front(body, a, s, m):
  rim(body, a, s, m, False, 0.403, 0.998)
  band(body, 'Chamber' + a, m['rim'], False, s, 0.435, 0.976, lambda t: (0.08, 0.92), 0.009)
  band(body, 'MainBeam' + a, m['face'], False, s, 0.445, 0.676, lambda t: (0.108, 0.876), 0.011)
  for j, t in enumerate(samples(0.465, 0.661, 13)):
    rail(
      f'HighBeamRib{a}{j}',
      [form(False, s, t + 0.011 * (v - 0.5), v, 0.013) for v in [0.148, 0.467, 0.832]],
      0.0021,
      m['channel'],
      body,
      steps=6,
    )
  band(body, 'Halogen' + a, m['head'], False, s, 0.538, 0.594, lambda t: (0.285, 0.656), 0.015)
  roundel(body, a, s, m, 'Projector', 0.762, 0.483, 0.068, 0.347, False)
  roundel(body, a, s, m, 'Blink', 0.899, 0.503, 0.047, 0.344, True)
  rail(
    'Moulding' + a,
    [form(False, s, t, 0.036, 0.013) for t in samples(0.424, 0.99, 57)],
    0.0031,
    m['dark'],
    body,
  )


def back(body, a, s, m):
  rim(body, a, s, m, True, 0.39, 0.999)
  band(body, 'ShellRed' + a, m['lacquer'], True, s, 0.419, 0.993, lambda t: (0.067, 0.542), 0.009)
  amber = stations(
    [
      (0.648, 0.672, 0.689),
      (0.724, 0.6, 0.923),
      (0.79, 0.603, 0.94),
      (0.903, 0.594, 0.932),
      (0.944, 0.573, 0.892),
      (0.986, 0.606, 0.802),
    ]
  )
  band(body, 'Signal_R' + a, m['signal'], True, s, 0.648, 0.986, amber, 0.012)
  band(body, 'Apricot' + a, m['whisky'], True, s, 0.648, 0.986, amber, 0.019)
  root = stations(
    [
      (0.487, 0.133, 0.16),
      (0.54, 0.139, 0.441),
      (0.606, 0.102, 0.52),
      (0.72, 0.092, 0.511),
      (0.918, 0.086, 0.505),
      (0.983, 0.114, 0.459),
    ]
  )
  band(body, 'Running' + a, m['run'], True, s, 0.487, 0.983, root, 0.011)
  band(body, 'Brake_' + a, m['stop'], True, s, 0.695, 0.973, lambda t: (0.115, 0.471), 0.014)
  band(body, 'FacetFilm' + a, m['candy'], True, s, 0.483, 0.979, root, 0.018)
  for j, t in enumerate(samples(0.639, 0.83, 9)):
    rail(
      f'Flute{a}{j}',
      [form(True, s, t, v, 0.016) for v in [0.129, 0.273, 0.478]],
      0.0016,
      m['lacquer'],
      body,
      steps=6,
    )
  reverse = stations(
    [(0.461, 0.199, 0.251), (0.535, 0.188, 0.499), (0.584, 0.171, 0.451), (0.599, 0.305, 0.393)]
  )
  band(body, 'BackUp' + a, m['reverse'], True, s, 0.461, 0.599, reverse, 0.021)
  for j, t in enumerate(samples(0.514, 0.584, 5)):
    rail(
      f'Flare{a}{j}',
      [form(True, s, t, v, 0.022) for v in reverse(t)],
      0.0016,
      m['shine'],
      body,
      steps=6,
    )


def build(body, m):
  for a, s in [('L', -1), ('R', 1)]:
    front(body, a, s, m)
    back(body, a, s, m)
