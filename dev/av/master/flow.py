"""Join Chrome compositor pictures on the live menu-to-return audio clock."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from publish import DOCS, get, sha


def align(folder, out):
  session = get(folder / 'session.json')
  source = folder / 'mix.webm'
  if not session['complete'] or sha(source) != session['audio']:
    raise ValueError('Unfinished recording')
  if session['receipt']['zip'] != get(out / 'master.json')['archive']['zip']:
    raise ValueError('Wrong candidate')
  origin = session['log'][0][0]
  shots = {}
  for stamp, picture in get(folder / 'cuts.json'):
    shots[max(0, round(stamp-origin))] = picture
  order = sorted(shots)
  dst = out / 'session.mp4'
  metadata = out / 'session.json'
  if dst.exists() or metadata.exists():
    raise FileExistsError('Keep previous capture')
  with TemporaryDirectory(dir=folder) as work:
    seq = Path(work) / 'pictures.ffconcat'
    with seq.open('w') as track:
      track.write('ffconcat version 1.0\n')
      for index, t in enumerate(order):
        track.write(f"file '../frames/{shots[t]}'\noption framerate 1000\n")
        if index+1 < len(order):
          track.write(f'duration {(order[index+1]-t)/1000:.3f}\n')
    film = Path(work) / dst.name
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-n', '-safe', '0', '-f', 'concat',
                    '-i', seq, '-i', source, '-map', '0:v', '-map', '1:a', '-fps_mode', 'vfr',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '15', '-c:a', 'aac',
                    '-b:a', '256k', '-movflags', '+faststart', film], check=True)
    film.rename(dst)
  session.update(video=sha(dst), cuts=sha(folder / 'cuts.json'), marks={
    p.stem: dict(**get(p.with_suffix('.json')), jpg=sha(p)) for p in sorted(folder.glob('*.jpg'))
  })
  session['log'] = [[round(t-origin), event, detail] for t,event,detail in session['log']]
  metadata.write_text(json.dumps(session, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
  align(Path(sys.argv[1]) / 'session', DOCS / '76b')
