"""Aluminium pedals with rubber islands and a left footrest."""

from kit import lathe, mount, rail
from profiles import closed, oval


def set_pedals(trim, m):
  bank = mount('Footwell', parent=trim)
  for name, x, y, z, w, h, rake in [
    ('Dead', -0.608, 0.406, -0.604, 0.065, 0.197, -0.413),
    ('Clutch', -0.486, 0.469, -0.581, 0.068, 0.082, -0.244),
    ('Service', -0.335, 0.459, -0.582, 0.068, 0.083, -0.247),
    ('Accelerator', -0.216, 0.451, -0.632, 0.048, 0.124, -0.299),
  ]:
    q = mount(name + 'Pedal', (x, y, z), bank)
    q.rotation_euler.x = rake
    if name != 'Dead':
      rail(
        name + 'Arm',
        [(0, 0, -0.015), (0, 0.063, -0.016), (-0.012, 0.169, -0.041), (-0.014, 0.216, -0.038)],
        0.009,
        m['seal'],
        q,
      )
    closed(
      name + 'Plate',
      [
        [(w * u * k * (0.493 + 0.031 * v), h * 0.5 * v, z1) for u, v in oval(24, 0.465)]
        for z1, k in [(-0.021, 0.914), (-0.009, 1), (-0.003, 1), (0, 0.934)]
      ],
      m['edge'],
      q,
    )
    for col in (-1, 0, 1):
      count = (4 if name == 'Dead' else (3 if name == 'Accelerator' else 2)) + (1 if col else 0)
      for j in range(count):
        r = 0.005 if col else 0.008
        lathe(
          name + 'Stud' + str(col) + '-' + str(j),
          [(-0.002, 0.0005), (-0.001, r), (0.002, r), (0.003, 0.0003)],
          m['rubber'],
          q,
          2,
          (col * w * 0.298, h * ((j + 0.5) / count - 0.5), 0),
          steps=12,
        )
