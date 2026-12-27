import random, sys, json, hashlib
from pathlib import Path
import numpy as np
import pyloudnorm as loudness
from scipy.io import wavfile
d=Path(sys.argv[1])/'starter'
rng=random.Random(281)
meter=loudness.Meter(48000)
pairs=[]
for id in ['ff_compact','idr','r32']:
 files=[d/(id+'-'+method+'.f32') for method in ['installed','resonant']]
 rng.shuffle(files)
 tracks=[]
 for f in files:
  y=np.fromfile(f,'<f4').reshape(-1,2)
  level=meter.integrated_loudness(y)
  tracks.append(({'id':id,'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'level':level},y*10**((-21-level)/20)))
 pairs.append(tracks)
rng.shuffle(pairs)
for i,takes in enumerate(pairs):
 for reverse,order in enumerate([takes,takes[::-1]]):
  out=np.concatenate([order[0][1],np.zeros((9600,2)),order[1][1]])
  assert np.max(np.abs(out))<1
  wavfile.write(d/f'{i}-{reverse}.wav',48000,out.astype('<f4'))
(d/'pairs.json').write_text(json.dumps([[meta for meta,y in take] for take in pairs]))
