// Short physical probes only. No save, HUD, audio or rendering path.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import type { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack } from '../../../src/shared/circuit/track';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import type { stage } from '../awd/contact';

export type Run = Awaited<ReturnType<typeof stage>>;
export const id = 'rr_classic';
const root = process.argv[2];
assert(root, 'Pass the unmodified P8 release worktree');
const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD'),
  base = git('-C', root, 'rev-parse', 'HEAD');
assert.equal(base, '3facb092bd0c4d2fb86e5a7c34ee43ad0c29396f');
assert.equal(git('-C', root, 'status', '--porcelain'), '');
assert.equal(
  git('status', '--porcelain', '--', 'src', 'dev/mountain', 'dev/legends', 'public/circuits'),
  '',
);
const hardware = execFileSync('sysctl', ['-n', 'machdep.cpu.brand_string'], {
  encoding: 'utf8',
}).trim();
assert.equal(hardware, 'Apple M1 Max');
export const prior = (path: string) => pathToFileURL(resolve(root, path)).href;
export const previous: typeof mountainSimulation = (
  await import(prior('src/mountain-simulation.ts'))
).mountainSimulation;
const old: typeof recordRevision = (await import(prior('src/shared/circuit/revisions.ts')))
  .recordRevision;
export const retired = old(id);
assert.deepEqual(retired, { physics: 3, version: 1 });
assert.deepEqual(recordRevision(id), { physics: 9, version: 2 });
const bytes = readFileSync('public/circuits/haruna.json');
export const hill = parseTrack(JSON.parse(bytes.toString()), 'haruna');
const course = createHash('sha256').update(bytes).digest('hex');
assert.equal(course, '0accb401fe84c307ba5e195bd348a520cf87d3a4926cc67418f21ceaad8c95e5');

export function save(name: string, result: object) {
  const folder = 'artifacts/phase79c-rr';
  mkdirSync(folder, { recursive: true });
  const data = { source, base, hardware, course, ...result };
  writeFileSync(
    folder + '/' + name + '.json',
    JSON.stringify(data, (k, v: unknown) =>
      typeof v === 'number' && k !== 'excessN' && k !== 'residualNm' ? +v.toFixed(7) : v,
    ) + '\n',
    { flag: 'wx' },
  );
}

// Fixed ticks and fixed distance answer different questions. Record both
// bracketing samples so an interpolated gate is never treated as a sim tick.
export function gates(run: Run, stations: number[]) {
  const { loc, v, stats } = run;
  const read = () => [loc.s, loc.lateral, v.speedKmh, v.yawRateRadS, v.steeringAngleRad];
  let a = read();
  const crossings: { s: number; i: number; t: number; a: number[]; b: number[]; at: number[] }[] =
    [];
  const capture = () => {
    const s = stations[0];
    if (s === undefined) return;
    const b = read();
    if (loc.s >= s) {
      const t = (s - a[0]!) / (b[0]! - a[0]!);
      assert(t >= 0 && t <= 1);
      crossings.push({
        s,
        i: stats.ticks - 1,
        t,
        a,
        b,
        at: b.map((value, j) => a[j]! + t * (value - a[j]!)),
      });
      stations.shift();
    }
    a = b;
  };
  return { crossings, missed: stations, capture };
}

const poses = new Map<number, string>();
export function finish(run: Run) {
  const { initial, stats, inputs } = run;
  if (poses.has(initial.start)) assert.equal(initial.pose, poses.get(initial.start));
  poses.set(initial.start, initial.pose);
  assert(stats.excessN < 1e-6 && stats.residualNm < 1e-6, JSON.stringify(stats));
  return { initial, commands: inputs.digest('hex'), stats };
}
