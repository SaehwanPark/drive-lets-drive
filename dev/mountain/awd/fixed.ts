// node --import tsx dev/mountain/awd/fixed.ts ../drive-lets-drive-462-awd-base
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack } from '../../../src/shared/circuit/track';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { straight } from '../../legends/straight';
import { hairpin } from '../hairpin';
import { frozen, type Pedals } from '../frozen';
import { awd, type Awd } from '../phase79c/line';
import { fork, hillInput } from '../phase79c/measure';
import { stage } from './contact';

const root = process.argv[2],
  base = 'cb540df0020dd10975ad4e9978212a1b572897a5';
assert(root);
const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD');
assert.equal(git('status', '--porcelain', '--', 'src', 'dev/mountain', 'public/circuits'), '');
assert.equal(
  execFileSync('sysctl', ['-n', 'machdep.cpu.brand_string'], { encoding: 'utf8' }).trim(),
  'Apple M1 Max',
);
const { tape, entry, k, input } = await frozen(root, base);
const previous: typeof mountainSimulation = (
  await import(pathToFileURL(resolve(root, 'src/mountain-simulation.ts')).href)
).mountainSimulation;
const bytes = readFileSync('public/circuits/haruna.json');
const course = createHash('sha256').update(bytes).digest('hex');
const hill = parseTrack(JSON.parse(bytes.toString()), 'haruna'),
  flat = straight(),
  bend = hairpin(1);
for (const point of flat.points) point.left = point.right = 12;
const poses = new Map<number, string>();
const output = 'artifacts/phase79c-awd';
mkdirSync(output, { recursive: true });
type Trial =
  | 'T'
  | 'entry'
  | 'P'
  | 'even'
  | 'pulse'
  | 'rear'
  | 'steer'
  | 'brake'
  | 'hold'
  | 'exit'
  | 'lift'
  | 'second'
  | 'noVector'
  | 'noClutch';

async function trial(id: Awd, live: boolean, name: Trial) {
  const timed = name === 'T' || name === 'entry';
  const hairpin = timed || name === 'P' || name === 'even';
  const pulse = name === 'pulse' || name === 'rear';
  const onHill = !hairpin && !pulse && name !== 'steer' && name !== 'brake';
  const start = hairpin ? 110 : onHill ? 1973 : 350;
  const run = await stage(
    live ? mountainSimulation : previous,
    id,
    hairpin ? bend : onHill ? hill : flat,
    start,
  );
  const { sim, v, p, loc, stats, step, initial, row } = run;
  try {
    if (poses.has(start)) assert.equal(initial.pose, poses.get(start));
    poses.set(start, initial.pose);
    const spec = p.mountain!;
    const expected = live
      ? recordRevision(id)
      : id === 'evo6'
        ? { physics: 6, version: 2 }
        : { physics: 5, version: 1 };
    assert.deepEqual({ physics: spec.physics, version: spec.version }, expected);
    const samples: ReturnType<typeof row>[] = [],
      crossings: number[][] = [];
    const gates = hairpin ? [130, 152, 160, 180, 210] : [];
    let change = -1,
      steerFlip = 0,
      yawFlip = 0,
      returnAt = -1,
      positionTick = -1;
    let pre: ReturnType<typeof run.boundary> | undefined;
    const phase = () => {
      if (hairpin) return { trigger: timed ? k : null, horizon: 1200 };
      if (onHill) return { trigger: fork, horizon: fork + 60 };
      if (pulse) return { trigger: 60, horizon: 210 };
      if (name === 'brake') return { trigger: 0, horizon: 360 };
      return { trigger: 120, horizon: 136 };
    };
    const { trigger, horizon } = phase();
    function command(i: number): Pedals {
      if (name === 'entry') return entry[i]!;
      if (hairpin) return change < 0 ? tape[i]! : [0.85, tape[i]?.[1] ?? 0, 0];
      if (pulse) return [i < 60 || i >= 180 ? 0.14 : i < 120 ? 0.92 : 0, 0, 0];
      if (name === 'brake') return [0, 0, 1];
      if (name === 'steer') return [0.22, i < 120 ? 0.25 : -0.3, 0];
      return hillInput(name === 'lift' || name === 'hold' ? name : 'exit', i);
    }
    function checkpoint(i: number) {
      if (name === 'entry') return i === 59 || i === k - 1 || i === k + 11;
      if (hairpin) {
        if (change < 0) return timed ? i === k - 1 : loc.s >= 152;
        return i === change || i === change + 11;
      }
      if (onHill) {
        const prefix = name === 'hold' || (!live && name === 'lift');
        return (prefix && [54, 94, fork - 1].includes(i)) || i === fork + 11;
      }
      if (pulse) return [59, 60, 71, 89, 119, 120, 131, 179].includes(i) || i === returnAt;
      return name === 'steer' ? [119, 131].includes(i) : [11, 59].includes(i);
    }
    let maxVector = 0,
      peakAt = -1;
    for (let i = 0; i < horizon; i++) {
      if (hairpin && loc.s >= 152 && positionTick < 0) positionTick = i;
      if (change < 0 && (trigger === null ? loc.s >= 152 : i === trigger)) {
        change = i;
        pre = run.boundary();
        // Mutate only the installed lab copy, after hashing the entire prefix.
        if (name === 'even' || name === 'noVector') {
          assert.equal(p.drivetrain.rearVectoring, 'yaw-demand');
          delete p.drivetrain.rearVectoring;
        }
        if (name === 'rear' || name === 'noClutch') {
          assert(p.drivetrain.activeCenter);
          p.drivetrain.activeCenter = false;
        }
      }
      const s = loc.s,
        offset = loc.lateral,
        speed = v.speedKmh,
        previousPeak = stats.peakFront;
      step(command(i), name === 'second' && i === fork ? 1 : 0);
      if (stats.peakFront > previousPeak) peakAt = i;
      if (change >= 0)
        maxVector = Math.max(
          maxVector,
          Math.abs(v.wheels[3].driveTorqueNm! - v.wheels[2].driveTorqueNm!),
        );
      if (name === 'steer' && i >= 120) {
        if (!steerFlip && v.wheels[0].steerAngleRad < 0) steerFlip = i - 119;
        if (!yawFlip && v.yawRateRadS < 0) yawFlip = i - 119;
      }
      if (gates.length && loc.s >= gates[0]!) {
        const gate = gates.shift()!,
          t = (gate - s) / (loc.s - s);
        crossings.push([
          gate,
          offset + t * (loc.lateral - offset),
          speed + t * (v.speedKmh - speed),
        ]);
      }
      if (pulse && i >= 120 && returnAt === -1 && v.frontTorqueShare === 0) returnAt = i;
      const end =
        stats.collisions > 0 ||
        stats.penalty ||
        (name === 'brake' && v.speedMs <= 1) ||
        i === horizon - 1;
      if (end || checkpoint(i)) samples.push(row());
      if (end) break;
    }
    assert(pre && change >= 0);
    assert(
      stats.residualNm < 1e-6 && stats.excessN < 1e-6,
      JSON.stringify({ id, name, live, stats }),
    );
    if (name === 'brake') assert(v.speedMs <= 1);
    return {
      name,
      initial,
      change,
      pre,
      commands: run.inputs.digest('hex'),
      stats,
      ...(hairpin && { crossings, missed: gates, maxVector, positionTick }),
      ...(name === 'steer' && { steerFlip, yawFlip }),
      ...(pulse && { peakAt, returnAt }),
      samples,
    };
  } finally {
    sim.dispose();
  }
}

type Pass = Awaited<ReturnType<typeof trial>>;
function match(a: Pass, b: Pass, sameCommands = true) {
  assert.deepEqual(a.pre, b.pre);
  assert.equal(a.change, b.change);
  if (sameCommands) assert.equal(a.commands, b.commands);
}
let common: string | undefined;
// The 79B brake-first entry replaces only the first half second of T.
// Allow just this comparison, without driving the other conditions again.
const brakeFirst = process.argv[3] === '--entry';
assert(process.argv.length === (brakeFirst ? 4 : 3));
const entries = [];
for (const id of awd) {
  if (brakeFirst) {
    const before = await trial(id, false, 'entry');
    const after = await trial(id, true, 'entry');
    for (const pass of [before, after]) {
      assert.equal(pass.change, k);
      if (pass.stats.ticks === 1200) {
        common ??= pass.commands;
        assert.equal(pass.commands, common);
      }
    }
    entries.push({ id, before, after });
    continue;
  }
  const before: Pass[] = [],
    after: Pass[] = [];
  for (const live of [false, true]) {
    const passes = live ? after : before;
    const run = (name: Trial) => trial(id, live, name);
    const time = await run('T');
    if (common) assert.equal(time.commands, common);
    common = time.commands;
    passes.push(time);
    if (id !== 'r32') {
      const position = time.positionTick === k ? undefined : await run('P');
      if (position) passes.push(position);
      if (id === 'evo6') {
        const control = await run('even');
        match(position ?? time, control);
        assert((position ?? time).maxVector! > 0 && control.maxVector === 0);
        passes.push(control);
      }
    } else {
      const pulse = await run('pulse');
      passes.push(pulse);
      if (live) {
        const rear = await run('rear');
        match(pulse, rear);
        assert(pulse.stats.peakFront > 0 && pulse.returnAt! > 120 && rear.stats.peakFront === 0);
        passes.push(rear);
      }
    }
    passes.push(await run('steer'), await run('brake'));
    const lift = await run('lift'),
      exit = await run('exit');
    match(lift, exit, false);
    if (live) {
      const hold = await run('hold');
      const control = await run(id === 'evo6' ? 'noVector' : id === 'gc8' ? 'second' : 'noClutch');
      match(hold, exit, false);
      match(exit, control, id !== 'gc8');
      if (id === 'gc8')
        assert(control.samples.at(-1)!.gear === 2 && exit.samples.at(-1)!.gear === 1);
      passes.push(hold, lift, exit, control);
    } else passes.push(lift, exit);
  }
  const data = { id, base, source, course, input, revision: recordRevision(id), before, after };
  save(id + '-fixed', data);
  console.log(
    id,
    after.map((r) => [
      r.name,
      r.change,
      r.stats.light,
      r.stats.collisions,
      r.stats.penalty,
      r.stats.edge,
    ]),
  );
}
if (brakeFirst) save('entry', { base, source, input, entries });
function save(file: string, data: unknown) {
  writeFileSync(
    output + '/' + file + '.json',
    JSON.stringify(data, (key, n: unknown) =>
      typeof n === 'number' && !['residualNm', 'excessN'].includes(key) ? +n.toFixed(7) : n,
    ) + '\n',
  );
}
