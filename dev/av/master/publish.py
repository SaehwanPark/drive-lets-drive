"""Bind existing 76B takes to 63A and mux one continuous game-audio reel."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip
import json
import shutil
import subprocess
import sys

ORDER = ('city', 'gp', 'north', 'south', 'down', 'up', 'practice')
DOCS = Path('docs/data/av')
PCM = ('-f', 's16le', '-ar', '48000', '-ac', '2')


def sha(p):
  return sha256(p.read_bytes()).hexdigest()


def get(p):
  return json.loads(gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_bytes())


def mux(video, pcm, target):
  # No audio padding at the cuts. Only the presentation copy goes through AAC.
  subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-n', *video, *PCM, '-i', pcm,
                  '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac',
                  '-b:a', '256k', '-movflags', '+faststart', target], check=True)


def pack(source, out, work):
  manifest = source / 'candidate/candidate.json'
  archive = get(manifest)
  index = dict(archive=archive, scenes={})
  traces = {}
  timeline = []
  audio = work / 'reel.pcm'
  with audio.open('wb') as stream:
    for n in ORDER:
      path = source / 'takes' / n
      picture, sound = path / 'picture.mp4', path / 'sound.pcm'
      delivery = get(path / 'delivery.json')
      trace = get(path / 'raw.json.gz')
      base = DOCS / '63a' / (n + '.json.gz')
      previous = get(base)
      if (path / 'complete').read_text() != archive['zip'] or delivery['archive'] != archive['zip']:
        raise ValueError(n + ' came from a different ZIP')
      merged = {**delivery, **trace}
      for key in ('id', 'start', 'light', 'view', 'backend', 'roster', 'seed', 'input',
                  'viewport', 'frames', 'rows', 'events'):
        if merged[key] != previous[key]:
          raise ValueError(n + ' diverged from the locked drive at ' + key)
      if sha(sound) != delivery['audio'] or sound.stat().st_size != delivery['frames'] * 800 * 4:
        raise ValueError(n + ' stereo sample mismatch')
      # Camera response changed. Only the identical physics array is shared.
      del merged['rows']
      traces[n] = dict(baseline=base.as_posix(), baselineSha=sha(base), **merged)
      movie, flac = out / (n + '.mp4'), out / (n + '.flac')
      mux(['-i', picture], sound, movie)
      if (path / 'sound.flac').exists():
        shutil.copyfile(path / 'sound.flac', flac)
      else:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-n', *PCM, '-i', sound, flac], check=True)
      raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', flac, *PCM, '-'])
      if sha256(raw).hexdigest() != delivery['audio']:
        raise ValueError('Lossless copy mismatch for ' + n)
      stream.write(raw)
      timeline.append("file '" + picture.resolve().as_posix().replace("'", "'\\''") + "'\n")
      files = [path / f for f in ('entry.jpg', 'cue.jpg', 'road.jpg', 'after.jpg')]
      shutil.copyfile(path / 'road.jpg', out / (n + '-road.jpg'))
      index['scenes'][n] = dict(tick0=delivery['start'], cueFrame=delivery['centre'],
                                input=delivery['input'], roster=trace['roster'],
                                sources={f.name:sha(f) for f in (picture, sound, *files)},
                                mp4=sha(movie), flac=sha(flac))
  listfile = work / 'scenes.txt'
  listfile.write_text(''.join(timeline))
  name = 'drive-lets-drive-' + archive['version'] + '-reel.mp4'
  reel = work / name
  mux(['-f', 'concat', '-safe', '0', '-i', listfile], audio, reel)
  evidence = out / 'traces.json.gz'
  evidence.write_bytes(gzip.compress(json.dumps(traces, separators=(',', ':')).encode(), mtime=0))
  index.update(reel=dict(name=name, sha256=sha(reel)), traces=sha(evidence))
  (out / 'master.json').write_text(json.dumps(index, indent=2) + '\n')
  return reel


if __name__ == '__main__':
  folder = DOCS / '76b'
  folder.mkdir(parents=True, exist_ok=True)
  with TemporaryDirectory(dir='artifacts') as temp:
    stage = Path(temp) / 'assembled'
    stage.mkdir()
    film = pack(Path(sys.argv[1]), stage, Path(temp))
    pairs = [(p, folder / p.name) for p in stage.iterdir()] + [(film, Path('artifacts') / film.name)]
    for p, dest in pairs:
      if dest.exists() and sha(p) != sha(dest):
        raise FileExistsError(dest)
    for p, dest in pairs:
      if not dest.exists():
        p.rename(dest)
    print('Saved', len(ORDER), 'takes and', film.name)
