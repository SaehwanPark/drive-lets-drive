from pathlib import Path
import sys, secrets
import numpy as np

sys.path.insert(0, 'dev/av/blind')
from protocol import normalize, digest, canonical

folder = Path(sys.argv[1])
pair = ['bulkhead', 'trumpet']
secrets.SystemRandom().shuffle(pair)
records = {}
for key in pair:
  records[key] = []
  for i, k in enumerate([5, 13]):
    buf = np.fromfile(folder / (key + str(k) + '.pcm'), '<f4').reshape(-1, 2).astype(float)
    assert len(buf) == 144000
    raw, meter = normalize(buf)
    (folder / (key + str(i) + '.wav')).write_bytes(raw)
    records[key].append(dict(hash=digest(raw), peak=float(abs(buf).max()), **{'loudness': meter}))
(folder / 'levels.json').write_bytes(canonical(dict(xy=pair, yx=pair[::-1], records=records)))
