import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

// Read one snapshot at Vite startup. A source archive extracted inside a
// different checkout must never inherit that checkout's commit.
export function buildSource(root: string) {
  if (!existsSync(resolve(root, '.git'))) return null;
  try {
    const status = execFileSync(
      'git',
      [
        '--no-optional-locks',
        'status',
        '--porcelain=v2',
        '--branch',
        '--no-ahead-behind',
        '--untracked-files=normal',
      ],
      { cwd: root, encoding: 'utf8', stdio: 'pipe', timeout: 5000 },
    );
    const oid = /^# branch\.oid ([0-9a-f]{40}(?:[0-9a-f]{24})?)$/m.exec(status)?.[1];
    const head = /^# branch\.head (.+)$/m.exec(status)?.[1];
    if (!oid || !head || head === '(unknown)') return null;
    return {
      commit: oid.slice(0, 8),
      branch: head === '(detached)' ? null : head,
      dirty: /^[12u?] /m.test(status),
    };
  } catch {
    return null;
  }
}
