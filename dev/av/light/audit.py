"""Review the recorded light state and exposure without replaying the drive."""

from pathlib import Path
from hashlib import sha256
import json
import sys
from PIL import Image, ImageStat

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/data/av/72a')


def read(name):
  return json.loads((root / name).read_text())


def digest(name):
  return sha256((root / name).read_bytes()).hexdigest()


def check(rows, pairs):
  assert len(rows) == len(pairs)
  for record, paths in zip(rows, pairs, strict=True):
    assert sorted(record['xy']) == [0, 1] and record['xy'] == record['yx'][::-1]
    assert record['hashes'] == [digest(p + '.jpg') for p in paths]
    assert len(set(record['hashes'])) == 2


def field(tag, names):
  return [(f'{a}/{name}', f'{b}/{name}') for name in names for a, b in [tag]]


check(read('concept.json'), field(('fill', 'shade'), ['city', 'pass']))
check(read('implementation.json'), field(('film', 'facet'), ['city', 'pass', 'driver']))
check(
  read('revision.json'),
  [('final/driver', 'cluster/driver'), ('final/pass', 'final/swap'), ('final/t534', 'final/t536')],
)

samples = read('final/light.json')
anchor = samples['pass']
for tag, shot in samples.items():
  assert shot['patches'] == shot['contact'] == [4, 4]
  assert [x > 1 for x in shot['intensity']] == shot['signal']
  for key in ['sun', 'sky', 'beam']:
    assert shot[key] == anchor[key]
  if tag in ('t534', 't536'):
    continue
  assert shot['tick'] == 568 and shot['floor'] == anchor['floor']
  other = tag in ['swap', 'inside']
  assert shot['paints'] == (anchor['paints'][::-1] if other else anchor['paints'])
  for key in ['position', 'orientation']:
    assert shot[key] == (samples['driver'] if tag in ['driver', 'inside'] else anchor)[key]
assert samples['t534']['signal'] == [False, False]
assert samples['t536']['signal'] == [False, True]
assert anchor['signal'] == [True, True]
for stage in ['base', 'shade', 'fill', 'film', 'facet', 'cluster']:
  shots = read(stage + '/light.json')
  for tag, shot in shots.items():
    for key in ['tick', 'site', 'gap', 'speed', 'position', 'orientation', 'paints', 'signal']:
      assert shot[key] == samples[tag][key], (stage, key)


def luminance(tag):
  with Image.open(root / ('final/' + tag + '.jpg')) as frame:
    assert frame.size == (1440, 900)
    y = frame.convert('L')
    return [
      round(ImageStat.Stat(region).mean[0], 3)
      for region in [y, y.crop((440, 48, 910, 260)), y.crop((586, 579, 849, 873))]
    ]


print('mean luminance, sky, car', luminance('pass'), luminance('return'))
for path, d in read('hashes.json').items():
  assert digest(path) == d
