// Read the previous release directly in an isolated, short-lived tree.
// No browser profile, saves or application caches are opened by this probe.
import type * as Store from '../../../src/circuit-store';
import type * as Ghost from '../../../src/shared/circuit/ghost';
import type * as Setup from '../../../src/shared/circuit/setup';
import type * as Settings from '../../../src/shared/driver-settings';
import type * as References from '../../../src/data/circuit-references';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { createRequire } from 'node:module';
import { parseLap, storedLap } from '../../../src/circuit-store';
import { referenceFor } from '../../../src/data/circuit-references';
import { parseSetup, recordKey, courses } from '../../../src/shared/circuit/setup';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { encodeGhost, decodeGhost } from '../../../src/shared/circuit/ghost';
import { legends } from '../../../src/shared/circuit/legends';
import { parseTrack } from '../../../src/shared/circuit/track';

const [, , revision, ...models] = process.argv;
assert(revision && /^[a-f0-9]{7,40}$/.test(revision) && models.length);
const baseline = execFileSync('git', ['rev-parse', revision + '^{commit}'], {
  encoding: 'utf8',
}).trim();
const prefix = mkdtempSync(resolve('artifacts/record-check-'));
const digest = (bytes: Uint8Array | string) => createHash('sha256').update(bytes).digest('hex');
const results = [];
try {
  const archive = execFileSync('git', ['archive', baseline, 'src', 'public/circuits/ghosts'], {
    maxBuffer: 64 * 1024 * 1024,
  });
  execFileSync('tar', ['-xf', '-', '-C', prefix], { input: archive });
  const old = createRequire(join(prefix, 'src/test.cjs'));
  const storage = old('./circuit-store.ts') as typeof Store;
  const ghost = old('./shared/circuit/ghost.ts') as typeof Ghost;
  const setup = old('./shared/circuit/setup.ts') as typeof Setup;
  const settings = old('./shared/driver-settings.ts') as typeof Settings;
  const refs = old('./data/circuit-references.ts') as typeof References;
  for (const name of models) {
    const car = legends.find((v) => v === name);
    assert(car);
    for (const { id } of courses) {
      const options = { id, group: 'legends', legend: car };
      const before = setup.parseSetup(options);
      const after = parseSetup(options);
      const k = setup.recordKey(before, 1, settings.DEFAULT_SETTINGS);
      assert.equal(k, recordKey(after, 1, DEFAULT_SETTINGS));
      assert(k.includes(':1:4:legends:' + car + ':1:'));
      const ref = refs.referenceFor(before, 1);
      assert(ref);
      assert.deepEqual(referenceFor(after, 1), ref);
      const path = join('public/circuits/ghosts', ref.file);
      const raw = Uint8Array.from(readFileSync(join(prefix, path)));
      assert.equal(digest(raw), ref.sha256);
      assert.equal(digest(readFileSync(path)), ref.sha256);
      const time = ref.time;
      const saved = ghost.decodeGhost(raw, time);
      assert(saved);
      const bound = ghost.encodeGhost(saved, k);
      const loaded = decodeGhost(bound, time, k);
      assert(loaded);
      assert.deepEqual(loaded, saved);
      assert.deepEqual(encodeGhost(loaded, k), bound);
      const length = parseTrack(
        JSON.parse(readFileSync('public/circuits/' + id + '.json', 'utf8')),
        id,
      ).length;
      // A synthetic split table, paired with the full historical ghost.
      const count = Math.ceil(length / 10);
      const lap = {
        time,
        splits: [time / 4, time / 4, time / 2],
        trace: Array.from({ length: count + 1 }, (_, i) =>
          i === count ? time : (time * i) / count,
        ),
      };
      const oldLap = storage.storedLap(k, lap);
      assert.deepEqual(parseLap(k, length, oldLap), lap);
      assert.deepEqual(storedLap(k, lap), oldLap);
      const foreign: string = k.replace(':' + car + ':', car === 'gt3' ? ':gt2:' : ':gt3:');
      for (const invalid of [
        foreign,
        k.replace(':1:4:', ':1:3:'),
        k.replace(car + ':1:', car + ':2:'),
      ]) {
        assert.equal(parseLap(invalid, length, oldLap), null);
        assert.equal(decodeGhost(bound, time, invalid), null);
      }
      results.push({
        k,
        time,
        points: loaded.samples.length / 7,
        reference: ref.sha256,
        personal: digest(bound),
        stamp: digest(JSON.stringify(oldLap)),
      });
    }
  }
  console.log(JSON.stringify({ baseline, results }, null, 2));
} finally {
  rmSync(prefix, { recursive: true });
}
