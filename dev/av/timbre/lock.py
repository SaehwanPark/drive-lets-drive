from pathlib import Path
import json, sys, base64, subprocess, wave
import numpy as np

home = Path(__file__).resolve().parent
blind = home.parent / 'blind'
sys.path.insert(0, str(blind))
from protocol import (
  canonical,
  digest,
  seal,
  inspect,
  normalize,
  freeze,
  score,
  require,
  RANDOM,
  same_source,
)

physical = json.loads((home / 'standards.json').read_text())
key = json.loads((blind / 'key.json').read_text())
fixtures = json.loads((home / 'fixtures.json').read_text())
selected = [s[6:] for s in sys.argv if s.startswith('--car=')]
fleet = selected or ['r32', 'nsx']
require(len(fleet) == len(set(fleet)) and all(k in key for k in fleet), 'unknown vehicle')
lag = ['--lag'] if '--lag' in sys.argv else []
script = 'manifold.py' if selected else 'search.py'
source_bytes = (home / 'search.py').read_bytes()
if selected:
  for model, spec in physical.items():
    layout = 'separate' if spec[2] in ('flat', 'vee') or spec[4] == 'parallel' else 'common'
    spec.append({'gc8': 'unequal', 'awd_rally': 'equal'}.get(model, layout))
  source_bytes += (home / script).read_bytes() + canonical(lag)
boost=next((k for k in ['--ports','--boost'] if k in sys.argv),None)
valves=next((k for k in ['--valves','--energy'] if k in sys.argv),None)
rotor=next((k for k in ['--bank','--voice','--space','--plenum','--rotors','--duct','--orbit','--relief'] if k in sys.argv),None)
retained=next((s.split('=',1)[1] for s in sys.argv if s.startswith('--keep-sound=')),None)
keep_close=next((s.split('=',1)[1] for s in sys.argv if s.startswith('--keep-close=')),None)
if keep_close: require(not retained and len(selected)==1 and keep_close.isalnum(),'one retained group')
throttle=next((k for k in ['--flow','--throttle'] if k in sys.argv),None)
header=next((k for k in ['--slope','--headers'] if k in sys.argv),None)
road = bool(valves or boost or rotor or retained or header or throttle) or '--velocity' in sys.argv or '--breath' in sys.argv
if not road and selected in (['evo6'], ['ae86'], ['ff_compact'], ['ff_exec']):
  physical['evo6'][-1] = 'divided'
  script = 'divided.py'
  source_bytes += (home / script).read_bytes()
if not road and selected in (['ae86'], ['ff_compact'], ['ff_exec']):
  gear = {'ff_compact': 'lift', 'ff_exec': 'phase', 'ae86': 'fixed'}
  for model, spec in physical.items():
    spec.append(gear.get(model, 'other'))
  script = 'induction.py'
  source_bytes += (home / script).read_bytes()
  if '--compound' in sys.argv:
    script = 'stages.py'
    source_bytes += (home / script).read_bytes()
if '--throats' in sys.argv or road:
  require(road or selected in (['gt2'], ['gt3']), 'unexpected comparison')
  physical['evo6'][-1] = 'divided'
  gear = {'ff_compact': 'lift', 'ff_exec': 'phase', 'ae86': 'fixed'}
  for model, spec in physical.items():
    spec.extend([gear.get(model, 'other'), 'individual' if model == 'gt3' else 'shared'])
  for script in ['divided.py', 'induction.py', 'stages.py', 'throats.py']:
    source_bytes += (home / script).read_bytes()
  if '--cadence' in sys.argv or road:
    script = 'cadence.py'
    source_bytes += (home / script).read_bytes()
  if road:
    script='road.py'
    lag=['--breath'] if '--breath' in sys.argv else []
    source_bytes+=(home/script).read_bytes()+canonical(lag)
    if valves:
      script='valves.py'
      lag=[valves]
      source_bytes+=(home/'flow.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
    if boost:
      script='boost.py'
      lag=[boost]
      source_bytes+=(home/'flow.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
    if rotor:
      script='rotors.py'
      lag=[rotor]
      source_bytes+=(home/'flow.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
    if header or throttle:
      require(not (valves or boost or rotor or retained),'one estimator')
      script='headers.py'
      lag=[throttle or header]
      source_bytes+=(home/'flow.py').read_bytes()+(home/'rotors.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
      if throttle:
        script='throttle.py'
        source_bytes+=(home/script).read_bytes()
    if retained:
      require(len(selected)==1 and not (rotor or boost or valves) and Path(retained).name==retained,'matched supplement')
      script='close.py'
      lag=['--groups'] if '--groups' in sys.argv else []
      source_bytes+=(home/'flow.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
if '--dual' in sys.argv:
  require(selected in (['one'], ['evo']),'hybrid order test')
  for model,spec in physical.items():
    spec.extend({'one':[18,.348,2],'evo':[14.8,.355,4]}.get(model,[0,0,0]))
  script='dual.py'
  source_bytes+=(home/script).read_bytes()
if '--isolate' in sys.argv:
  require('--dual' in sys.argv, 'missing roller parameters')
  physical['evo6'][6] = 'divided'
  script = 'drive.py'
  lag = ['--octave'] if '--octave' in sys.argv else []
  source_bytes += (home/'divided.py').read_bytes() + (home/script).read_bytes() + canonical(lag)
if selected == ['idr']:
  fixtures=json.loads((home.parent/'electric/sweeps.json').read_bytes())
  script='armature.py'
  lag=['--floor']
  source_bytes=(home/'search.py').read_bytes()+(home/script).read_bytes()+canonical(lag)
algorithm = digest(source_bytes)
require(set(key) == set(physical) and len(key) == 18, 'wrong fleet')


def source(root, denied):
  stats = {}
  media = []
  seen = set()
  for p in denied:
    records = json.loads((p / 'private/register.json').read_text())
    seen.update(t['sha256'] for t in records['register'].values())
  prior = []
  for k in range(10 if retained else 0,10 if keep_close else len(fixtures)):
    for car in [*fleet, 'pitch']:
      path = root / (car + '-' + str(k) + '.pcm')
      src = np.fromfile(path, '<f4').astype(float).reshape(-1, 2)
      require(np.max(abs(src)) < 1, 'clipped raw')
      wav, meter = normalize(src)
      require(digest(wav) not in seen, 'seen media')
      seen.add(digest(wav))
      # A changed container or a scalar gain does not make a new take.
      require(not any(same_source(x, src[::40]) for x in prior), 'repeated pulse')
      prior.append(src[::40].copy())
      stats[digest(wav)] = dict(raw=digest(path.read_bytes()), **meter)
      # Pitch is a single matched reference generated once per program from
      # the first fixture. It is scored against every label in summarize().
      media.append(
        (
          'control' if car == 'pitch' else 'sound' if k < 10 else 'close',
          fleet[0] if car == 'pitch' else car,
          k,
          'wav',
          wav,
        )
      )
  root.mkdir(exist_ok=True)
  receipt = seal(root, key, media)
  (root / 'levels.json').write_bytes(canonical(stats))
  return receipt


def judge(root, receipt):
  entries = list(inspect(root, receipt)['register'])
  RANDOM.shuffle(entries)
  labels = list(key)
  RANDOM.shuffle(labels)
  raw = {}
  for f in entries:
    with wave.open(str(root / 'questions' / f)) as w:
      require(
        (w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth()) == (144000, 2, 48000, 2),
        'pcm',
      )
      raw[f] = base64.b64encode(w.readframes(144000)).decode()

  def one_pass(order, names):
    payload = canonical([[raw[f] for f in order], fixtures, [physical[name] for name in names]])
    result = json.loads(
      subprocess.check_output([sys.executable, '-I', '-B', str(home / script), *lag], input=payload)
    )
    return {
      f: dict(
        choice=names[answer] if answer is not None else '?',
        nearest=[[loss, names[n]] for loss, n in rivals],
        metrics=m,
      )
      for f, (answer, rivals, m) in zip(order, result, strict=True)
    }

  first = one_pass(entries, labels)
  back = one_pass(entries[::-1], labels[::-1])
  require(all(first[f]['choice'] == back[f]['choice'] for f in entries), 'order reversal')
  return first


def summarize(result):
  data = {}
  for channel in ['sound', 'close']:
    for id in fleet:
      rows = [r for r in result['trials'] if r[0] == channel and r[2] == id]
      n = sum(r[3] == id for r in rows)
      baseline = sum(
        r[3] == id and (r[1] < 10) == (channel == 'sound') for r in result['trials'] if r[0] == 'control'
      )
      data[id + '-' + channel] = dict(
        correct=n,
        items=len(rows),
        pitch=baseline,
        miss=[[r[1], r[3]] for r in rows if r[3] != id],
        passGate=n >= (8 if channel == 'sound' else 3)
        and n > baseline
        and all(r[3] in ('idr','?') if id == 'idr' else r[3] != 'idr' for r in rows),
      )
  return data


def combine(root, result):
  # Replace only a failed panel. Preserve the entire passed set and its
  # pitch controls, including every miss, without playing it again.
  previous=root.parent/(retained or keep_close)
  receipt=json.loads((previous/'receipts.json').read_bytes())
  first,free=score(previous,receipt['register'],receipt['locked'])
  spec=fleet[0]
  require(not free and first['rows']==result['rows'] and first['columns']==result['columns'],'fleet drift')
  require(receipt['physical']==digest(canonical(physical)) and receipt['fixtures']==digest(canonical(fixtures)),'source drift')
  data=summarize(first)
  held,fresh=('close','sound') if keep_close else ('sound','close')
  require(data[spec+'-'+held]['passGate'] and not data[spec+'-'+fresh]['passGate'],'retained panel')
  sections={'sound':range(10),'close':range(10,14)}
  old=[t for t in first['trials'] if t[1] in sections[held]]
  for name,group in [(held,old),(fresh,result['trials'])]:
    require(sorted((t[0],t[1],t[2]) for t in group)==sorted((c,k,spec) for c in (name,'control') for k in sections[name]),name+' set')
  result['matrix'][held]=first['matrix'][held]
  for tag,k,car,pick in old:
    if tag=='control':
      result['matrix'][tag][result['rows'].index(car)][result['columns'].index(pick)]+=1
  result['trials']=sorted(result['trials']+old)
  result['matched' if keep_close else 'primary']=dict(path=keep_close or retained,register=receipt['register'],locked=receipt['locked'])

def run(root, denied):
  if retained or keep_close:denied.append(root.parent/(retained or keep_close))
  if not (root / 'receipts.json').exists():
    receipt = source(root, denied)
    report = judge(root, receipt)
    lock = freeze(root, receipt, {f: dict(choice=a['choice'], free=None) for f, a in report.items()})
    receipts = dict(
      register=receipt,
      locked=lock,
      algorithm=algorithm,
      physical=digest(canonical(physical)),
      fixtures=digest(canonical(fixtures)),
      diagnostic=digest(canonical(report)),
    )
    (root / 'receipts.json').write_bytes(canonical(receipts))
    (root / 'diagnostic.json').write_bytes(canonical(report))
  else:
    receipts = json.loads((root / 'receipts.json').read_text())
    receipt, lock = receipts['register'], receipts['locked']
    require(
      algorithm == receipts['algorithm']
      and digest(canonical(physical)) == receipts['physical']
      and digest(canonical(fixtures)) == receipts['fixtures'],
      'different calibration',
    )
    report = judge(root, receipt)
    require(digest(canonical(report)) == receipts['diagnostic'], 'replay drift')
  result, free = score(root, receipt, lock)
  if retained or keep_close:combine(root,result)
  require(not free and len(result['trials']) == len(fixtures) * (len(fleet) + 1), 'answers')
  data = summarize(result)
  print(json.dumps(data))
  final = canonical(dict(counts=data, matrix=result, free=None))
  if (root / 'results.json').exists():
    require((root / 'results.json').read_bytes() == final, 'score drift')
  else:
    (root / 'results.json').write_bytes(final)
  require(all(x['passGate'] for x in data.values()), 'S below threshold')


if __name__ == '__main__':
  run(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:] if not p.startswith('--')])
