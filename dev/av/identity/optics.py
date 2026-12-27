"""Compare calibration methods on the exact same frozen pictures.
These re-readings are controls only and never replace the original ballot."""

import sys, json, gzip, hashlib
from pathlib import Path
from judge import decide, method


def ballot(root, alg):
  files = json.loads((root / 'private/register.json').read_bytes())['register']
  images = {
    f: (
      (root / 'private' / Path(f).name)
      if (root / 'private' / Path(f).name).exists()
      else root / 'questions' / f
    ).read_bytes()
    for f in files
  }
  result = decide(images, True, True, True, alg)
  records = []
  for f, registration in files.items():
    item = result[f]
    row = dict(
      sha=hashlib.sha256(images[f]).hexdigest(),
      channel=Path(f).parent.name,
      case=registration['case'],
      answer=item['choice'],
      match=item['choice'] == registration['spec'],
      readings=item['features'],
      first=item['ranking'][:2],
    )
    records.append(row)
  records.sort(key=lambda x: (x['channel'], x['case']))
  return records


if __name__ == '__main__':
  output = Path(sys.argv[1])
  output.mkdir(exist_ok=True, parents=True)
  choices = {'aero': ('apex','daylight'),'exposure':('absence','contrast'),'projection': ('span', 'tilt'), 'contacts': ('ellipse', 'angles')}
  for alg in choices.get(output.name, ('stand', 'bead')):
    grades = [ballot(Path(p), alg) for p in sys.argv[2:]]
    print(
      alg,
      [
        [
          sum(x['match'] for x in case if x['channel'] == group)
          for group in ('visual', 'covered', 'silhouette')
        ]
        for case in grades
      ],
    )
    data = gzip.compress(
      json.dumps(dict(method=method(True, True, True, alg), sets=grades), sort_keys=True).encode(), mtime=0
    )
    path = output / (alg + '.json.gz')
    if path.exists():
      assert gzip.decompress(path.read_bytes()) == gzip.decompress(data)
    else:
      path.write_bytes(data)
