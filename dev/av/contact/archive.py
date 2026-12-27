"""Keep the recorded game buses and the listening order. Never bundle the comparison stills."""

import gzip
import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np

source = Path(sys.argv[1])
dest = Path(sys.argv[2])
dest.mkdir(parents=True, exist_ok=True)


def save(group, data):
  (dest / group).write_text(json.dumps(data, indent=2) + '\n')


def load(f):
  return json.loads((source / f).read_text())


def digest(p):
  return sha256(p.read_bytes()).hexdigest()


for key in ['images', 'drives']:
  shutil.copytree(source / key, dest / key, dirs_exist_ok=True)
for f in ['stages.json', 'events.json', 'meter.json.gz', 'absent.json']:
  shutil.copyfile(source / f, dest / f)
originals = {}
for group in ['concept', 'implementation', 'revision']:
  ledger = load(group + '.json')
  assert ledger['xy'] == ledger['yx'][::-1] and sorted(ledger['xy']) == [0, 1]
  for name, h in zip(ledger['files'], ledger['hashes'], strict=True):
    assert digest(source / (name + '.f32')) == h
    originals[name] = h
  save(group + '.json', ledger)
for name in ['base', 'contest']:
  originals[name] = digest(source / (name + '.f32'))
for name in originals:
  source_pcm = source / (name + '.f32')
  samples = np.fromfile(source_pcm, dtype='<f4')
  assert np.isfinite(samples).all() and 0 < abs(samples).max() < 1
  subprocess.run(
    [
      'ffmpeg',
      '-v',
      'error',
      '-f',
      'f32le',
      '-ar',
      '48000',
      '-ac',
      '2',
      '-i',
      str(source_pcm),
      '-c:a',
      'flac',
      '-sample_fmt',
      's32',
      '-n',
      str(dest / (name + '.flac')),
    ],
    check=True,
  )
mix = np.fromfile(source / 'contest.f32', '<f4').reshape(-1, 2)
meter = np.array(json.load(gzip.open(source / 'meter.json.gz')))
assert meter[0, 0] == 0 and np.all(np.diff(meter[:, 0]) == 128) and meter[-1, 0] + 128 >= len(mix)
marks = {k: t for k, t, _ in load('events.json')['marks']}


def levels(start, end):
  m = meter[(meter[:, 0] >= start * 48000) & (meter[:, 0] < end * 48000), 1:]
  assert len(m)
  return ((m.mean(axis=0) / 128) ** 0.5).round(7).tolist()


moments = {
  'stand': levels(0.26, 0.44),
  'loop': levels(marks['loop'] - 0.05, marks['loop'] + 0.05),
  'left': levels(2.41, 2.58),
  'wall': levels(3.98, 4.4),
  'stones': levels(5.17, 5.61),
  'pause': levels(marks['pause'] + 0.22, marks['resume'] - 0.02),
  'resume': levels(marks['resume'] + 0.045, marks['resume'] + 0.14),
  'mute': levels(marks['mute'] + 0.21, marks['restore'] - 0.01),
  'restore': levels(marks['restore'] + 0.08, marks['restore'] + 0.18),
}
assert moments['left'][2] > moments['left'][3] and moments['stones'][2] < moments['stones'][3]
assert moments['stand'][5] > moments['stand'][4] and min(moments['loop'][2:4] + moments['loop'][6:8]) > 0
assert moments['wall'][2] > 0 and moments['wall'][6:8] == [0, 0]
for tag in ['pause', 'mute']:
  assert max(moments[tag][:2]) < 1e-5
for tag in ['resume', 'restore']:
  assert min(moments[tag][:2]) > 0 and max(moments[tag][2:4]) < 1e-5
save(
  'mix.json',
  dict(
    raw=originals,
    peak=float(abs(mix).max()),
    channels=['master', 'road', 'traffic', 'radio', 'drive'],
    stereoRms=moments,
  ),
)
save(
  'hashes.json',
  {
    str(p.relative_to(dest)): digest(p)
    for p in sorted(dest.rglob('*'))
    if p.is_file() and p.name != 'hashes.json'
  },
)
print('archived', len(originals), 'stereo files')
