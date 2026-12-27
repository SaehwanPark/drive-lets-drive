"""Archive only our renders, not the external pictures on the comparison boards.
avpython -B dev/av/cars/audit.py docs/data/av/66a [--save artifacts/av/66a r32 vault]
"""

import gzip
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
import sys

sys.path[:0] = ['tools/av', 'dev/av/identity']
from judge import verify
from glb import Model
from standard import record_electric,check_electric


def read(file):
  data = file.read_bytes()
  return json.loads(gzip.decompress(data) if file.suffix == '.gz' else data)


def sha(file):
  return sha256(file.read_bytes()).hexdigest()


def save(root, src, car, winner):
  root.mkdir(parents=True, exist_ok=True)

  def take(path):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    copyfile(src / path, target)

  if (src / 'preview.json').exists():
    (root / 'menu').mkdir(exist_ok=True)
    copyfile(src / 'preview.json', root / 'menu/comparison.json')
    for name in ('real.png', 'approx.png'):
      copyfile(src / name, root / 'menu' / name)
  # No comparison JPEGs: they contain external reference pictures.
  for path in src.glob('*/*.json'):
    if path.stem in ('comparison', 'comparison-gl', 'reserve', 'correction', 'validation', 'fit', 'slopes'):
      take(path.relative_to(src))
  for path in src.glob('*/*/shots.json.gz'):
    stage, name = path.parent.relative_to(src).parts
    if stage == 'prior':
      continue
    take(path.relative_to(src))
    data = read(path)
    labels = ['side', 'back']
    if stage == 'final':
      labels = (
        list(data['photos'])
        if name == 'live'
        else ['launch', 'driver', 'stop']
        if name.endswith('-gl')
        else ['launch', 'front', 'side', 'brake', 'driver', 'stop']
      )
    elif stage in ('sight','gauge'):
      labels=['driver','steer']
    elif stage in ('interior', 'visibility'):
      labels = ['driver', 'wide']
    elif stage in ('actuator', 'pivot'):
      labels = ['nose', 'rise', 'return', 'open', 'dawn']
    elif stage == 'seams':
      labels = ['nose', 'stripe', 'side', 'brake', 'back', 'turn']
    elif stage in ('deck', 'tail'):
      labels = ['brake', 'back', 'stripe', 'road', 'stop']
    elif stage in ('skyline', 'hatch'):
      labels = ['front', 'side', 'back', 'brake']
    elif stage == 'coupe':
      labels = ['nose', 'brake', 'side']
    elif stage == 'clearance':
      labels = ['turn', 'stripe', 'wide']
    elif stage == 'sunk':
      labels = ['launch'] if name == 'live' else []
    elif stage in ('correction', 'movement'):
      labels = ['nose', 'back', 'brake']
    if data.get('form') or data.get('cabinStudy'):
      labels = list(data['photos'])
    # Preserve the exact in-house frames in each anonymous comparison too.
    marks = {
      value
      for key in ('comparison', 'comparison-gl', 'reserve', 'correction', 'validation')
      if (index := src / stage / (key + '.json')).exists()
      for row in read(index)
      for value in row['hashes']
    }
    labels = sorted(set(labels) | {k for k, h in data['photos'].items() if h in marks})
    for label in labels:
      take(path.parent.relative_to(src) / (label + '.jpg'))
    motion = path.parent / 'motion.json'
    if motion.exists():
      take(motion.relative_to(src))
    fit = path.parent / 'fit.json'
    if fit.exists():
      take(fit.relative_to(src))
  standard=not (src/'wheels/gl.json.gz').exists()
  for name in (('gpu',) if standard else ('gpu','gl')):
    take('wheels/' + name + '.json.gz')
    if (src / ('load/' + name + '.json')).exists():
      take('load/' + name + '.json')
  for f in (src / 'wheels').glob('*.jpg'):
    if not f.name.startswith('comparison') and not f.name.endswith('.preview.jpg'):
      take(f.relative_to(src))
  if (src / 'lamps').exists():
    for pattern in ('dev-*.jpg', 'control-*.jpg'):
      for f in (src / 'lamps').glob(pattern):
        take(f.relative_to(src))
  for group in ('optics', 'support', 'concealed'):
    for f in (src / group).glob('*'):
      if f.name == 'rows.json.gz' or (
        f.suffix == '.jpg' and not f.name.startswith('comparison') and not f.name.endswith('.preview.jpg')
      ):
        take(f.relative_to(src))
  for folder in ('sketch', 'dev', 'trial', 'control', 'updated'):
    origin = src / folder / 'blind'
    if origin.exists():
      for f in ('verdict.json', 'private/register.json', 'private/locked.json', 'ratings.json.gz'):
        take(Path(folder) / 'blind' / f)
  for name in ('five','trio','faults','hold1/blind','hold2/blind','hold3/blind'):
    if (src/name).is_dir():
      copytree(src/name,root/name,dirs_exist_ok=True)
  for name in ('metrology','projection','contacts','exposure','aero','contrast','pillars','canopy','lens','glass'):
    for f in (src/name).glob('*'):
      if (f.suffix=='.jpg' and not f.name.startswith('comparison')) or f.suffix=='.gz' or f.name=='pair.json':
        take(f.relative_to(src))
  copytree(src / 'valid/blind', root / 'blind', dirs_exist_ok=True)
  normalized=Model(Path('assets/normalized/av/cars') / (car + '.glb'), True)
  report = normalized.report
  if car=='awd_rally' and winner=='split':
    from shading import record
    record(root,src,normalized,read)
  if car=='idr':
    record_electric(root,src,normalized,Model,read,take)
  if car=='evo':
    from standard import transfer
    transfer(root,src,normalized,Model,read)
  if car in ('one','evo'):
    for part in ('angles.json','open.jpg','closed.jpg'):
      take('wing/'+part)
  model = read(Path('src/shared/car-models.json'))[car]
  master = Path('assets/source/cars') / car
  stats = dict(
    car=car,
    chosen=winner,
    setup='standard' if standard else 'archive',
    master=sha(master / (car + '.blend')),
    contract=read(master / 'contract.json'),
    normalized=report,
    packed=model,
    preview=sha(Path('public/circuits/legends.webp' if car in ('gt2','gt3','idr','one','evo') else 'public/circuits/cars.webp' if '_' in car else 'public/circuits/sports.webp')),
  )
  (root / 'model.json').write_text(json.dumps(stats, indent=2) + '\n')
  files = {
    str(p.relative_to(root)): sha(p)
    for p in sorted(root.rglob('*'))
    if p.is_file() and p != root / 'hashes.json'
  }
  (root / 'hashes.json').write_text(json.dumps(files, indent=2) + '\n')


def check_popups(root, selected, car):
  from math import radians
  stop = .586 if car == 'ae86' else .47
  motion = read(selected / 'motion.json')
  assert motion['sha256'] == read(selected / 'fit.json')['source']
  expected = {'rolled': 50, 'shutter': 8, 'wedged': 30, 'folded': 24}
  if car=='ae86':
    expected={'can':88,'roller':8}
    assert {p.parent.name for p in root.glob('*/*/motion.json')}=={'can','shell','garnish','roller','flush','blister'}
  for path in root.glob('*/*/motion.json'):
    moving = read(path)['motions']
    assert sorted(moving) == ['Lift_L', 'Lift_R']
    count = 0
    for steps in moving.values():
      assert len(steps) == 33 and steps[0][0] == 0 and steps[-1][0] > 26
      limit = stop
      if car=='nsx' and path.parent.name in ('rolled','shutter','sections','foil'):
        limit=.468
      elif car=='nsx' and path.parent.name=='unit':
        limit=.489
      assert abs(radians(steps[-1][0])-limit)<1e-6
      assert all(a[0] < b[0] for a, b in zip(steps, steps[1:]))
      count += sum(len(step[2]) for step in steps)
    assert count == expected.get(path.parent.name, 0), (path, count)
  rig = selected if car=='ae86' else root/'pivot/arcbox'
  sample = read(rig / 'shots.json.gz')['actuation']
  assert sample[0]['lift'] == sample[-1]['lift'] == 0 and sample[211]['lift'] == sample[511]['lift'] == 1
  assert 0 < sample[26]['lift'] < sample[18]['lift'] < 1
  if car=='ae86': return
  for name in ['support', 'optics']:
    data = read(root / name / 'rows.json.gz')
    assert len(data) == 6 and all(len(case) == 4 for case in data.values())
    if name == 'support':
      assert all(x['code'] == 'nsx' for x in data['spacing-new'])
      assert all(x['code'] == 'r32' for x in data['spacing-previous'])
      assert not any(x['code'] in ('nsx', 'r32') for x in data['spacing-pilot'])
  assert read(root / 'blind/verdict.json')['spacing'] is True


def check(root):
  entries = read(root / 'hashes.json')
  for f, value in entries.items():
    assert sha(root / f) == value, f
  meta = read(root / 'model.json')
  contract = meta['contract']
  car = meta['car']
  master = Path('assets/source/cars') / car
  assert sha(master / (car + '.blend')) == meta['master'] and contract == read(master / 'contract.json')
  standard=meta.get('setup')=='standard'
  refined=car=='awd_rally' and meta['chosen']=='split'
  study=meta['packed']
  kind='shots.json.gz' if refined or car in ('idr','evo') else 'fit.json'
  best = list(root.glob('*/' + meta['chosen'] + '/'+kind))
  assert len(best)==1
  if refined:
    from shading import check as repaired
    fit,study=repaired(root,meta,read,Model(Path('assets/normalized/av/cars/awd_rally.glb'),True))
    assert read(root/'surface/live/shots.json.gz')['source']==meta['packed']['sha256']
  elif car=='idr':
    fit=check_electric(root,meta,read)
  elif car=='evo':
    fit=read(root/'fascia2/fillet/fit.json')
    ref=read(root/'hull.json')
    assert ref['checked']==fit['source'] and ref['normalized']==meta['normalized']['sha256']
  else:
    fit=read(best[0].parent/'fit.json')
    assert fit['source']==meta['master']
  assert abs(fit['seat'] - contract['cameras']['Eye'][0]) < 0.001 and fit['nearest'] > 0.14
  assert len(fit['cases']) == (8 if standard else 60) and all(
    abs(v['touch']) < 0.001 and not v['conflicts'] for v in fit['cases']
  )
  assert read(best[0].parent / 'shots.json.gz')['source'] == meta['normalized']['sha256']
  if car not in ('r32','nsx'):
    assert abs(fit.get('crown', fit['size'][2]) - contract['height'])<.001
    assert abs(fit['size'][0] - 2*contract['halfLength'])<.001
  if car in ('one','evo'):
    from standard import check_hybrid
    check_hybrid(root, best[0].parent, meta, fit, read)
  if car == 'nsx':
    assert abs(fit['size'][2] - contract['height']) < 0.001
    for i, wheel in enumerate(contract['wheels']):
      assert abs(wheel['radius'] - (0.293 if i < 2 else 0.3157)) < 1e-6
  if car in ('gt2','gt3'):
    assert abs(fit['width'] - 2*contract['halfWidth'])<.001
    assert abs(fit['crown'] - (1.297 if car=='gt2' else 1.322))<.001
    assert all(abs(w['radius']-.356)<1e-6 for w in contract['wheels'])
    if car=='gt3':
      motion=read(best[0].parent/'motion.json')
      assert motion['sha256']==fit['source']
      sweep=motion['motions']['FlapPivot']
      assert len(sweep)==33 and all(not row[2] for row in sweep)
      from math import radians
      assert all(abs(radians(row[0])+.52*i/32)<1e-6 for i,row in enumerate(sweep))
    for path in root.glob('aero/*.json.gz'):
      scored=read(path)
      assert all(len(rows)==14 and all(x['match'] for x in rows) for rows in scored['sets'])
    assert read(root/'blind/verdict.json')['calibrated']=='daylight'
  if car == 'ae86':
    assert abs(fit['width']-1.625)<.001
    assert all(abs(w['radius']-.2946)<1e-6 for w in contract['wheels'])
  if car in ('nsx','ae86'):
    check_popups(root, best[0].parent, car)
  base = read(root / 'final/live/shots.json.gz')
  assert base['source'] == study['sha256']
  for path in root.glob('*/*/shots.json.gz'):
    data = read(path)
    if path.parent.name not in ('coupe', 'skycrest', 'trueno'):
      if data.get('form'):
        assert standard and path.parent.parent.name != 'final'
        if path.parent.parent.name in ('surface','bead'):
          assert car=='awd_rally' and set(data['photos'])=={'nose','turn'}
        elif path.parent.parent.name == 'press':
          assert set(data['photos']) == {'nose', 'back', 'brake'}
        else:
          assert 'side' in data['photos'] and ('back' in data['photos'] or 'turn' in data['photos'])
      elif data.get('cabinStudy') or path.parent.parent.name in ('sight','window','gauge'):
        assert data['trace'][:342]==base['trace'][:342] and len(data['trace'])==354
        if data.get('cabinStudy'):
          assert data['backend']=='WebGPU' and {v['label'] for v in data['rows']}=={'driver','steer'}
        elif path.parent.parent.name == 'window' and car == 'rr_targa':
          assert data['trace']==read(root/'window/lift/shots.json.gz')['trace']
        else:
          assert data['trace']==read(best[0].parent/'shots.json.gz')['trace']
      else:
        assert data['trace'] == base['trace'] and data['shifts'] == base['shifts'], path
    for image in path.parent.glob('*.jpg'):
      assert sha(image) == data['photos'][image.stem], image
  routes = [('gpu', '', 'WebGPU'), ('gl', '-gl', 'WebGPU→WebGL2')]
  for route,suffix,backend in routes[:1] if standard else routes:
    for mode in ('live', 'legacy'):
      record = read(root / 'final' / (mode + suffix) / 'shots.json.gz')
      assert record['backend'] == backend and len(record['trace']) == 376
      rows = {row['label']: row for row in record['rows']}
      for key, row in rows.items():
        assert row['body'] == (mode == 'live' or car=='fr_coupe')
        if car=='fr_coupe' and mode=='legacy':
          assert record['source']==sha(Path('public/av/pilot/coupe.glb'))
        if car=='fr_coupe' and mode=='live' and row['inside']:
          assert abs(row['pointer']-(3.92-4.7*max(0,min(1,row['demand']))))<1e-6
        if row['tick']:
          assert row['grounded'] == 4
        else:
          assert all(abs(w[1] - s['radius']) < 0.001 for w, s in zip(row['wheels'], contract['wheels']))
        if mode == 'live':
          if car in ('nsx','ae86'):
            angle = (0.586 if car=='ae86' else 0.47) if key in ('stop', 'hood', 'cockpit', 'steer') else 0
            assert row['lift'] == [angle, angle], (route, key, row['lift'])
          for wheel in row['wheels']:
            assert abs(wheel[4] - wheel[5]) < 1e-6 and abs(wheel[6]) < 0.001
          if car in ('idr','one','evo'):assert row['drag']==-row['targetDrag']
          if car=='gt3':
            assert -.52<=row['flap']<=0
            if key in ('road','stop'):
              assert (row['flap']<0)==row['brake']
          if row['inside']:
            if car in ('gt2','gt3','idr','one','evo'):
              assert abs(row['dialRpm']-row['rpm'])<=.5
            assert row['modelSeat'] and abs(row['wheelTurn'] - row['expectTurn']) < 1e-7
            assert abs(row['dialSpeed'] - row['speed']) <= 1 and abs(row['seat'] - fit['seat']) < 0.001
      assert not rows['road']['brake'] and rows['stop']['brake'] and not rows['hood']['inside']
    test = read(root / 'wheels' / (route + '.json.gz'))
    assert test['backend'] == backend and test['requests'] == (2 if standard else 3)
    assert test['trace'] == base['trace'][:364]
    assert not test['fallback']['body'] and not test['drive']['modelSeat']
    assert test['recover']['tick'] == test['drive']['tick'] == 342 and test['recover']['modelSeat']
    if car=='ae86':
      assert test['again']['lift']==[.586,.586] and test['next']['lift']==[None,None]
    if car == 'nsx':
      assert test['again']['lift'] == [0.47, 0.47] and test['next']['lift'] == [None, None]
      loads = read(root / 'load' / (route + '.json'))
      assert loads['backend'] == backend and len(loads['results']) == 11 and len(loads['faults']) == 28
      assert len(loads['lifetime']) >= 2 and all(x == loads['lifetime'][0] for x in loads['lifetime'])
    if not standard:assert test['again']['id'] == car and test['next']['id'] == 'fr_coupe'
  contact = read(root / 'wheels/slopes.json')
  current = [x for x in contact if x['mode'] == 'local']
  assert len(current) == (1 if standard else 3) and all(r['patches'] == 4 and max(map(abs, r['miss'])) < 0.001 for r in current)
  frames = {sha(path) for path in root.rglob('*.jpg')} if (standard or car in ('evo6','ae86','gt2','gt3')) else set()
  for path in root.glob('*/*.json'):
    if path.stem in ('comparison', 'comparison-gl', 'reserve', 'correction', 'validation'):
      for row in read(path):
        if (standard or car in ('evo6','ae86','gt2','gt3')) and path.parent.name != 'menu':
          assert set(row['hashes']) <= frames, (path, row)
        assert sorted(row['xy']) == [0, 1] and row['xy'][::-1] == row['yx'] and len(set(row['hashes'])) == 2
  blind = root / 'blind'
  assert not read(blind / 'verdict.json')['development']
  src = read(blind / 'private/cases.json.gz')
  assert (
    not src['dev']
    and src['id'] == car
    and src['model']['shell'] == study
    and len(src['cases']) == 10
  )
  shown = read(blind / 'show.json')
  assert all(3000 <= time < 3300 for _, time in shown)
  assert sorted(h for h, _ in shown) == sorted(
    x['sha256'] for x in read(blind / 'private/register.json')['register'].values()
  )
  seen = {
    v['sha256'] for f in root.glob('*/blind/private/register.json') for v in read(f)['register'].values()
  }
  assert seen.issubset(read(blind / 'private/exclusions.json'))
  verify(blind,replay=not standard)
  print(
    'Verified',
    car,
    len(entries),
    'files, standard WebGPU and stored blind ballot.' if standard else 'files, 60 wheel poses, 12 road contacts, both Chrome paths and stored blind ballot.',
  )


if __name__ == '__main__':
  if sys.argv[1] == '--mesh':
    if len(sys.argv) < 3:
      raise ValueError('missing GLB')
    for file in sys.argv[2:]:
      print(file, Model(Path(file), True).report)
    sys.exit(0)
  root = Path(sys.argv[1])
  if '--save' in sys.argv:
    save(root, Path(sys.argv[3]), *sys.argv[4:6])
  check(root)
