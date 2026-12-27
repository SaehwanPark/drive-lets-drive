"""Store the engine and tail as separate takes, present only a level-matched mix."""

from pathlib import Path
import sys
import numpy as np
import json, wave, gzip
from io import BytesIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blind'))
from protocol import normalize, canonical, digest, RATE, RANDOM

folder, car, stage = sys.argv[1:4]
root = Path(folder) / car / 'audio'
live = stage == 'final'
dest = root / stage
dest.mkdir(exist_ok=True)
meta = json.loads(gzip.decompress((root / 'before/stock.json.gz').read_bytes()))
files = [root / name / 'stock.pcm' for name in ('before', 'after')] if live else sorted(dest.glob('*.pcm'))
assert len(files) == 2
# Design puts the first upshift in context. Implementation includes the
# throttle closure at 638 and return at 738. Final uses the first upshift.
at = 600 if stage not in ('design', 'final') else max(0, meta['shifts'][0] - 210)
if stage == 'ports':
  at = 251  # The climb through second gear and the next return to power.
RANDOM.shuffle(files)
mapping = []
takes = []
for n, p in enumerate(files):
  data = p.read_bytes()
  samples = np.frombuffer(data, dtype='<f4').reshape(-1, 2).astype(float)
  assert samples.shape == (384000, 2) and np.isfinite(samples).all() and np.max(abs(samples)) < 1
  crop = samples[at * 400 : (at + 360) * 400]
  if live:
    mix = crop
  else:
    # Near chase, opposite sides of the car. The two channels here are
    # independent mono emitters, panned in the actual mixer for finals.
    rear = car.startswith('rr_')
    mix = crop @ np.array([[0.69, 0.69] if rear else [0.51, 0.51], [0.58, 0.64]])
  wav, stats = normalize(mix)
  (dest / ('XY'[n] + '.wav')).write_bytes(wav)
  with wave.open(BytesIO(wav), 'rb') as f:
    takes.append(f.readframes(f.getnframes()))
  mapping.append(dict(file=str(p.relative_to(root)), sha=digest(data), sample=digest(wav), **stats))
assert mapping[0]['sample'] != mapping[1]['sample']
order = dict(
  xy=mapping, yx=[x['sample'] for x in reversed(mapping)], start=at, trace=digest(canonical(meta['trace']))
)
(dest / 'pair.json').write_bytes(canonical(order))
with wave.open(str(dest / 'compare.wav'), 'wb') as w:
  w.setparams((2, 2, RATE, 0, 'NONE', 'PCM'))
  w.writeframes(bytes(0).join(x + bytes(4 * 7200) for x in takes + takes[::-1]))
