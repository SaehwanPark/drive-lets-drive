"""Reopen prior ballots, always scoring the WAVs before joining the original key."""

import sys, json
from pathlib import Path
import lock
from protocol import canonical, digest


def replay(root):
  records = {}
  folders = ['68c/take1', '69a/audio/ear', '69b/audio/ear']
  if '--throats' in sys.argv:
    folders.append('69c/audio/ear')
  for p in folders:
    folder = Path('docs/data/av') / p
    receipt = json.loads((folder / 'receipts.json').read_bytes())['register']
    answers = lock.judge(folder, receipt)
    labels = json.loads((folder / 'private/register.json').read_bytes())['register']
    for file, entry in labels.items():
      answer = answers[file]
      records[p + '/' + file] = dict(
        sha=entry['sha256'],
        id=entry['spec'],
        case=entry['case'],
        kind=file.split('/')[0],
        choice=answer['choice'],
        nearest=answer['nearest'],
      )
  summary = {}
  for id in sorted({v['id'] for v in records.values()}):
    for channel in ['sound', 'close']:
      entries = [x for x in records.values() if x['id'] == id and x['kind'] == channel]
      correct = sum(x['choice'] == id for x in entries)
      controls = [
        x for x in records.values() if x['kind'] == 'control' and (x['case'] < 10) == (channel == 'sound')
      ]
      # A pitch-only program can serve two sixes. Check each against the
      # worst matching single cohort, not a sum across unrelated pitch runs.
      pitch = max(
        sum(x['choice'] == id for k, x in records.items() if k.startswith(folder + '/') and x in controls)
        for folder in folders
      )
      assert len(entries) == (10 if channel == 'sound' else 4)
      summary[id + '-' + channel] = [correct, pitch]
  result = canonical(
    dict(rows=records, summary=summary, algorithm=lock.algorithm, physical=digest(canonical(lock.physical)))
  )
  print(root, summary, flush=True)
  if root.exists():
    assert root.read_bytes() == result
  else:
    root.write_bytes(result)


if __name__ == '__main__':
  replay(Path(sys.argv[1]))
