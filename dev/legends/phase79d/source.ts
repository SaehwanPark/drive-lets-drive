import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync } from 'node:fs';

export const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
export const source = git('rev-parse', 'HEAD');
assert.equal(
  git(
    'status',
    '--porcelain',
    '--',
    'src',
    'dev/legends',
    'dev/headless',
    'public/circuits',
    'package.json',
  ),
  '',
);
export const hardware = execFileSync('sysctl', ['-n', 'machdep.cpu.brand_string'], {
  encoding: 'utf8',
}).trim();
assert.equal(hardware, 'Apple M1 Max');
export const car = process.argv.includes('--evo')
  ? 'evo'
  : process.argv.includes('--one')
    ? 'one'
    : 'idr';
export const dir =
  car === 'evo'
    ? 'artifacts/phase79d-evo-contact/'
    : car === 'one'
      ? 'artifacts/phase79d-one-launch/'
      : 'artifacts/phase79d-idr/';
mkdirSync(dir, { recursive: true });
export const hash = (bytes: Uint8Array) => createHash('sha256').update(bytes).digest('hex');
export const course = hash(readFileSync('public/circuits/north.json'));
export function digest(values: number[]) {
  assert(values.every(Number.isFinite));
  return hash(new Uint8Array(new Float64Array(values).buffer));
}
