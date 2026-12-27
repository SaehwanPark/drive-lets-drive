"""Seal a single stereo run, its controls and the already locked sound verdict."""

from pathlib import Path
import numpy as np
import sys, json, subprocess
from shutil import copyfile
from hashlib import sha256


def digest(path):
  return sha256(path.read_bytes()).hexdigest()


def level(x, a, b):
  return np.mean(x[round(48000 * a) : round(48000 * b)] ** 2, axis=0) ** 0.5


def take(path, out):
  raw = np.fromfile(path, '<f4').reshape(-1, 2).astype(float)
  blocks = raw.reshape(-1, 2400, 2)
  peak = np.abs(blocks).max(axis=1)
  rms = np.sqrt(np.mean(blocks**2, axis=1))
  assert np.all(peak < 1)
  report = dict(
    sha256=digest(path),
    samples=len(raw),
    peak=float(peak.max()),
    rms50ms=rms.round(7).tolist(),
    peak50ms=peak.round(7).tolist(),
  )
  if report['peak']:
    subprocess.run(
      [
        'ffmpeg',
        '-nostdin',
        '-loglevel',
        'error',
        '-f',
        'f32le',
        '-ac',
        '2',
        '-ar',
        '48000',
        '-i',
        path,
        '-c:a',
        'libopus',
        '-b:a',
        '144k',
        out,
      ],
      check=True,
    )
  return raw, report


def save(src, dst):
  dst.mkdir(parents=True, exist_ok=False)
  paths = [src / 'energy.json.gz', src / 'chrome.json.gz', src / 'fitted/positions.json']
  for folder in ['principle', 'instrument', 'detail', 'ear', 'contrast']:
    paths.extend(
      p for p in (src / folder).rglob('*') if p.suffix in ('.wav', '.json') and p.name != 'comparison.json'
    )
  for path in paths:
    target = dst / path.relative_to(src)
    target.parent.mkdir(parents=True, exist_ok=True)
    copyfile(path, target)
  stats = {}
  for name in ['base', 'fitted']:
    for channel in ['drive', 'left', 'right']:
      key = name + '-' + channel
      sound, stats[key] = take(src / name / (channel + '.pcm'), dst / (key + '.ogg'))
      assert len(sound) == 16 * 48000
      if name == 'base':
        assert bool(stats[key]['peak']) == (channel == 'drive')
        continue
      assert stats[key]['peak'] > 0
      assert np.max(np.abs(sound[:47520])) < 1e-6 and np.max(np.abs(sound[-12000:])) < 1e-6
      if channel != 'drive':
        rms = level(sound, 5.78, 6.22)
        near = int(channel == 'right')
        balance = 20 * np.log10(rms[near] / rms[1 - near])
        assert balance > 0
        stats[key].update(passRms=rms.tolist(), nearDb=float(balance))
      if channel == 'left':
        lost, back = [float(level(sound, a, b).max()) for a, b in [(11.58, 11.74), (12.3, 12.5)]]
        assert lost < 1e-6 and back > 0.003
        stats[key].update(lost=lost, back=back)
  (dst / 'mix.json').write_text(json.dumps(stats) + '\n')
  (dst / 'hashes.json').write_text(
    json.dumps(
      {str(p.relative_to(dst)): digest(p) for p in sorted(dst.rglob('*')) if p.is_file()}, indent=2
    )
    + '\n'
  )


if __name__ == '__main__':
  save(*map(Path, sys.argv[1:]))
