// Replay the recorded Hohenrain controls once per condition. Fill the lab pack on the
// first service tick, leaving all counters, actuators and tire paths intact.
import assert from 'node:assert/strict';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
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
import { makeInput } from '../../headless/scenarios';
import { instrumentHybrid } from './one-sample';
import { writeFrames, type Trace } from './one-frames';
import { car, course, digest, dir, git, hardware, hash, source } from './source';

assert(car === 'one' || car === 'evo');
const evo = car === 'evo';
const base = evo
  ? '96e7fafb53a4f9d97ea7ff2dff123a8ceaa8cf35'
  : 'd79e828cd28ca85a132ce4956e3486af2e306ca0';
const held = evo ? undefined : '9697014dec73a8826abfdafa724417d9ab3d6dc8';
const archive = 'docs/data/drive/79d-one/';
const saved = evo ? 'docs/data/drive/79d-evo/' : 'docs/data/drive/79d-one-launch/';
const input = existsSync(dir + 'game.json') ? dir : saved;
const archived = JSON.parse(
  readFileSync(evo ? input + 'baseline.json' : archive + 'comparison.json', 'utf8'),
);
assert.equal(archived.base, base);
assert.equal(
  git('diff', '--name-only', base, source, '--', 'public/circuits', 'public/av/cars'),
  '',
);
if (held) assert.equal(git('diff', '--name-only', held, source, '--', archive), '');
const unchanged = fleet
  .filter((id) => id !== car)
  .map((id) => {
    const setup = mountainPreset(id),
      revision = recordRevision(id);
    return { id, revision, presetSha256: hash(Buffer.from(JSON.stringify(setup))) };
  });
assert.equal(unchanged.length, 17);
assert.deepEqual(unchanged, archived.unchanged);
const game: Omit<Trace, 'frames' | 'motion'> & {
  course: string;
  source: string;
  inputSha256: string;
  motionSha256: string;
  start: ReturnType<ReturnType<typeof instrumentHybrid>['stamp']> & {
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
    const logger = instrumentHybrid(sim, clock);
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
    const pack = writeFrames(fill ? 'full' : 'room', { ...data, frames });
    return { ...data, addedKWh, pack, inputSha256, motionSha256 };
  } finally {
    sim.dispose();
  }
}
const old = evo ? archived.old : archived.current;
const current = setup(p, recordRevision(car));
if (evo) {
  assert.deepEqual(old.revision, { physics: 4, version: 1 });
  assert.deepEqual(current.revision, { physics: 13, version: 2 });
  for (const k of ['mass', 'centerZM', 'tireHeightM', 'gearRatios', 'final'] as const)
    assert.deepEqual(current[k], old[k]);
  assert(Math.abs(current.cgHeightM - current.tireHeightM) < 1e-9);
} else assert.deepEqual({ ...current, revision: old.revision }, old);
const full = await replay(true);
const room = await replay(false);
assert.equal(full.motionSha256, room.motionSha256);
// A normal store can already be full before the service interval finishes.
assert.equal(
  full.stats.frictionOnlyTicks,
  room.stats.bothRegenTicks + room.stats.frictionOnlyTicks,
);
assert.equal(full.stats.serviceNs, room.stats.serviceNs);
assert.equal(full.stats.regenKWh, 0);
assert.equal(full.stats.serviceKWh, room.stats.serviceKWh);
assert.equal(full.stats.exhaustKWh, room.stats.exhaustKWh);
const storedKWh = room.events.end.energyKWh - full.events.end.energyKWh + full.addedKWh;
assert(Math.abs(storedKWh - room.stats.regenKWh * p.track!.electric!.recovery) < 1e-9);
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
  held,
  storedKWh,
  room,
  full,
};
writeFileSync(dir + 'comparison.json', JSON.stringify(report) + '\n', { flag: 'wx' });
console.log({
  old,
  current,
  held,
  storedKWh,
  matchedGame: room.motionSha256 === game.motionSha256,
  full: full.stats,
  end: full.events.end,
});
