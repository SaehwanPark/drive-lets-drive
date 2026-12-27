"""Phase 70. Join the five completed ballots and check isolation across saves."""

from pathlib import Path
import json

base = Path('docs/data/av')


def read(rel):
  return json.loads((base / rel).read_bytes())


def combine():
  fleet = {}
  keys = set()
  stamps = set()
  media = set()
  for car, root in [('gt2', '70a'), ('gt3', '70a'), ('idr', '70b'), ('one', '70c'), ('evo', '70d')]:
    folder = Path(root)
    split = root == '70a'
    visual = (folder / car if split else folder) / 'blind/verdict.json'
    audio = (folder / 'audio' / car if split else folder / 'audio') / 'ear/results.json'
    saved = (folder / 'wing' if split else folder) / 'retention.json'
    vv = read(visual)['result']['trials']
    ss = read(audio)['counts']
    races = read(saved)
    journeys = {}
    for r in races['results']:
      k = r['k']
      if ':legends:' + car + ':' not in k:
        continue
      track = k.split(':')[2]
      assert k not in keys and track not in journeys and r['stamp'] not in stamps
      keys.add(k)
      stamps.add(r['stamp'])
      for role in ['reference', 'personal']:
        assert r[role] not in media
        media.add(r[role])
      journeys[track] = k
    assert set(journeys) == {'gp', 'north', 'south'}
    main = [(view, answer) for channel, view, target, answer in vv if channel == 'visual' and target == car]
    hunt = [v for v in main if v[0].startswith(('day', 'night'))]

    def count(items):
      return [sum(answer == car for _, answer in items), len(items)]

    fleet[car] = dict(
      sources=[str(p) for p in [visual, audio, saved]],
      visual=count(main),
      chase=count(hunt),
      sound=ss[car + '-sound'],
      close=ss[car + '-close'],
      baseline=races['baseline'],
      keys=journeys,
    )
  return dict(
    preview=read('70d/model.json')['preview'],
    keys=len(keys),
    stamps=len(stamps),
    ghosts=len(media),
    fleet=fleet,
  )


if __name__ == '__main__':
  report = combine()
  (base / '70d/field.json').write_text(json.dumps(report, indent=2) + '\n')
  print(report['keys'], report['stamps'], report['ghosts'])
  for k, v in report['fleet'].items():
    print(k, v['visual'], v['chase'], v['sound']['correct'], v['close']['correct'])
