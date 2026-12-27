"""Round the lip as a continuous radius around each wheel centre."""

from .press import ax, lat
from .garnish import line, crown, finish, panel, side, continuous, fixed, device


def width(y, z):
  r = min(((z - a) ** 2 + max(0, y - 0.2946) ** 2) ** 0.5 for a in ax)
  delta = abs(r - 0.369)
  return lat(y, z) - 0.0215 * max(0, 1 - delta / 0.061) + 0.015 * max(0, 1 - (delta / 0.072) ** 2) ** 2


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device', 'fixed', 'width']
