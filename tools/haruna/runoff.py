"""Eight-neighbour runoff proxy. No changes to terrain or water geometry."""

from heapq import heapify, heappop, heappush

import numpy as np
from scipy.ndimage import binary_dilation

NEIGHBOURS = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def spill(cm, outlets):
  """Priority flood in integer cm. The discovery parent breaks flat ties."""
  rows, cols = cm.shape
  size = rows * cols
  # A sentinel ring keeps the heap from treating row ends as neighbours.
  stride = cols + 2
  delta = [i * stride + j for i, j in NEIGHBOURS]
  ids = np.arange(size).reshape(cm.shape)
  grid = np.pad(ids, 1, constant_values=-1).ravel().tolist()
  here = ((ids // cols + 1) * stride + ids % cols + 1).ravel().tolist()
  level = cm.ravel().tolist()
  parent = [-1] * size
  seen = bytearray(outlets.ravel().tobytes())
  q = [(level[k], k) for k in np.flatnonzero(outlets).tolist()]
  heapify(q)
  order = []
  while q:
    h, k = heappop(q)
    order.append(k)
    p = here[k]
    for offset in delta:
      j = grid[p + offset]
      if j < 0 or seen[j]:
        continue
      seen[j] = 1
      parent[j] = k
      level[j] = max(level[j], h)
      heappush(q, (level[j], j))
  assert len(order) == size
  return np.array(level).reshape(cm.shape), np.array(parent).reshape(cm.shape), order


def runoff(cm, road, dx, dz):
  """D8 on the filled surface. Tops of road, void margins and edges end flow."""
  valid = cm != -(2**23)
  outlets = binary_dilation(~valid, structure=np.ones((3, 3), bool)) | road
  outlets[[0, -1], :] = True
  outlets[:, [0, -1]] = True
  level, downstream, order = spill(cm, outlets)
  steepest = np.zeros_like(level, dtype=float)
  ids = np.arange(level.size).reshape(level.shape)
  for i, j in NEIGHBOURS:
    grade = (level - np.roll(level, (-i, -j), (0, 1))) / np.hypot(i * dz, j * dx)
    # A strictly lower neighbour is always earlier in the flood. On flats
    # keep the discovery parent, also earlier even on a filled depression.
    take = (grade > steepest) & ~outlets
    downstream[take] = ids[take] + i * level.shape[1] + j
    steepest[take] = grade[take]
  next_cell = downstream.ravel().tolist()
  cells = valid.astype(int).ravel().tolist()
  for k in reversed(order):
    end = next_cell[k]
    if end >= 0:
      cells[end] += cells[k]
  cells = np.array(cells).reshape(cm.shape)
  assert cells[outlets].sum() == valid.sum()
  return level - cm, downstream, cells * (dx * dz)


def check():
  # Equal height apron, central pit and a single outlet through the rim.
  pit = np.full((7, 7), 20)
  pit[1:6, 1:6] = 9
  pit[3, 3], pit[0, 3] = 4, 8
  road = np.zeros_like(pit, dtype=bool)
  fill, _, area = runoff(pit, road, 2, 3)
  assert fill[3, 3] == 5 and area[0, 3] == 26 * 6
  # An intercepted ramp cannot deliver a single upslope pixel across the road.
  ramp = np.tile(np.arange(10, 1, -1), (9, 1))
  road = np.zeros_like(ramp, dtype=bool)
  road[:, 4] = True
  _, to, area = runoff(ramp, road, 1, 1)
  assert np.all(to[:, 4] == -1) and area[4, 4] == 4 and area[4, 5] == 1
  ramp[4, 7] = -(2**23)
  _, to, area = runoff(ramp, road, 1, 1)
  assert area[4, 7] == 0 and to[4, 6] == -1


if __name__ == '__main__':
  check()
