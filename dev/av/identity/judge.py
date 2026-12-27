"""Seal the pixels, get anonymous responses from a separate process, then open the ledger."""

from base64 import b64encode
from io import BytesIO
from pathlib import Path
import gzip
import json
from secrets import SystemRandom
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
BLIND = HERE.parent / 'blind'
sys.path.insert(0, str(BLIND))
from protocol import digest, require, seal, inspect, freeze, score, canonical

RNG = SystemRandom()
RELIEF = ('scoop','cells')
DECK=('louver','arc')
QUARTER=('spanfit','ends')
STANCE=('axles','silhouette')
TOP=STANCE+('skylight','footprint','railspan','header')
FAST=TOP+('contour','transom','bevel','flare','pedestal','sill')
APERTURE=('bulbs','bridge')+FAST
OUTLINE=('datum','housing')+APERTURE
ROAD=('scale','roof','mounts','belt')+DECK+QUARTER+OUTLINE
FENCES=('fences','crowns')+ROAD
PROJECTION = ('foreshorten', 'spanwise')+FENCES
AERO = ('apex','daylight') + PROJECTION + RELIEF
REAR = ('absence', 'contrast') + AERO
FOUR = ('ellipse', 'angles') + REAR
CALIBRATIONS = ('stand', 'bead', 'span', 'tilt') + FOUR


def center_table(method):
  return (HERE / ('stop.json' if method in FOUR else 'center.json')).read_bytes()


def encode(p):
  buf = BytesIO()
  Image.fromarray(p).save(buf, format='PNG')
  return buf.getvalue()


def plates(src, label, cases):
  samples = []
  cut = {}
  for case in cases:
    tag = case['tag']
    photo = Image.open(src / (tag + '-image.png')).convert('L')
    mask = np.asarray(Image.open(src / (tag + '-mask.png')).convert('RGB'))
    road = tag.startswith(('day', 'night'))
    if road:
      require(
        case['status']['brake']
        and case['status']['grounded'] == 4
        and case['status']['speed'] > 20
        and not case['status']['inside'],
        'not driving',
      )
      fg = mask[:, :, 2] > 128
    else:
      fg = mask[:, :, 0] < 190
    grey = np.minimum(np.asarray(photo), 254)
    target = np.where(fg, grey, 255).astype('uint8')

    def append(channel, condition, flat, visible=None):
      image = encode(flat if visible is None else visible)
      samples.append((channel, label, condition, 'png', image))
      cut[digest(image)] = encode(flat)

    append('visual', tag, target, grey if road else None)
    if tag.startswith('side'):
      # No edge connected to the rear cluster is visible. Cover both
      # ends symmetrically to avoid a cue about the direction of travel.
      y, x = np.where(fg)
      mid = (int(x.min()) + int(x.max())) / 2
      border = (x.max() - x.min()) * 0.389
      covered = target.copy()
      covered[fg & (np.abs(np.arange(fg.shape[1]) - mid) > border)] = 117
      append('covered', tag, covered)
      append('silhouette', tag, np.where(fg, 7, 255).astype('uint8'))
  return samples, cut


def method(spacing, line=False, horizon=False, calibrated=None):
  detector = (HERE / 'search.py').read_bytes() + (HERE / 'lenses.py').read_bytes()
  references = (BLIND / 'standards.json').read_bytes() + (HERE / 'shapes.json').read_bytes()
  if spacing:
    detector += (HERE / 'perspective.py').read_bytes() + b'spacing'
    references += center_table(calibrated)
  if line:
    detector += (HERE / 'photometry.py').read_bytes() + b'horizontal'
  if horizon:
    detector += (HERE / 'spacing.py').read_bytes() + b'horizon'
  if calibrated:
    require(horizon and calibrated in CALIBRATIONS, 'calibration protocol')
    detector += (HERE / 'stand.py').read_bytes() + calibrated.encode()
    if calibrated in ('span', 'tilt') + FOUR:
      detector += (HERE / 'parallax.py').read_bytes()
    if calibrated in FOUR:
      detector += (HERE / 'intersection.py').read_bytes()
    if calibrated in REAR:
      detector += (HERE / 'exposure.py').read_bytes()
    if calibrated in AERO:
      detector += (HERE / 'aero.py').read_bytes()
      if calibrated in PROJECTION + RELIEF:
        detector += (HERE / 'projection.py').read_bytes()
      if calibrated in FENCES:
        detector+=(HERE/'fence.py').read_bytes()
      references += (HERE / 'foils.json').read_bytes()
      if calibrated in RELIEF+FENCES:
        detector += (HERE / 'relief.py').read_bytes()
        references += (HERE / 'intakes.json').read_bytes()
    if calibrated in ROAD:
      detector+=(HERE/'body.py').read_bytes()
      if calibrated in OUTLINE:
        detector+=(HERE/'outline.py').read_bytes()
        if calibrated in APERTURE:
          detector+=(HERE/'aperture.py').read_bytes()
          references+=(HERE/'details.json').read_bytes()
          if calibrated in FAST:detector+=(HERE/'fast.py').read_bytes()
          if calibrated in TOP:detector+=(HERE/'top.py').read_bytes()
          if calibrated in STANCE:detector+=(HERE/'stance.py').read_bytes()
      if calibrated in QUARTER:
        detector+=(HERE/'quarter.py').read_bytes()
      if calibrated in DECK:
        detector+=(HERE/'deck.py').read_bytes()
      references+=(HERE/'form.json').read_bytes()
  return dict(algorithm=digest(detector), standard=digest(references))


def decide(images, spacing=False, line=False, horizon=False, calibrated=None):
  sizes = json.loads((BLIND / 'standards.json').read_bytes())
  shapes = json.loads((HERE / 'shapes.json').read_bytes())
  require(shapes.keys() == sizes.keys() and len(sizes) == 18, 'standards')
  ids = list(shapes)
  RNG.shuffle(ids)
  refs = [sizes[i] + shapes[i] for i in ids]
  program = [str(HERE / 'search.py')]
  if spacing:
    aux = json.loads(center_table(calibrated))
    require(aux.keys() == shapes.keys(), 'incomplete lighting profiles')
    refs = [r + [aux[key]] for r, key in zip(refs, ids)]
    program = [str(HERE / 'perspective.py'), 'spacing']
  if line:
    require(spacing, 'missing spacing reference')
    program = [str(HERE / 'photometry.py'), 'horizontal']
  if horizon:
    require(line, 'missing paired lamp search')
    program = [str(HERE / 'spacing.py'), 'horizon']
  if calibrated:
    require(horizon and calibrated in CALIBRATIONS, 'calibration')
    observer = 'parallax.py' if calibrated in ('span', 'tilt') else 'stand.py'
    script = 'exposure.py' if calibrated in REAR else 'intersection.py' if calibrated in FOUR else observer
    if calibrated in AERO:
      wings = json.loads((HERE / 'foils.json').read_bytes())
      require(wings.keys() == sizes.keys(), 'wing reference')
      refs = [row+[wings[key]] for row,key in zip(refs,ids)]
      script='projection.py' if calibrated in PROJECTION else 'aero.py'
    if calibrated in FENCES:
      script='fence.py'
    if calibrated in RELIEF+FENCES:
      duct=json.loads((HERE / 'intakes.json').read_bytes())
      require(duct.keys()==sizes.keys(),'roof intake catalogue')
      refs=[row+[duct[key]] for row,key in zip(refs,ids)]
      if calibrated in RELIEF:script='relief.py'
    if calibrated in ROAD:
      shapes=json.loads((HERE/'form.json').read_bytes())
      require(shapes.keys()==sizes.keys(),'body styles')
      refs=[row+[shapes[key]] for row,key in zip(refs,ids)]
      script='outline.py' if calibrated in OUTLINE else 'quarter.py' if calibrated in QUARTER else 'deck.py' if calibrated in DECK else 'body.py'
      if calibrated in APERTURE:
        details=json.loads((HERE/'details.json').read_bytes())
        require(details.keys()==sizes.keys(),'rear details')
        refs=[row+[details[key]] for row,key in zip(refs,ids)]
        script='fast.py' if calibrated in FAST else 'aperture.py'
        if calibrated in TOP:script='top.py'
        if calibrated in STANCE:script='stance.py'
    program = [str(HERE / script), calibrated]
  source = list(images)
  RNG.shuffle(source)

  def run(pairs, names):
    with TemporaryDirectory() as blank:
      data = json.dumps([pairs, [b64encode(images[f]).decode('ascii') for f in names]])
      result = subprocess.check_output([sys.executable, '-I', *program], input=data.encode(), cwd=blank)
      answers = json.loads(result)
      require(len(answers) == len(names), 'missing answer')
      return dict(zip(names, answers))

  forward = run(refs, source)
  backward = run(refs[::-1], source[::-1])
  detail = {}
  for file, a in forward.items():
    first = a['index']
    second = backward[file]['index']
    code = ids[first] if first is not None else '?'
    require(code == (ids[::-1][second] if second is not None else '?'), 'order effect')
    detail[file] = dict(
      choice=code,
      features=a['features'],
      ranking=[[round(loss, 5), ids[i], metrics] for loss, i, metrics in a['rank']],
    )
  return detail


def verify(root, *, replay=True):
  report = json.loads((root / 'verdict.json').read_bytes())
  receipt, lock = report['receipt'], report['lock']
  table = inspect(root, receipt)
  require(table['key'] == json.loads((BLIND / 'key.json').read_bytes()), 'aliases')
  register = table['register']
  omitted = json.loads((root / 'private/exclusions.json').read_bytes())
  require(not set(omitted).intersection(v['sha256'] for v in register.values()), 'reused view')
  require(len(register) == 14 and report['seconds'] == 3, 'sample count')
  spacing = report.get('spacing', False)
  require(type(spacing) is bool, 'method flag')
  line = report.get('line', False)
  require(type(line) is bool, 'exposure method flag')
  horizon = report.get('horizon', False)
  require(type(horizon) is bool, 'recheck flag')
  calibrated = report.get('calibrated')
  for name, d in method(spacing, line, horizon, calibrated).items():
    require(report[name] == d, 'different ' + name)
  ghosts = []
  for file, entry in register.items():
    full = (root / 'questions' / file).read_bytes()
    obj = Image.open(BytesIO(full))
    require(obj.mode == 'L' and not obj.info and obj.size in ((1200, 600), (1440, 900)), 'not grayscale')
    masked = root / 'private' / Path(file).name
    if obj.width == 1440:
      grey = np.asarray(obj)
      cut = np.asarray(Image.open(masked))
      require((np.where(cut == 255, 255, grey) == cut).all(), 'changed vehicle pixels')
      ghosts.append(str(masked.name))
  require(len(ghosts) == 4, 'chase count')
  images = {
    f: (root / 'private' / Path(f).name).read_bytes()
    if Path(f).name in ghosts
    else (root / 'questions' / f).read_bytes()
    for f in register
  }
  old = json.loads(gzip.decompress((root / 'ratings.json.gz').read_bytes()))
  results = old
  if replay:
    results=decide(images,spacing,line,horizon,calibrated)
    require(results==old,'changed ranking or order')
  answers = json.loads((root / 'private/locked.json').read_bytes())['answers']
  require(answers == {f: dict(choice=x['choice'], free=None) for f, x in results.items()}, 'ballot')
  totals, free = score(root, receipt, lock)
  require(not free and totals == report['result'], 'incorrect summary')
  report_rows(totals, register, results, report['development'])
  return totals


def report_rows(totals, register, results, dev):
  counts = {}
  for f, r in sorted(register.items(), key=lambda i: (Path(i[0]).parent.name, i[1]['case'])):
    answer = results[f]
    name = Path(f).parent.name
    unit = r['case'][:-1] if name == 'visual' else name
    matches = answer['choice'] == r['spec']
    counts[unit] = counts.get(unit, 0) + int(matches)
    print(
      name[0], r['case'], answer['choice'], [(code, round(d, 2)) for d, code, _ in answer['ranking'][:2]]
    )
  count = sum(counts[k] for k in ('front', 'back', 'side', 'day', 'night'))
  chase = counts['day'] + counts['night']
  print(count, '/10', chase, '/4', counts)
  if all(row['spec'] in ('gt2','gt3') for row in register.values()):
    family = sum(results[f]['choice'] in ('gt2','gt3','rr_classic','rr_targa') for f in register if Path(f).parent.name=='visual')
    print('911',family,'/10, exact',count,'/10')
    if not dev:require(family>=8 and count>=7,'911 family or generation')
  if dev:
    return
  require(
    count >= 8
    and chase >= 3
    and all(counts[k] > 0 for k in ('front', 'back', 'side'))
    and counts['covered'] == 2,
    'visual gate failed',
  )


def main(folder):
  src = folder / 'capture'
  root = folder / 'blind'
  tape = json.loads(gzip.decompress((src / 'cases.json.gz').read_bytes()))
  key = json.loads((BLIND / 'key.json').read_bytes())
  samples, cut = plates(src, tape['id'], tape['cases'])
  # A new random token does not make a repeated view independent.
  excluded = set()
  for earlier in sys.argv[2:]:
    if earlier in ('--spacing', '--line', '--horizon') or earlier.removeprefix('--') in CALIBRATIONS:
      continue
    old = json.loads((Path(earlier) / 'private/register.json').read_bytes())
    excluded.update(item['sha256'] for item in old['register'].values())
  require(not excluded.intersection(cut), 'reused view from earlier set')
  receipt = seal(root, key, samples)
  (root / 'private/exclusions.json').write_bytes(canonical(sorted(excluded)))
  register = inspect(root, receipt)['register']
  images = {file: cut[entry['sha256']] for file, entry in register.items()}
  for f, image in images.items():
    if digest(image) != register[f]['sha256']:
      (root / 'private' / Path(f).name).write_bytes(image)
  calibrated = next((name for name in CALIBRATIONS if '--' + name in sys.argv), None)
  horizon = bool(calibrated) or '--horizon' in sys.argv
  line = horizon or '--line' in sys.argv
  spacing = line or '--spacing' in sys.argv
  result = decide(images, spacing, line, horizon, calibrated)
  lock = freeze(
    root, receipt, {f: dict(choice=answer['choice'], free=None) for f, answer in result.items()}
  )
  totals, free = score(root, receipt, lock)
  require(not free, 'no free answer model')
  verdict = dict(
    result=totals,
    receipt=receipt,
    lock=lock,
    development=tape['dev'],
    seconds=3,
    spacing=spacing,
    line=line,
    horizon=horizon,
    calibrated=calibrated,
    **method(spacing, line, horizon, calibrated),
  )
  (root / 'ratings.json.gz').write_bytes(gzip.compress(canonical(result), mtime=0))
  (root / 'verdict.json').write_bytes(canonical(verdict))
  (root / 'private/cases.json.gz').write_bytes((src / 'cases.json.gz').read_bytes())
  verify(root,replay=calibrated not in PROJECTION + RELIEF)


if __name__ == '__main__':
  if '--verify' in sys.argv:
    verify(Path(sys.argv[1]))
  else:
    main(Path(sys.argv[1]))
