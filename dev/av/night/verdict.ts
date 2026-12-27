import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { join } from 'node:path';
import { parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { session, combinations, next, row } from './session';

const ref = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const dir = process.argv[2]!;
const up = process.argv.includes('--up');
const track = up ? reverseRoute(ref) : ref;
const rows = [];
const sha = (s: string) => createHash('sha256').update(s).digest('hex');
for (const [id, leader] of combinations) {
  const role = id + '-' + leader;
  const { sim, game } = await session(track, id, leader, true);
  const { judge, field, progress } = game;
  function drive() {
    const trace = [];
    while (judge.racing && game.ticks < 12000) {
      const u = next(game);
      trace.push([...row(game), u.throttle, u.brake, u.steer]);
    }
    assert.equal(judge.decision, 'swap');
    assert.equal(judge.winner, -1);
    assert.equal(judge.validPass, false);
    assert(!judge.contact);
    assert(field.cars.every((c) => !c.state.totalCollisions));
    assert(progress.every((p) => !p.fault && p.finish > 0));
    const serial = JSON.stringify(trace.slice(0, 3600));
    return {
      serial,
      hash: sha(JSON.stringify(trace)),
      head: sha(serial),
      ticks: game.ticks,
      finish: progress.map((p) => p.finish),
      gates: progress.map((p) => p.gate),
      leader: judge.leader,
      round: judge.round,
      decision: judge.decision,
    };
  }
  try {
    const { serial, ...original } = drive();
    if (!up) {
      const raw = gunzipSync(
        readFileSync(join(dir, 'design', 'base', role, 'trace.json.gz')),
      ).toString();
      writeFileSync(join(dir, role + '-node.gz'), gzipSync(serial));
      if (raw !== serial) {
        const a = JSON.parse(raw),
          b = JSON.parse(serial);
        for (let i = 0; i < a.length; i++) {
          for (let j = 0; j < a[i].length; j++)
            assert(Math.abs(a[i][j] - b[i][j]) < 1e-8, role + ' ' + [i, j, a[i][j], b[i][j]]);
        }
      }
    }
    if (process.argv.includes('--cross-check')) {
      const prior = JSON.parse(readFileSync(join(dir, 'verdict.json'), 'utf8')).find(
        (v: { role: string }) => v.role === role,
      );
      assert.deepEqual(original, prior.original);
      continue;
    }
    for (let k = 1; k < 150; k++) {
      next(game);
      assert.equal(judge.round, 1);
    }
    next(game);
    assert.equal(game.ticks, 0);
    assert.equal(judge.leader, 1 - leader);
    assert.equal(judge.round, 2);
    const swapped = drive();
    game.restart();
    for (let k = 0; k < 2144; k++) next(game);
    game.withdraw('recovery');
    assert.equal(judge.decision, 'recovery');
    assert.equal(judge.winner, 1);
    const stop = game.ticks;
    next(game);
    assert.equal(game.ticks, stop);
    game.restart();
    assert.equal(game.ticks, 0);
    assert.equal(judge.leader, leader);
    assert(!judge.started && !judge.validPass && !judge.contact);
    assert.equal(judge.winner, -1);
    assert(progress.every((p) => p.finish < 0 && !p.fault));
    const again = drive();
    assert.deepEqual({ ...again, serial: undefined }, { ...original, serial: undefined });
    rows.push({
      role,
      original,
      swapped: { ...swapped, serial: undefined },
      stop,
      repeat: again.hash,
    });
    console.log(role, original.ticks, swapped.ticks, stop, again.hash.slice(0, 12));
  } finally {
    sim.dispose();
  }
}
if (!process.argv.includes('--cross-check'))
  writeFileSync(join(dir, up ? 'return.json' : 'verdict.json'), JSON.stringify(rows));
