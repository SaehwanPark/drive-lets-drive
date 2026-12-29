"""B96–105, 141–150. Flared spoke feet, through-drilled plates, fixed bridges."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount
from profiles import closed, mix, oval, samples


def land(name, spin, s, rings, mat, steps=100):
  return lathe(name, [(s * x, r) for x, r in rings], mat, spin, steps=steps)


def tyre(spin, m, s, k):
  side = [
    (0.093, 0.245),
    (0.101, 0.251),
    (0.101, 0.264),
    (0.103, 0.274),
    (0.105, 0.288),
    (0.1045, 0.304),
    (0.102, 0.315),
    (0.099, 0.321),
    (0.092, 0.327),
    (0.084, 0.329),
    (0.074, 0.33),
  ]
  face = [(-x, r) for x, r in side]
  for x in (-0.051, -0.014, 0.019, 0.052):
    face.extend([(x - 0.005, 0.33), (x - 0.003, 0.323), (x + 0.003, 0.323), (x + 0.005, 0.33)])
  lathe('Tyre_' + k, face + side[::-1], m['tread'], spin, steps=112)
  for j, (r, x, d) in enumerate(
    [(0.264, 0.1013, 0.0013), (0.272, 0.103, 0.001), (0.285, 0.105, 0.0015), (0.309, 0.1041, 0.001)]
  ):
    land(
      f'MouldLine{j}' + k,
      spin,
      s,
      [(x - 0.0019, r), (x + 0.00025, r), (x + 0.00025, r + d), (x - 0.0019, r + d)],
      m['wall'],
    )
  # The two outer blocks end in an oblique channel that thins at the shoulder.
  p, f = [], []
  for h in (-1, 1):
    for j in range(62):
      t = tau * (j + 0.27 * h) / 62
      for x, r, a in [
        (0.057, 0.33016, 0.046),
        (0.076, 0.33007, 0.039),
        (0.084, 0.32917, 0.031),
        (0.092, 0.32723, 0.021),
        (0.099, 0.32123, 0.008),
        (0.102, 0.3152, 0),
      ]:
        i = len(p)
        for d in (-1, 1):
          u = t + a + d * (0.004 if x < 0.1 else 0.002)
          p.append((h * x, r * cos(u), r * sin(u)))
        if x > 0.057:
          face = (i - 2, i - 1, i + 1, i)
          f.append(face if h > 0 else face[::-1])
  mesh('Kerf' + k, p, f, m['groove'], spin)


def perforated(name, spin, m, s, num, bands, hole, front, back, mat):
  """A patch between two radii, pierced once per sector. Keep the opening
  and its return as actual geometry even under a rotating bright highlight."""
  pts, faces = [], []
  for lo, hi, jog, centre in bands:
    for k in range(num):
      mid = tau * (k + jog) / num
      base = len(pts)
      for x, bore in [(front, False), (front, True), (back, True), (back, False)]:
        for c, d in oval(16):
          t = max(abs(c), abs(d))
          r = centre + c * hole if bore else mix(lo, hi, 0.5 + 0.5 * c / t)
          az = mid + d * (hole / centre if bore else tau / (2 * num * t))
          pts.append((s * x, r * cos(az), r * sin(az)))
      for j in range(16):
        for q in range(3):
          a = base + 16 * q + j
          b = base + 16 * q + (j + 1) % 16
          face = (a, b, b + 16, a + 16)
          faces.append(face if s > 0 else face[::-1])
  mesh(name, pts, faces, m[mat], spin)


def crescent(steer, spin, s, k, m, front):
  out = 0.17 if front else 0.165
  thick = 0.034 if front else 0.028
  face = 0.007 if front else -0.021
  r = out - 0.007
  land(
    'TrackOuter' + k,
    spin,
    s,
    [(face, out), (face - 0.007, out), (face - 0.007, r), (face, r)],
    m['rot'],
  )
  land(
    'TrackInner' + k,
    spin,
    s,
    [(face, 0.094), (face - 0.008, 0.094), (face - 0.008, 0.083), (face, 0.083)],
    m['rot'],
  )
  d = (r - 0.094) / 3
  pack = [(0.094 + i * d, 0.094 + (i + 1) * d, -0.089 * i, 0.094 + (i + 0.5) * d) for i in range(3)]
  perforated('Drilled' + k, spin, m, s, 21, pack, 0.00298, face, face - 0.007, 'rot')
  land(
    'Inboard' + k,
    spin,
    s,
    [
      (face - thick, out),
      (face - thick + 0.007, out),
      (face - thick + 0.007, 0.08),
      (face - thick, 0.08),
    ],
    m['jacket'],
  )
  land(
    'Hat' + k,
    spin,
    s,
    [
      (face - thick, 0.093),
      (face, 0.093),
      (face + 0.012, 0.079),
      (face + 0.018, 0.078),
      (face + 0.021, 0.037),
      (face - thick, 0.037),
    ],
    m['hat'],
  )
  pts, faces = [], []
  for i in range(42):
    a = tau * i / 42
    j = len(pts)
    for x in (face - 0.007, face - thick + 0.007):
      for radius, t in ((0.09, 0.065), (out - 0.003, 0), (out - 0.003, 0.015), (0.09, 0.083)):
        pts.append((s * x, radius * cos(a + t), radius * sin(a + t)))
    for n in range(4):
      b = j + (n + 1) % 4
      faces.append((j + n, b, b + 4, j + n + 4))
  mesh('Vanes' + k, pts, faces, m['hat'], spin, closed=True)
  aim = 1 if front else -1
  stop = 0.674 if front else 0.545
  sections = []
  for t in samples(-1, 1, 24):
    a = t * stop - 0.038
    size = 1 - 0.18 * abs(t) ** 5 - 0.36 * abs(t) ** 18
    hollow = 0.005 * cos(t * tau * (1.5 if front else 1))
    line = []
    for u, v in oval(20, 0.34):
      x = face - 0.5 * thick + 0.05 * u * size
      radius = out - 0.021 + (0.043 + 0.005 * size) * v * size
      if v < 0:
        radius -= hollow * size
      line.append((s * x, radius * sin(a), aim * radius * cos(a)))
    sections.append(line)
  closed('FixedBridge' + k, sections, m['brake'], steer)
  for i, t in enumerate([-0.47, 0, 0.47] if front else [-0.31, 0.31]):
    x = face - 0.5 * thick + 0.049
    y = (out - 0.03) * sin(t)
    z = aim * (out - 0.03) * cos(t)
    lathe(
      f'Cup{i}' + k,
      [
        (s * (x + dx), r)
        for dx, r in [
          (-0.013, 0.032),
          (0.001, 0.031),
          (0.002, 0.029),
          (0.002, 0.001),
          (-0.011, 0.001),
        ]
      ],
      m['brake'],
      steer,
      center=(0, y, z),
      steps=26,
    )
  block(
    'Key' + k,
    (s * (face - 0.5 * thick + 0.0514), 0, aim * (out - 0.022)),
    (0.003, 0.057, 0.0043),
    m['reflector'],
    steer,
    0.0011,
  )


def star(spin, m, s, k, front):
  hub = 0.075 if front else 0.05
  land(
    'Barrel_' + k,
    spin,
    s,
    [
      (-0.102, 0.248),
      (0.096, 0.251),
      (0.096, 0.242),
      (0.061, 0.237),
      (0.052, 0.228),
      (-0.014, 0.227),
      (-0.025, 0.232),
      (-0.101, 0.234),
    ],
    m['jacket'],
  )
  land(
    'TurnedLip' + k,
    spin,
    s,
    [
      (0.074, 0.242),
      (0.086, 0.25),
      (0.094, 0.255),
      (0.101, 0.254),
      (0.104, 0.25),
      (0.104, 0.244),
      (0.101, 0.239),
      (0.095, 0.236),
      (0.074, 0.235),
    ],
    m['blade'],
  )
  land(
    'FineLine' + k,
    spin,
    s,
    [(0.101, 0.251), (0.104, 0.249), (0.104, 0.247), (0.103, 0.247)],
    m['mill'],
  )
  land(
    'Root' + k,
    spin,
    s,
    [(hub - 0.017, 0.077), (hub - 0.011, 0.083), (hub, 0.083), (hub, 0.079), (hub - 0.008, 0.066)],
    m['blade'],
  )
  perforated(
    'Sockets' + k, spin, m, s, 5, [(0.034, 0.08, 0, 0.064)], 0.0163, hub, hub - 0.025, 'blade'
  )
  land(
    'Plug' + k,
    spin,
    s,
    [
      (hub - 0.013, 0.036),
      (hub + 0.001, 0.036),
      (hub + 0.003, 0.033),
      (hub + 0.003, 0.002),
      (hub - 0.013, 0.002),
    ],
    m['blade'],
  )
  land(
    'Cap' + k,
    spin,
    s,
    [(hub + 0.002, 0.031), (hub + 0.004, 0.031), (hub + 0.005, 0.015), (hub, 0.015)],
    m['jacket'],
  )
  land(
    'Boss' + k,
    spin,
    s,
    [(hub + 0.002, 0.025), (hub + 0.005, 0.025), (hub + 0.006, 0.001), (hub, 0.001)],
    m['blade'],
  )
  land(
    'Insert' + k,
    spin,
    s,
    [(hub + 0.005, 0.016), (hub + 0.0064, 0.014), (hub + 0.0068, 0.003), (hub + 0.005, 0.002)],
    m['jacket'],
  )
  for n in range(5):
    a = n * tau / 5
    offset = (0, 0.064 * cos(a), 0.064 * sin(a))
    lathe(
      'Socket' + str(n) + k,
      [
        (s * (hub + u), v)
        for u, v in (
          (-0.025, 0.017),
          (-0.011, 0.016),
          (-0.009, 0.014),
          (-0.01, 0.004),
          (-0.025, 0.004),
        )
      ],
      m['gloss'],
      spin,
      center=offset,
      steps=20,
    )
    lathe(
      'Fastener' + str(n) + k,
      [
        (s * (hub + u), v)
        for u, v in (
          (-0.019, 0.01),
          (-0.004, 0.0096),
          (-0.0025, 0.007),
          (-0.003, 0.001),
          (-0.015, 0.001),
        )
      ],
      m['jacket'],
      spin,
      center=offset,
      steps=6,
    )
    for j, arm in enumerate((-1, 1)):
      rays = []
      for r, depth, width, h, drift in [
        (0.041, -0.002, 0.012, 0.007, 0.108),
        (0.061, 0.0009, 0.014, 0.01, 0.117),
        (0.076, 0.004, 0.019, 0.014, 0.101),
        (0.085, 0.008, 0.021, 0.015, 0.084),
        (0.100, 0.015, 0.016, 0.016, 0.052),
        (0.114, 0.021, 0.012, 0.016, 0.036),
        (0.149, 0.027, 0.009, 0.015, 0.015),
        (0.205, 0.027, 0.0050, 0.012, 0.003),
        (0.233, 0.025, 0.0062, 0.011, 0),
        (0.244, 0.018, 0.011, 0.008, 0),
      ]:
        ang = a + arm * (tau / 20 + drift)
        v = []
        for u, w in oval(14, 0.55):
          cc = mix(hub, 0.075, max(0, min(1, (r - 0.06) / 0.18)))
          y = width * w * (1 - 0.38 * u)
          x = cc + depth + (u - 1) * h
          v.append((s * x, r * cos(ang) - y * sin(ang), r * sin(ang) + y * cos(ang)))
        rays.append(v)
      closed(f'Ray{n}{j}' + k, rays, m['blade'], spin)
  block('Stem' + k, (s * 0.066, 0.229, 0), (0.014, 0.021, 0.013), m['seal'], spin, 0.005)


def corners(spec, root, m):
  for datum in spec['wheels']:
    k = datum['label']
    s = 1 if k[1] == 'R' else -1
    steer = mount('Steer_' + k, datum['center'], root)
    spin = mount('Spin_' + k, parent=steer)
    tyre(spin, m, s, k)
    crescent(steer, spin, s, k, m, k[0] == 'F')
    star(spin, m, s, k, k[0] == 'F')
