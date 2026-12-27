"""Stage one private quality master away from the developer's dist/."""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import hashlib
import json
import os
import shutil
import subprocess
import sys


def sha(data):
  return hashlib.sha256(data).hexdigest()


def freeze(folder):
  repo = Path.cwd()
  revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
  version = json.loads(Path('package.json').read_text())['version']
  filename = f'drive-lets-drive-{version}-av.zip'
  output = repo / 'artifacts' / filename
  checksum = output.with_suffix('.zip.sha256')
  if output.exists() or checksum.exists() or folder.exists():
    raise FileExistsError('Choose a new destination for a new master')
  paths = ['src','scripts','public','tools','assets','assets-manifest.json',
           'ASSETS_LICENSE.md','LICENSE','package.json','index.html','vite.config.ts',
           'tsconfig.json','pnpm-lock.yaml','pnpm-workspace.yaml']
  subprocess.run(['git', 'diff', '--exit-code', revision, '--', *paths], check=True)
  folder.parent.mkdir(parents=True, exist_ok=True)
  with TemporaryDirectory(dir=folder.parent, prefix='stage-') as current:
    stage = Path(current)
    # Read-only source trees for Vite. Only the scripts run under the new root.
    for rel in paths:
      if rel in ('public', 'tools', 'assets'):
        (stage / rel).symlink_to(repo / rel, target_is_directory=True)
      elif (repo / rel).is_dir():
        shutil.copytree(repo / rel, stage / rel)
      else:
        shutil.copy2(rel, stage / rel)
    (stage/'docs').symlink_to(repo/'docs', target_is_directory=True)
    modules = stage/'node_modules'
    modules.mkdir()
    (modules/'.bin').symlink_to(repo/'node_modules/.bin', target_is_directory=True)
    # The shipping checker resolves dependency IDs relative to this Vite root.
    # Keep real paths for exactly the runtime packages. Dev tools resolve upward.
    for name in json.loads((stage/'package.json').read_text())['dependencies']:
      shutil.copytree((repo/'node_modules'/name).resolve(), modules/name,
                      copy_function=os.link, symlinks=True)
    subprocess.run(['pnpm', 'run', 'package:av'], cwd=stage, check=True)
    result = stage / 'artifacts'
    package = result / filename
    digest = sha(package.read_bytes())
    if (result/checksum.name).read_text().split() != [digest, filename]:
      raise ValueError('Publisher checksum mismatch')
    entries = {}
    content = stage / 'master'
    site = content / 'site'
    with ZipFile(package) as archive:
      for member in archive.infolist():
        name = member.filename
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or str(path) != name or name in entries:
          raise ValueError('Invalid member ' + name)
        dest = site / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        entry = archive.read(member)
        dest.write_bytes(entry)
        entries[name] = dict(sha256=sha(entry), bytes=len(entry))
    payload = dict(zip=digest, revision=revision, version=version, files=entries)
    (content/'candidate.json').write_text(json.dumps(payload, indent=2)+'\n')
    shutil.copy2(result/'vite-manifest.json',content/'vite-manifest.json')
    os.link(package,content/'sample.zip')
    os.link(package,output)
    os.link(result/checksum.name,checksum)
    content.rename(folder)


if __name__ == '__main__':
  freeze(Path(sys.argv[1]))
