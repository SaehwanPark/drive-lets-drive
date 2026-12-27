"""Collect the two-car recovery and step the prescribed linkage independently."""
import json,sys,hashlib
from pathlib import Path
from shutil import copytree,copyfile


root=Path(sys.argv[1])
if len(sys.argv)>2:
  stage=Path(sys.argv[2])
  root.mkdir(parents=True,exist_ok=True)
  copytree(stage/'wing/faults',root,dirs_exist_ok=True)
  copyfile(stage/'retention.json',root/'retention.json')

files={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(root.rglob('*')) if f.is_file() and f.name!='hashes.json'}
if len(sys.argv)>2:
  (root/'hashes.json').write_text(json.dumps(files,indent=2)+'\n')
assert files==json.loads((root/'hashes.json').read_bytes())
records=json.loads((root/'retention.json').read_bytes())
assert len(records['results'])==6 and len({x['personal'] for x in records['results']})==6
for car in ['gt2','gt3']:
  history=None
  for path,backend in [('gpu','WebGPU'),('gl','WebGPU→WebGL2')]:
    folder=root/path/car
    info=json.loads((folder/'info.json').read_bytes())
    assert info['backend']==backend and info['count']==[2,2] and info['spacing']>9
    assert info['attempts']==['wrong','short','normal','late']
    assert max(map(abs,info['gap']+info['gap1']+info['released']['offsets']))<.001
    assert info['released']['leased']==7 and info['released']['maps']==2
    assert len(info['flaps'])==80 and len(info['trace'])==16
    assert len({files[str(f.relative_to(root))] for f in folder.glob('flap*.jpg')})==5
    if history:assert history==info['flaps']
    history=info['flaps']
    for i,(tick,who,j,v0,v1,b0,b1,x) in enumerate(history):
      assert tick==2*(i+1) and min(v0,v1)>55 and who==int(i<40) and j==i%40
      assert [b0,b1]==[int(j<17 and not who),int(j<17 and who)]
      u=min((j+1)/15,1,max(0,(36-j)/20)) if who==int(car=='gt2') else 0
      assert abs(x+.52*u*u*(3-2*u))<1e-7
print(len(files),'files, six bound ghosts, four recoveries and 320 linkage poses')
