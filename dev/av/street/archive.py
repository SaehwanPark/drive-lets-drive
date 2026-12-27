"""Preserve original comparison clips, anonymous S media and one copy of each physics trace."""

from pathlib import Path
import json, sys, gzip, shutil, subprocess, hashlib
import numpy as np


def digest(p):
  return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
  return json.loads(p.read_bytes())


def archive(folder, dest, ids):
  dest.mkdir(exist_ok=True, parents=True)

  def store(p, q):
    q.parent.mkdir(parents=True, exist_ok=True)
    if q.exists():
      assert digest(p) == digest(q), q
    else:
      shutil.copyfile(p, q)

  for p in ['recovery.json', 'garage.json']:
    if (folder / p).is_file():
      store(folder / p, dest / p)
  for id in ids:
    source = folder / id / 'audio'
    out = dest / id
    for p in source.rglob('*'):
      if (
        p.suffix in {'.wav', '.json', '.jpg'}
        and p.name != 'compare.wav'
        and not p.name.startswith('comparison0')
        and not p.name.startswith('comparison1')
      ):
        store(p, out / p.relative_to(source))
    for file in source.glob('*/pair.json'):
      pair = read(file)
      assert len(pair['xy']) == 2 and pair['yx'] == [x['sample'] for x in pair['xy'][::-1]]
      for x, name in zip(pair['xy'], ['X', 'Y'], strict=True):
        assert x['sample'] == digest(file.parent / (name + '.wav'))
        assert x['sha'] == digest(source / x['file'])
    counts = read(source / 'ear/results.json')['counts']
    assert all(row['passGate'] for row in counts.values())
    rows = {}
    for name in ['stock', 'tuned']:
      dst = out / (name + '.json.gz')
      store(source / 'before' / (name + '.json.gz'), dst)
      trace = gzip.decompress(dst.read_bytes())
      assert trace == gzip.decompress((source / 'after' / dst.name).read_bytes())
      report = json.loads(trace)
      phases = {}
      for state in ['before', 'after']:
        p = source / state / (name + '.pcm')
        sound = np.frombuffer(p.read_bytes(), '<f4').reshape(-1, 2)
        assert sound.shape == (384000, 2) and 0 < np.max(abs(sound)) < 1
        phases[state] = dict(
          pcm=digest(p), peak=float(np.max(abs(sound))), rms=float(np.sqrt(np.mean(sound**2)))
        )
        target = out / (name + '-' + state + '.ogg')
        if not target.exists():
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
              p,
              '-c:a',
              'libopus',
              '-b:a',
              '144k',
              target,
            ],
            check=True,
          )
      assert phases['before']['pcm'] != phases['after']['pcm']
      rows[name] = dict(
        trace=digest(dst), ticks=len(report['trace']), shifts=report['shifts'], outputs=phases
      )
    (out / 'comparison.json').write_text(json.dumps(rows, indent=2) + '\n')
    print(id, [(r['correct'], r['items']) for r in counts.values()])
  index = dest / 'hashes.json'
  entries = {
    str(p.relative_to(dest)): digest(p) for p in sorted(dest.rglob('*')) if p.is_file() and p != index
  }
  index.write_text(json.dumps(entries, indent=2) + '\n')


if __name__ == '__main__':
  archive(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
