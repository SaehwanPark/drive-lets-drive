"""Prepare uncut review encodes and verify cadence and similarity against the masters."""

from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys
import gzip


def digest(path):
  with path.open('rb') as f:
    return sha256(f.read()).hexdigest()


def run(*args):
  return subprocess.check_output(
    ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y', *map(str, args)]
  )


def convert(src, quality=22):
  original = src / 'drive.mp4'
  output = src / 'review.mp4'
  stats = src / 'comparison.txt'
  final = src / 'encoding.json'
  if final.exists():
    data = json.loads(final.read_text())
    assert digest(original) == data['master'] and digest(output) == data['copy']
    return
  assert (src / 'done.json').exists()
  run(
    '-i',
    original,
    '-an',
    '-c:v',
    'libx264',
    '-preset',
    'medium',
    '-crf',
    str(quality),
    '-threads',
    '4',
    '-g',
    '60',
    '-movflags',
    '+faststart',
    output,
  )
  assert output.stat().st_size < 75 * 1024**2
  rows = run(
    '-threads',
    '4',
    '-i',
    original,
    '-threads',
    '4',
    '-i',
    output,
    '-filter_complex',
    f'[1:v][0:v]ssim=stats_file={stats}',
    '-an',
    '-f',
    'framemd5',
    '-',
  ).decode()
  vals = [float(r.split('All:')[1].split()[0]) for r in stats.read_text().splitlines()]

  assert '#tb 0: 1/60' in rows and '#dimensions 0: 1440x900' in rows
  decoded = [r.split(',') for r in rows.splitlines() if not r.startswith('#')]
  assert len(vals) == len(decoded) == len({r[-1] for r in decoded}) == 1440
  if min(vals) <= 0.91:
    assert quality > 18
    (src / f'rejected-{quality}.json').write_text(
      json.dumps(dict(sha=digest(output), min=min(vals), frame=1 + vals.index(min(vals))))
    )
    return convert(src, quality - 2)
  assert all([int(x) for x in r[1:4]] == [i, i, 1] for i, r in enumerate(decoded))
  (src / 'decode.gz').write_bytes(gzip.compress(rows.encode(), mtime=0))
  record = dict(
    crf=quality,
    master=digest(original),
    copy=digest(output),
    sound=digest(src / 'drive.wav'),
    stats=digest(stats),
    frames=len(vals),
    low=min(vals),
    mean=sum(vals) / len(vals),
  )
  final.write_text(json.dumps(record))
  print(src, output.stat().st_size, record['low'], record['mean'], flush=True)


if __name__ == '__main__':
  root = Path(sys.argv[1])
  for role in sys.argv[2:]:
    for tag in ['off', 'on']:
      src = root / 'ride' / role / tag
      convert(src, 20 if (src / 'rejected-22.json').exists() else 22)
