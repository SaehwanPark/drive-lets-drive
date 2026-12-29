"""Front footwells, the 2+2 tub under the fastback and the long moving door cards."""

from kit import block, lathe, rail, sheet
from profiles import blend, closed, mix, oval, samples, stations

from .crown import belt, surface
from .shoulders import levels, outline, point


def tub(room, trim, m):
  # Leave the width of the rack free ahead of the pedals. A folded
  # step carries the rear seat and turns up over the final-drive case.
  closed(
    'MouldedCarpet',
    [
      [(x * w, y + 0.026 * u, z) for x, u in oval(32, 0.173)]
      for z, y, w in [
        (-0.758, 0.765, 0.638),
        (-0.728, 0.527, 0.663),
        (-0.661, 0.348, 0.702),
        (-0.542, 0.284, 0.755),
        (-0.233, 0.278, 0.755),
        (0.472, 0.278, 0.755),
        (0.691, 0.295, 0.732),
        (0.863, 0.31, 0.695),
        (0.957, 0.353, 0.653),
        (1.155, 0.494, 0.642),
        (1.257, 0.586, 0.642),
        (1.444, 0.619, 0.64),
        (1.923, 0.622, 0.63),
      ]
    ],
    m['piping'],
    room,
  )
  block('HatchCarpet', (0, 0.649, 1.576), (1.287, 0.041, 0.711), m['nylon'], room, 0.018)
  block('DamperCover', (0, 0.691, 1.373), (0.334, 0.063, 0.111), m['piping'], room, 0.029)
  block('RearScuff', (0, 0.757, 1.856), (1.393, 0.218, 0.088), m['temper'], room, 0.026)
  closed(
    'ParcelReturn',
    [[(u * 0.793, 0.827 + k * 0.078, z) for u, k in oval(28, 0.307)] for z in [1.77, 1.823, 1.974]],
    m['dash'],
    trim,
  )
  # Half-tunnel over the bellhousing, selector extension and tail shaft.
  closed(
    'Tunnel',
    [
      [(x * w, 0.256 + (h - 0.256) * (0.5 + 0.5 * u), z) for x, u in oval(32, 0.524)]
      for z, w, h in [
        (-0.757, 0.221, 0.699),
        (-0.612, 0.206, 0.621),
        (-0.4, 0.163, 0.576),
        (-0.21, 0.141, 0.539),
        (0.134, 0.119, 0.492),
        (0.784, 0.134, 0.47),
        (1.027, 0.151, 0.482),
      ]
    ],
    m['piping'],
    room,
  )
  for key, s in [('L', -1), ('R', 1)]:
    block(
      'FootMat' + key, (0.421 * s, 0.309, -0.278), (0.446, 0.009, 0.422), m['temper'], trim, 0.004
    )
    edge = [(0.421 * s + 0.212 * u, 0.314, -0.278 + 0.204 * v) for u, v in oval(38, 0.23)]
    rail('Edging' + key, edge + [edge[0]], 0.00176, m['piping'], trim)
    block(
      'MirrorGusset' + key,
      (s * 0.774, 0.869, -0.571),
      (0.092, 0.076, 0.148),
      m['temper'],
      trim,
      0.031,
      angles=(0.083, 0, 0),
    )
    block(
      'FrontWeb' + key, (s * 0.776, 0.826, -0.573), (0.078, 0.129, 0.125), m['dash'], room, 0.026
    )
    block(
      'KickPanel' + key, (s * 0.706, 0.553, -0.652), (0.112, 0.487, 0.206), m['piping'], room, 0.046
    )
    block('BoxSill' + key, (s * 0.776, 0.296, -0.008), (0.182, 0.084, 1.14), m['coat'], room, 0.022)
    block(
      'EntryTrim' + key, (s * 0.731, 0.339, 0.003), (0.077, 0.021, 1.103), m['temper'], room, 0.009
    )
    for j in range(3):
      rail(
        'Strip' + key + str(j),
        [(s * (0.715 + 0.016 * j), 0.35, z) for z in [-0.475, 0.442]],
        0.0025,
        m['seal'],
        room,
        steps=7,
      )
    # Tie the ledge below the rear quarter light into the trunk side.
    zz = samples(0.669, 1.804, 42)
    wall = stations(
      [
        (0.666, 0.739, 0.849),
        (0.842, 0.705, 0.812),
        (1.052, 0.643, 0.756),
        (1.297, 0.62, 0.786),
        (1.593, 0.624, 0.821),
        (1.806, 0.661, 0.814),
      ]
    )
    rows = []
    for z in zz:
      x, h = wall(z)
      a, b, _ = belt(s, z)
      rows.append(
        [
          (s * (x - 0.019), 0.32 if z < 1 else 0.60, z),
          (s * (x - 0.026), h - 0.16, z),
          (s * (x - 0.019), h - 0.035, z),
          (s * x, h, z),
          (0.64 * s * x + 0.36 * a, h + 0.031, z),
          (a - 0.081 * s, b - 0.027, z),
          (a - 0.047 * s, b - 0.004, z),
          (a - 0.008 * s, b - 0.002, z),
          (a, b - 0.043, z),
          (a, 0.387 if z < 0.91 else 0.772, z),
          (s * x, 0.347 if z < 0.91 else 0.754, z),
        ]
      )
    closed('WheelBox' + key, rows, m['temper'], room)
    rail(
      'BackBelt' + key,
      [
        (s * 0.582, 0.507, 0.954),
        (s * 0.584, 0.78, 0.899),
        (s * 0.691, 0.874, 0.92),
        (s * 0.756, 0.969, 1.107),
      ],
      0.017,
      m['seal'],
      room,
    )
    block('Reel' + key, (s * 0.741, 0.961, 1.115), (0.048, 0.057, 0.043), m['gasket'], room, 0.018)
    rail(
      'HatchStay' + key,
      [(s * 0.732, 0.93, 1.527), (s * 0.648, 1.114, 0.879)],
      0.009,
      m['black'],
      trim,
    )
    rail(
      'StayRod' + key,
      [(s * 0.655, 1.095, 0.959), (s * 0.613, 1.206, 0.658)],
      0.004,
      m['steel'],
      trim,
    )
  # Mould the map lights under the forward headliner. The middle of the
  # roof at the eye stays clear even at full wheel rotation.
  rail(
    'ScreenBrow',
    [surface(u, -0.066, 0.01) for u in samples(-0.982, 0.982, 72)],
    0.012,
    m['piping'],
    trim,
  )
  block(
    'LampConsole',
    (0, 1.244, 0.019),
    (0.229, 0.041, 0.148),
    m['temper'],
    trim,
    0.017,
    angles=(0.121, 0, 0),
  )
  block(
    'LampLens',
    (0, 1.222, 0.034),
    (0.195, 0.009, 0.079),
    m['cord'],
    trim,
    0.003,
    angles=(0.121, 0, 0),
  )
  for j in [-1, 0, 1]:
    block(
      'MapButton' + str(j + 1),
      (j * 0.065, 1.216, -0.03),
      (0.04, 0.017, 0.022),
      m['dash'],
      trim,
      0.007,
    )
  for key, s in [('L', -1), ('R', 1)]:
    edge = []
    for z, w in [(-0.034, 0.863), (-0.026, 1), (0.042, 1), (0.086, 0.994), (0.099, 0.88)]:
      edge.append(
        [surface(s * (0.558 + 0.303 * w * u), z, 0.022 + 0.008 * v) for u, v in oval(32, 0.333)]
      )
    closed('Visor' + key, edge, m['piping'], trim)


def card(key, s, door, room, m):
  heights = [v for v in levels if v >= 0.271]
  shoulder = stations(
    [
      (0.271, 0.768),
      (0.333, 0.758),
      (0.412, 0.742),
      (0.572, 0.755),
      (0.668, 0.767),
      (0.77, 0.753),
      (0.849, 0.731),
      (0.9, 0.757),
    ]
  )
  # Solid returns, even at maximum passenger-door opening.
  inset = []
  outer = []
  for v in heights:
    a, b = outline(v)
    ii = []
    oo = []
    for t in samples(0, 1, 34):
      z = mix(a + 0.006, b - 0.006, t)
      x, y, _ = point(s, z, v)
      ii.append((s * (shoulder(v)[0] + 0.019 * (2 * t - 1) ** 4), y, z))
      oo.append((x - 0.006 * s, y, z))
    inset.append(ii)
    outer.append(oo)
  sheet('DoorCard' + key, inset, m['leather'], door, flip=s < 0)
  sheet('DoorBack' + key, outer, m['temper'], door, flip=s > 0)
  for end in [0, -1]:
    code = key + str(abs(end))
    ed = [r[end] for r in inset]
    side = [r[end] for r in outer]
    sheet('DoorPress' + code, [ed, side], m['coat'], door, flip=(s > 0) ^ (end == 0))
    seal = [blend(a, b, 0.278) for a, b in zip(ed, side, strict=True)]
    rail('Weatherstrip' + code, seal, 0.009, m['gasket'], door)
    rail('Opening' + code, [(x + s * 0.004, y, z) for x, y, z in ed], 0.012, m['temper'], room)
    sheet(
      'CapPress' + code,
      [inset[end], outer[end]],
      m['temper'] if end else m['coat'],
      door,
      flip=(s > 0) ^ (end == 0),
    )
  # A deep horizontal scoop and pull rising to a switch shelf under the speaker.
  closed(
    'PocketLining' + key,
    [
      [(s * x, y + h * v, 0.062 + d * u - 0.051 * v) for u, v in oval(56, 0.576)]
      for x, y, h, d in [
        (0.779, 0.622, 0.148, 0.573),
        (0.747, 0.617, 0.157, 0.564),
        (0.741, 0.611, 0.134, 0.53),
      ]
    ],
    m['piping'],
    door,
  )
  closed(
    'ArmPad' + key,
    [
      [(s * (x + w * u), y + h * v, z) for u, v in oval(26, 0.474)]
      for z, x, y, w, h in [
        (-0.49, 0.742, 0.628, 0.027, 0.028),
        (-0.416, 0.706, 0.599, 0.06, 0.043),
        (-0.248, 0.7, 0.53, 0.066, 0.051),
        (-0.098, 0.694, 0.503, 0.063, 0.047),
        (0.115, 0.694, 0.499, 0.061, 0.042),
        (0.456, 0.726, 0.525, 0.043, 0.038),
        (0.573, 0.745, 0.589, 0.018, 0.032),
      ]
    ],
    m['satin'],
    door,
  )
  rail(
    'PadStitch' + key,
    [
      (s * x, y, z)
      for x, y, z in [
        (0.653, 0.589, -0.407),
        (0.64, 0.523, -0.248),
        (0.638, 0.498, -0.108),
        (0.64, 0.496, 0.118),
        (0.688, 0.514, 0.447),
        (0.729, 0.601, 0.549),
      ]
    ],
    0.00145,
    m['cord'],
    door,
  )
  for part, mat, width, r, off in [
    ('Pod', 'temper', 0.048, 0.122, 0.733),
    ('Grill', 'piping', 0.018, 0.106, 0.708),
  ]:
    lathe(
      'Door' + part + key,
      [
        (s * (off + d * width), q * r)
        for d, q in [
          (-0.5, 0.01),
          (-0.5, 0.921),
          (-0.32, 0.977),
          (0.137, 1),
          (0.494, 0.944),
          (0.5, 0.009),
        ]
      ],
      m[mat],
      door,
      center=(0, 0.716, -0.398),
      steps=44,
    )
  for j, t in enumerate(samples(-0.09, 0.09, 14)):
    k = (0.096**2 - t * t) ** 0.5
    rail(
      f'Perforation{j}' + key,
      [(s * 0.698, 0.716 + t, -0.398 - k), (s * 0.698, 0.716 + t, -0.398 + k)],
      0.0027,
      m['temper'],
      door,
      steps=5,
    )
  block(
    'SwitchBed' + key,
    (s * 0.672, 0.606, -0.311),
    (0.056, 0.016, 0.139),
    m['gasket'],
    door,
    0.006,
    angles=(0.393, 0, 0),
  )
  for j in range(3 if s < 0 else 1):
    block(
      f'RockerKey{j}' + key,
      (s * 0.665, 0.629 - j * 0.013, -0.344 + j * 0.033),
      (0.033, 0.013, 0.026),
      m['temper'],
      door,
      0.005,
      angles=(0.427, 0, 0),
    )
  block(
    'LatchBed' + key, (s * 0.682, 0.56, -0.111), (0.062, 0.066, 0.138), m['temper'], door, 0.021
  )
  block(
    'ThumbWell' + key, (s * 0.653, 0.563, -0.111), (0.016, 0.043, 0.114), m['gasket'], door, 0.007
  )
  block(
    'LatchLever' + key, (s * 0.641, 0.565, -0.12), (0.018, 0.022, 0.085), m['dark'], door, 0.007
  )
  block('LockTag' + key, (s * 0.642, 0.563, -0.066), (0.012, 0.02, 0.013), m['run'], door, 0.004)


def build(room, trim, doors, m):
  tub(room, trim, m)
  for key, s in [('L', -1), ('R', 1)]:
    card(key, s, doors[key], room, m)
