"""Late GC dashboard with the upper lidded bin and vertical audio stack."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail

from .metal import SIDES, mix, press, steps
from .teardrop import span


def vent(name, parent, m, x, y, z, w, h):
  frame = mount('Register' + name, (x, y, z), parent)
  block('Shutter' + name, (0, 0, 0), (w, h, 0.019), m['vinyl'], frame, 0.009)
  block('Vent depth' + name, (0, 0, 0.007), (w - 0.01, h - 0.007, 0.018), m['pit'], frame, 0.008)
  for i in range(-2, 3):
    block(
      f'Air vane{name}{i}',
      (0, i * 0.009, 0.016),
      (w - 0.017, 0.0028, 0.012),
      m['handle'],
      frame,
      0.0011,
      (0.088, 0, 0),
    )
  for j in [-1, 1]:
    block(
      f'Pivot link{name}{j}',
      (j * 0.22 * w, 0, 0.015),
      (0.003, h - 0.017, 0.005),
      m['crush'],
      frame,
      0.0014,
    )
  block('Slat tab' + name, (0.015, 0.004, 0.022), (0.026, 0.009, 0.009), m['vinyl'], frame, 0.003)


def stack(parent, m):
  node = mount('Audio stack', (0, 0.74, -0.361), parent)
  node.rotation_euler.x = -0.157
  block('Centre riser', (0, 0.009, -0.14), (0.254, 0.444, 0.281), m['vinyl'], node, 0.027)
  block('Piano trim', (0, -0.03, 0), (0.223, 0.324, 0.026), m['crush'], node, 0.012)
  for s, key in SIDES:
    vent('Middle' + key, node, m, s * 0.056, 0.165, 0.002, 0.11, 0.066)
  block('Defrost', (0, 0.112, 0.013), (0.206, 0.027, 0.011), m['pit'], node, 0.005)
  block('Defog', (-0.023, 0.114, 0.021), (0.115, 0.018, 0.01), m['handle'], node, 0.004)
  block('Hazard', (0.075, 0.114, 0.021), (0.028, 0.018, 0.012), m['scar'], node, 0.004)
  for i in [-1, 0, 1]:
    x = i * 0.069
    a = 0.54 * i + 0.993
    lathe(
      'Climate' + str(i),
      [
        (0.007, 0.001),
        (0.007, 0.029),
        (0.021, 0.03),
        (0.029, 0.022),
        (0.031, 0.019),
        (0.031, 0.001),
      ],
      m['dot'],
      node,
      2,
      (x, 0.059, 0),
      36,
    )
    block(
      'Climate index' + str(i),
      (x + 0.009 * cos(a), 0.059 + 0.009 * sin(a), 0.033),
      (0.026, 0.003, 0.004),
      m['pike'],
      node,
      0.001,
      (0, 0, a),
    )
    for j, theta in enumerate(steps(-0.45, pi + 0.45, 18)):
      mat = ('blue' if j > 9 else 'scar') if i == 0 else 'pike'
      block(
        f'Detent{i}-{j}',
        (x + 0.03 * cos(theta), 0.059 + 0.03 * sin(theta), 0.015),
        (0.005, 0.0016, 0.003),
        m[mat],
        node,
        0,
        (0, 0, theta),
      )
  block('Tuner', (0, -0.026, 0.015), (0.196, 0.082, 0.011), m['pit'], node, 0.005)
  block('Liquid crystal', (0.003, -0.019, 0.02), (0.13, 0.027, 0.006), m['felt'], node, 0.002)
  for i in range(6):
    block(
      f'Station key{i}',
      (-0.053 + i * 0.021, -0.053, 0.024),
      (0.017, 0.011, 0.009),
      m['handle'],
      node,
      0.003,
    )
    block(
      f'Bar graph{i}',
      (-0.024 + i * 0.009, -0.021, 0.024),
      (0.004, 0.003 + 0.009 * (i % 3) / 3, 0.001),
      m['panel'],
      node,
    )
  for s, tag in SIDES:
    lathe(
      'Tuning' + tag,
      [(0.017, 0.001), (0.017, 0.014), (0.03, 0.015), (0.034, 0.011), (0.034, 0.001)],
      m['vinyl'],
      node,
      2,
      (s * 0.08, -0.029, 0),
      24,
    )
  block('Tape drawer', (0, -0.11, 0.009), (0.196, 0.061, 0.019), m['pit'], node, 0.008)
  block('Flap lip', (0, -0.11, 0.017), (0.164, 0.022, 0.009), m['dot'], node, 0.004)
  block('Ashtray', (0, -0.166, 0.01), (0.173, 0.037, 0.017), m['handle'], node, 0.007)
  lid = mount('Top drawer', (0, 0.958, -0.498), parent)
  lid.rotation_euler.x = 0.165
  block('Storage mouth', (0, 0, 0), (0.254, 0.045, 0.238), m['crush'], lid, 0.022)
  block('Cover', (0, 0.014, 0), (0.243, 0.024, 0.22), m['vinyl'], lid, 0.011)
  block('Catch', (0, 0.024, 0.093), (0.064, 0.017, 0.031), m['pit'], lid, 0.008)
  block('Drawer catch edge', (0, 0.029, 0.1), (0.043, 0.014, 0.014), m['dot'], lid, 0.006)


def fascia(trim, m):
  panel = mount('IP', parent=trim)
  rings = []
  for u in steps(-0.994, 0.994, 54):
    x, y, z = span(True, u, 0)
    # Sweep the dash from the glass at full width to the knee pads.
    land = 0.976 - 0.043 * u * u
    a = 0.029 * u * u
    rings.append(
      [
        (x, t, d)
        for t, d in [
          (y - 0.052, z + 0.023),
          (y - 0.024, z + 0.013),
          (y - 0.006, z + 0.015),
          (y + 0.004, z + 0.049),
          (mix(y, land, 0.6), mix(z, -0.41, 0.495)),
          (land, -0.514 - a),
          (land - 0.006, -0.461 - a),
          (land - 0.018, -0.43 - a),
          (land - 0.048, -0.422 - a),
          (0.882, -0.422 - a),
          (0.845, -0.429 - a),
          (0.824, -0.471 - a),
          (0.632, -0.472 - a),
          (0.594, -0.493 - a),
          (0.577, -0.667),
          (0.586, z + 0.014),
        ]
      ]
    )
  press('Crash pad', rings, m['vinyl'], panel)
  block('Foot closure', (0, 0.505, -0.747), (1.417, 0.51, 0.087), m['felt'], panel, 0.042)
  block('Airbag seam', (-0.35, 0.866, -0.439), (0.375, 0.148, 0.052), m['crush'], panel, 0.023)
  block('Passenger module', (-0.35, 0.866, -0.436), (0.368, 0.139, 0.051), m['vinyl'], panel, 0.021)
  block('Glove pocket', (-0.36, 0.688, -0.449), (0.432, 0.221, 0.132), m['crush'], panel, 0.037)
  block('Pocket face', (-0.36, 0.694, -0.392), (0.404, 0.179, 0.051), m['vinyl'], panel, 0.023)
  block('Pocket handle', (-0.36, 0.738, -0.364), (0.143, 0.049, 0.02), m['pit'], panel, 0.009)
  block('Pocket latch', (-0.36, 0.749, -0.354), (0.107, 0.021, 0.016), m['handle'], panel, 0.007)
  block('Knee hush', (0.363, 0.724, -0.471), (0.458, 0.264, 0.142), m['vinyl'], panel, 0.039)
  for s, tag in SIDES:
    vent('Outer' + tag, panel, m, s * 0.599, 0.87, -0.443, 0.111, 0.078)
    block(
      'Demister' + tag,
      (s * 0.611, 0.945, -0.542),
      (0.109, 0.011, 0.061),
      m['pit'],
      panel,
      0.005,
      (0.013, s * 0.152, -s * 0.075),
    )
    for i in [-1, 0, 1]:
      block(
        'Deflector' + tag + str(i),
        (s * (0.612 + i * 0.023), 0.949 - i * 0.001, -0.542),
        (0.005, 0.009, 0.048),
        m['handle'],
        panel,
        0.002,
        (0, s * 0.455, 0),
      )
    rail(
      'Vent slit' + tag,
      [span(True, s * u, 0) for u in steps(0.144, 0.661, 15)],
      0.007,
      m['cord'],
      panel,
    )
  stack(panel, m)
