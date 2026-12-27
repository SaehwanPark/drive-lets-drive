from importlib import import_module
from math import tau
from kit import block
from running import blade, running


def wheel(key, s, hub, radius, w, m):
  # Four tapered spokes of a 13 inch alloy. The wheel centres and bead
  # seats belong to the rig. Never change rolling radius to fit a fender.
  for j in range(4):
    a = tau * (j + 0.5) / 4
    for k, mat in enumerate(['dark', 'rim']):
      tip = 0.071 if k else 0.089
      blade(
        'Fan' + key + str(j) + str(k),
        a,
        s,
        [
          (0.047, 0.072 + k * 0.007, 0.052, 0.016, 0),
          (0.084, 0.075 + k * 0.007, 0.068, 0.021, 0),
          (0.132, 0.070 + k * 0.007, tip, 0.023, 0),
          (0.162, 0.061 + k * 0.007, tip + 0.018, 0.019, 0),
        ],
        m[mat],
        hub,
        0.004,
      )


def fixture(p, m, update=None):
  if update:
    update(p, m)
  else:
    block('Corner', (0, 0.445, -1.893), (1.556, 0.296, 0.419), m['trim'], p, 0.041)
    block('Blade', (0, 0.272, -1.951), (1.53, 0.118, 0.284), m['coat'], p, 0.033)
    block('Cooling', (0, 0.453, -2.101), (0.966, 0.107, 0.003), m['seal'], p, 0.001)
    block('Lower', (0, 0.273, -2.089), (0.945, 0.096, 0.013), m['seal'], p, 0.004)
    block('Register', (0, 0.306, -2.09), (0.325, 0.16, 0.019), m['disc'], p, 0.005)
    block('Header', (0, 0.601, -1.842), (1.47, 0.147, 0.32), m['coat'], p, 0.039)
    block('Slot', (0, 0.585, -2.006), (1.31, 0.066, 0.012), m['seal'], p, 0.005)
  block('Boot', (0, 0.556, 1.879), (1.503, 0.59, 0.361), m['coat'], p, 0.056)
  block('Beam', (0, 0.406, 1.904), (1.55, 0.167, 0.397), m['trim'], p, 0.041)
  block('Surround', (0, 0.636, 2.056), (1.49, 0.224, 0.054), m['seal'], p, 0.02)
  block('Registration', (0, 0.601, 2.081), (0.335, 0.167, 0.014), m['disc'], p, 0.004)
  block('Lip', (0, 0.858, 1.916), (1.43, 0.048, 0.112), m['gasket'], p, 0.009)
  for s, t in [(-1, 'L'), (1, 'R')]:
    if not update:
      block('Head_' + t, (s * 0.555, 0.618, -1.954), (0.228, 0.084, 0.021), m['head'], p, 0.009)
      block('Signal_F' + t, (s * 0.612, 0.462, -2.086), (0.181, 0.079, 0.023), m['signal'], p, 0.008)
      block('BladeLamp' + t, (s * 0.707, 0.593, -1.972), (0.105, 0.047, 0.031), m['pin'], p, 0.005)
    block('Brake_' + t, (s * 0.467, 0.613, 2.084), (0.339, 0.119, 0.028), m['stop'], p, 0.007)
    block('Signal_R' + t, (s * 0.686, 0.612, 2.078), (0.094, 0.118, 0.026), m['signal'], p, 0.009)
    block('Red' + t, (s * 0.371, 0.707, 2.084), (0.731, 0.043, 0.013), m['run'], p, 0.004)
    block('Mirror' + t, (s * 0.858, 0.908, -0.543), (0.178, 0.117, 0.127), m['trim'], p, 0.033)
    block('Stalk' + t, (s * 0.779, 0.885, -0.54), (0.115, 0.049, 0.076), m['seal'], p, 0.012)


def assemble(spec, root, body, coach, m, variant):
  running(spec, root, m, wheel, (13, 13), studs=4, brakes=(0.115, 0.113))
  if variant in ('rake', 'stride'):
    import_module('ae86.' + variant).build(coach, m)
    fixture(coach, m)
    return
  if variant in ('shelf', 'twin'):
    from . import stride

    stride.build(coach, m)
    fixture(coach, m, import_module('ae86.' + variant).build)
    return
  from .body import assemble as finish

  finish(spec, body, coach, m, variant)
