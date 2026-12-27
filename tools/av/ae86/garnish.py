"""A stationary satin finish bridge occludes the folded lens."""

from kit import block
from .duct import line, crown, finish, panel, side, continuous
from .shell import device


def fixed(p, m):
  for s, t in [(-1, 'L'), (1, 'R')]:
    block('BrowPad' + t, (s * 0.54, 0.591, -2.031), (0.305, 0.073, 0.026), m['gasket'], p, 0.005)
    block('Eyeline' + t, (s * 0.54, 0.617, -2.044), (0.303, 0.009, 0.006), m['coat'], p, 0.002)
    for i in range(2):
      block(
        'BrowSlat' + t + str(i),
        (s * 0.54, 0.577 + 0.014 * i, -2.044),
        (0.295, 0.006, 0.006),
        m['trim'],
        p,
        0.002,
      )


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device', 'fixed']
