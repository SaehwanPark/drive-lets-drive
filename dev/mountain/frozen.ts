import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import type { CircuitDriver as Driver } from '../../src/core/competition/driver';
import { TrackPosition } from '../../src/shared/circuit/track';
import { type bench } from './bench';
import { hairpin } from './hairpin';

export type Pedals = [gas: number, steer: number, brake: number];
export async function frozen(root: string | undefined, sha: string) {
  assert(root, 'Pass the baseline worktree');
  const git = (...args: string[]) =>
    execFileSync('git', ['-C', root, ...args], { encoding: 'utf8' }).trim();
  assert.equal(git('rev-parse', 'HEAD'), sha);
  assert.equal(git('status', '--porcelain'), '');
  const source = (file: string) => pathToFileURL(resolve(root, file)).href;
  const { bench: baseline }: { bench: typeof bench } = await import(
    source('dev/mountain/bench.ts')
  );
  const { CircuitDriver }: { CircuitDriver: typeof Driver } = await import(
    source('src/core/competition/driver.ts')
  );

  const tape: Pedals[] = [];
  const ref = await baseline('gc8', hairpin(1));
  try {
    ref.stage(34, 110);
    const loc = new TrackPosition(ref.track, 110);
    const driver = new CircuitDriver(ref.track, 731);
    while (tape.length < 1600) {
      loc.update(ref.v.position);
      if (loc.s >= 170) break;
      const { throttle, steer, brake } = driver.roll({ loc, state: ref.v, spec: ref.p }, 34 / 3.6);
      tape.push([throttle, steer, brake]);
      ref.drive(throttle, steer, brake);
    }
  } finally {
    ref.sim.dispose();
  }
  const digest = (rows: Pedals[]) =>
    createHash('sha256').update(new Float64Array(rows.flat())).digest('hex');
  assert.equal(digest(tape), '1c65d9af1bcd43392e97a09dde454b1c8a849f642ad42b00310c232c803597ae');
  const k = 772;
  const entry = Array.from({ length: 1800 }, (_, i): Pedals =>
    i < 60 ? [0, 0, 0.19] : i < k ? tape[i]! : [0.85, tape[i]?.[1] ?? 0, 0],
  );
  const input = { tape: digest(tape), entry: digest(entry) };
  assert.equal(input.entry, 'be8049318428f28847e7ddc24598b2f3b89b7654b2195a9bdafa43d45d656473');
  return { baseline, tape, entry, k, input };
}
