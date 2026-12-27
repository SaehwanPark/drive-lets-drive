"""Publish previously locked answers and local media without re-running recognition."""
from pathlib import Path
from functools import lru_cache
import gzip
import hashlib
import json
import sys


base = Path('docs/data/av')
protocol = Path('dev/av/blind/key.json')
views = ('front', 'back', 'day', 'night', 'side')
# Published order, not test presentation order. The pair at i always uses the
# i-th sound and (views[i//2], i%2) still, even when the two answers disagree.
groups = {
  '68c': ('r32', 'nsx'),
  '69a': ('gc8',), '69b': ('evo6',), '69c': ('ae86',),
  '70a': ('gt2', 'gt3'), '70b': ('idr',), '70c': ('one',), '70d': ('evo',),
  '71a': ('ff_compact', 'rr_classic'), '71b': ('ff_exec', 'awd_hatch'),
  '71c': ('fr_coupe', 'fr_grand'), '71d': ('awd_rally', 'rr_targa'),
}
index = {model: phase for phase, group in groups.items() for model in group}


def need(valid, *why):
  if not valid:
    raise ValueError(' '.join(map(str, why)))


@lru_cache(None)
def read(path):
  data = path.read_bytes()
  return json.loads(gzip.decompress(data) if path.suffix == '.gz' else data)


def digest(path):
  return hashlib.sha256(path.read_bytes()).hexdigest()


def source(path):
  return path.relative_to(base).as_posix()


def locations(car):
  phase = index[car]
  path = base / phase
  if phase == '68c':
    return path / 'v1' / car / 'blind', path / 'take1'
  child = car if len(groups[phase]) == 2 else ''
  return path / child / 'blind', path / 'audio' / child / 'ear'


def paired(sight, sound):
  if '?' in (sight, sound):
    return '?'
  return sight if sight == sound else '!'


def load_ballot(path, register_hash, lock):
  register = path / 'private/register.json'
  ballot = path / 'private/locked.json'
  need(digest(register) == register_hash and digest(ballot) == lock, 'archive mismatch', path)
  table, answers = read(register), read(ballot)
  need(answers['receipt'] == register_hash and set(table['key']) == set(index),
       'ballot issued for different candidates', path)
  return table['register'], answers['answers']


def collect(car, path, visual):
  book = path / ('verdict.json' if visual else 'results.json')
  raw = read(book)
  if visual:
    need(not raw['development'], 'development media', car)
    verdict, normal = raw['result'], (raw['receipt'], raw['lock'])
  else:
    receipt = read(path / 'receipts.json')
    verdict, normal = raw['matrix'], (receipt['register'], receipt['locked'])
  channels = ('visual', 'silhouette', 'covered') if visual else ('sound', 'close', 'control')
  records = {}
  for name in channels:
    origins = [path]
    if not visual:
      # Some S sessions retain one passing group while resolving the other.
      group = ('primary', 'matched') if name == 'control' else (
        ('primary',) if name == 'sound' else ('matched',)
      )
      for field in group:
        if field in verdict:
          kept = verdict[field]
          held = path.parent / kept['path']
          need(held.parent == path.parent and held.name.isalnum(), 'bad origin', held)
          origins = [held] if name != 'control' else origins + [held]
    actual = {}
    for origin in origins:
      if origin == path:
        table, answers = load_ballot(origin, *normal)
      else:
        link = verdict['matched' if 'matched' in verdict else 'primary']
        table, answers = load_ballot(origin, link['register'], link['locked'])
      for entry, meta in table.items():
        if (name != 'control' and meta['spec'] != car) or entry.split('/')[0] != name:
          continue
        sample = origin / 'questions' / entry
        slot = meta['case']
        # Each program has one pitch-only control for all cars. A carried
        # section owns only its own slots, even if more were recorded then.
        carried = ('primary' if slot < 10 else 'matched') if name == 'control' else ''
        if name == 'control' and ((carried in verdict) != (origin != path)):
          continue
        label = answers[entry]['choice']
        need(slot not in actual and label in (*index, '?'), 'duplicate or unknown', car, name, slot)
        need(digest(sample) == meta['sha256'], 'unlinked media', sample)
        actual[slot] = dict(path=source(sample), sha256=meta['sha256'], answer=label)
    trials = [(slot, label) for chan, slot, model, label in verdict['trials']
              if chan == name and (name == 'control' or model == car)]
    need(sorted(trials) == sorted((i, row['answer']) for i, row in actual.items()),
         'published choices differ', car, name, len(trials), len(actual))
    records[name] = actual
  return records, dict(path=source(book), sha256=digest(book))


def choices(items):
  return [item['answer'] for item in items]


def ordered(samples, slots):
  need(set(samples) == set(slots), 'unexpected conditions', list(samples))
  return [samples[i] for i in slots]


def record(row):
  car = row['id']
  visual, audio = locations(car)
  shape, vbook = collect(car, visual, True)
  timbre, sbook = collect(car, audio, False)
  v = ordered(shape['visual'], [view + str(side) for view in views for side in range(2)])
  s = ordered(timbre['sound'], range(10))
  close = ordered(timbre['close'], range(10, 14))
  control = ordered(timbre['control'], range(14))
  seen, heard, matched = choices(v), choices(s), choices(close)
  # Do not consult the target model in paired().
  joint = [paired(a, b) for a, b in zip(seen, heard)]
  hits = [seen[i:i+2].count(car) for i in range(0, 10, 2)]
  chase = hits[2] + hits[3]
  errors = sum(a != '?' and ((a == 'idr') != (car == 'idr')) for a in heard + matched)
  # Per-car status from the issued rubric. No fleet-wide score.
  count = read(audio / 'results.json')['counts']
  for group, values, pitch in [('sound', heard, control[:10]), ('close', matched, control[10:])]:
    group_count = count[car + '-' + group]
    need(group_count['correct'] == values.count(car) and
         group_count['pitch'] == choices(pitch).count(car), 'answer linkage', car, group)
  v_ok = sum(hits) >= 8 and chase >= 3 and min(hits[0], hits[1], hits[4]) >= 1
  s_ok = heard.count(car) >= 8 and matched.count(car) >= 3 and not errors
  shell = Path('public/av/cars') / (car + '.glb')
  need(digest(shell) == row['shell'], 'changed vehicle shell', shell)
  return dict(id=car, label=row['label'], target=read(protocol)[car][1],
              phase=index[car], shell=row['shell'], origins=[vbook, sbook],
              samples=dict(visual=v, sound=s, close=close, control=control,
                           silhouette=ordered(shape['silhouette'], ['side0','side1']),
                           covered=ordered(shape['covered'], ['side0','side1'])),
              paired=joint, chase=chase, errors=errors, V=v_ok, S=s_ok)


def matrices(cars):
  columns = [row['id'] for row in cars] + ['?', '!']
  matrix = {}
  for channel in ['visual', 'sound', 'close', 'paired', 'covered', 'silhouette']:
    rows = []
    for row in cars:
      result = row['paired'] if channel == 'paired' else choices(row['samples'][channel])
      rows.append([result.count(car) for car in columns])
    matrix[channel] = rows
  return dict(rows=columns[:-2], columns=columns, values=matrix)


def publish(folder):
  roster = read(base / '75a/identity.json')
  need(len(roster) == len(index) == 18 and {c['id'] for c in roster} == set(index), 'roster')
  cars = [record(car) for car in roster]
  sheet = dict(source='75a/identity.json', roster=digest(base / '75a/identity.json'),
               free=None, cars=cars, matrix=matrices(cars))
  folder.mkdir(exist_ok=True, parents=True)
  for row in cars:
    car = row['id']
    summary = [choices(row['samples'][ch]).count(car) for ch in ('visual', 'sound', 'close')]
    print(car, *summary, row['paired'].count(car), 'pass' if row['V'] and row['S'] else 'REVIEW')
  (folder/'verdicts.json').write_text(json.dumps(sheet, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
  publish(Path(sys.argv[1]))
