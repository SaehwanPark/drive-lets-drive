// Replay the recorded Hohenrain controls once. Fill the lab pack on the
// first service tick, leaving all counters, actuators and tire paths intact.
import assert from 'node:assert/strict';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { chassisInertia, equilibriumY } from '../../../src/physics/chassis-load';
import { circuitLayout, parseTrack } from '../../../src/shared/circuit/track';
import { LapClock } from '../../../src/shared/circuit/timing';
import { CleanRun } from '../../../src/shared/circuit/clean-run';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { fleet } from '../../../src/shared/fleet';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { straight } from '../straight';
import { makeInput } from '../../headless/scenarios';
import { instrumentOne } from './one-sample';
import { writeFrames, type Trace } from './one-frames';
import { car, course, digest, dir, git, hardware, hash, source } from './source';

assert.equal(car, 'one');
const base = 'd79e828cd28ca85a132ce4956e3486af2e306ca0';
const root = resolve(process.argv[3]!);
assert.equal(git('-C', root, 'rev-parse', 'HEAD'), base);
assert.equal(git('-C', root, 'status', '--porcelain'), '');
assert.equal(
  git('diff', '--name-only', base, source, '--', 'public/circuits', 'public/av/cars'),
  '',
);
const before = (file: string) => import(pathToFileURL(resolve(root, 'src/' + file + '.ts')).href);
const oldCars: { mountainPreset: typeof mountainPreset } = await before('shared/mountain-cars');
const oldIds: { recordRevision: typeof recordRevision } = await before('shared/circuit/revisions');
const unchanged = fleet
  .filter((id) => id !== car)
  .map((id) => {
    const setup = mountainPreset(id),
      revision = recordRevision(id);
    assert.deepEqual(setup, oldCars.mountainPreset(id));
    assert.deepEqual(revision, oldIds.recordRevision(id));
    return { id, revision, presetSha256: hash(Buffer.from(JSON.stringify(setup))) };
  });
assert.equal(unchanged.length, 17);
const input = existsSync(dir + 'game.json') ? dir : 'docs/data/drive/79d-one/';
const game: Omit<Trace, 'frames' | 'motion'> & {
  course: string;
  source: string;
  inputSha256: string;
  motionSha256: string;
  start: ReturnType<ReturnType<typeof instrumentOne>['stamp']> & {
    installedKg: number;
    installedCenter: object;
    installedInertia: object;
    revision: ReturnType<typeof recordRevision>;
  };
  pack: ReturnType<typeof writeFrames>;
} = JSON.parse(readFileSync(input + 'game.json', 'utf8'));
assert.equal(game.course, course);
assert.equal(
  git(
    'diff',
    '--name-only',
    game.source,
    source,
    '--',
    'src',
    'dev/legends/phase79d/one-sample.ts',
  ),
  '',
);
const bytes = readFileSync(input + game.pack.file);
assert.equal(hash(bytes), game.pack.sha256);
const [header, ...lines] = gunzipSync(bytes).toString().trim().split('\n');
assert.equal(header, game.columns.join(','));
const rows = lines.map((line) => line.split(',').map(Number));
const k = game.columns.indexOf('gas');
const tape = rows.map((r) => r.slice(k, k + 5));
assert.equal(tape.length, game.stats.ticks);
assert.equal(digest(tape.flat()), game.inputSha256);
assert.equal(digest(rows.flatMap((r) => r.slice(0, game.mechanical))), game.motionSha256);

const p = mountainPreset(car);
function setup(spec: typeof p, revision: ReturnType<typeof recordRevision>) {
  return {
    revision,
    mass: spec.massKg,
    cgHeightM: equilibriumY(spec) + spec.comOffsetYM,
    tireHeightM: spec.track!.cgHeightM,
    centerZM: spec.comOffsetZM,
    inertia: chassisInertia(spec),
    distribution: spec.massDistribution,
    gearRatios: spec.drivetrain.gearRatios,
    final: spec.drivetrain.finalDriveRatio,
  };
}
const settings = { seed: 71, presetId: p.id, drivingMode: 'Sport' as const };
async function levelSupport() {
  const sim = await HeadlessSimulation.create({
    ...settings,
    layout: circuitLayout(straight(), 350),
  });
  try {
    sim.loadPreset(p, true);
    const idle = makeInput(0, 0, 0, 0, false);
    for (let i = 0; i < 240; i++) sim.step(idle);
    const wheels = sim.getSnapshot().wheels.map((w) => w.normalLoadN);
    const total = wheels.reduce((a, b) => a + b, 0);
    const front = (wheels[0]! + wheels[1]!) / total;
    const height = sim['rig']['chassisBody'].worldCom().y;
    assert(Math.abs(front - p.massDistribution!.frontFraction) < 0.02);
    assert(Math.abs(total / p.massKg / 9.81 - 1) < 0.03);
    assert(Math.abs(height - p.massDistribution!.cgHeightM) < 0.01);
    return { ticks: 240, wheels, total, front, height };
  } finally {
    sim.dispose();
  }
}

const track = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');
async function replay(fill: boolean) {
  const sim = await HeadlessSimulation.create({
    ...settings,
    layout: circuitLayout(track, game.start.index),
  });
  try {
    sim.loadPreset(p, true);
    const body = sim['rig']['chassisBody'];
    assert.equal(body.mass(), game.start.installedKg);
    assert.deepEqual({ ...body.localCom() }, game.start.installedCenter);
    assert.deepEqual({ ...body.principalInertia() }, game.start.installedInertia);
    assert.deepEqual(recordRevision(car), game.start.revision);
    const v = sim.getSnapshot(),
      clock = new LapClock(track, game.start.index, undefined, new CleanRun());
    const logger = instrumentOne(sim, clock);
    const start = logger.stamp();
    for (const key of ['tick', 's', 'speed', 'gear', 'energyKWh'] as const)
      assert.equal(start[key], game.start[key]);
    const raw = makeInput(0, 0, 0, 0, false);
    raw.assists = STOCK_ASSISTS;
    let addedKWh = 0;
    for (const c of tape) {
      raw.throttle = c[0]!;
      raw.brake = c[1]!;
      raw.steer = c[2]!;
      raw.isDigitalSteer = !!c[3];
      raw.keyboardResponse = c[4]!;
      if (fill && v.tick + 1 === game.stats.firstService) {
        const battery = sim['rig']['dynamics']!.electric!;
        addedKWh = battery.capacityKWh - battery.energyKWh;
        battery.energyKWh = battery.capacityKWh;
        assert(addedKWh > 0 && raw.brake > 0);
      }
      sim.step(raw);
      clock.tick(v);
      logger.tick(raw, addedKWh);
    }
    const { frames, motion, ...data } = logger.result();
    const motionSha256 = digest(motion);
    const inputSha256 = digest(frames.flatMap((r) => r.slice(k, k + 5)));
    assert.equal(inputSha256, game.inputSha256);
    assert.deepEqual(data.columns, game.columns);
    assert.equal(data.mechanical, game.mechanical);
    const pack = writeFrames(
      fill ? 'full' : 'room',
      { ...data, frames },
      motionSha256 === game.motionSha256,
    );
    return { ...data, addedKWh, pack, inputSha256, motionSha256 };
  } finally {
    sim.dispose();
  }
}
const old = setup(oldCars.mountainPreset(car), oldIds.recordRevision(car));
const current = setup(p, recordRevision(car));
const level = await levelSupport();
const full = await replay(true);
// A separate room control is needed only if the two runtimes diverge.
const room = full.motionSha256 === game.motionSha256 ? undefined : await replay(false);
const control = room ?? game;
assert.equal(full.motionSha256, control.motionSha256);
assert.equal(full.stats.frictionOnlyTicks, control.stats.bothRegenTicks);
assert.equal(full.stats.regenKWh, 0);
assert.equal(full.stats.serviceKWh, control.stats.serviceKWh);
assert.equal(full.stats.exhaustKWh, control.stats.exhaustKWh);
const storedKWh = control.events.end.energyKWh - full.events.end.energyKWh + full.addedKWh;
assert(Math.abs(storedKWh - control.stats.regenKWh * p.track!.electric!.recovery) < 1e-9);
assert(full.stats.peakEnergyErrorKWh < 1e-9);
const report = {
  base,
  source,
  hardware,
  course,
  game: game.source,
  unchanged,
  old,
  current,
  level,
  storedKWh,
  room,
  full,
};
writeFileSync(dir + 'comparison.json', JSON.stringify(report) + '\n', { flag: 'wx' });
console.log({
  old,
  current,
  level,
  storedKWh,
  matchedGame: !room,
  full: full.stats,
  end: full.events.end,
});
