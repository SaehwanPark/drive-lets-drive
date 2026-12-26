from pathlib import Path
import numpy as np
import pyloudnorm as pyln
import sys, json
from hashlib import sha256

root = Path(sys.argv[1])
meter = pyln.Meter(48000)
log = {}
for name in ['main', 'backup']:
  path = root / f'{name}.pcm'
  values = np.fromfile(path, '<f4').reshape(32, 48000, 2)
  log[name] = [meter.integrated_loudness(samples[9600:]) for samples in values]
  log[name + 'Sha'] = sha256(path.read_bytes()).hexdigest()
ratio = 10 ** ((np.array(log['main']) - np.array(log['backup'])) / 20)
log['ratio'] = ratio.round(4).reshape(4, 8).tolist()
print(log['ratio'])
(root / 'calibration.json').write_text(json.dumps(log, indent=2))
if '--write' in sys.argv:
  Path('src/audio/motor/ratio.json').write_text(json.dumps(log['ratio']) + '\n')
