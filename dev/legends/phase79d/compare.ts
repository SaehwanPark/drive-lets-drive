// Run once against the normal game's recorded inputs. No laps, path follower,
// user data or changes to the running browser in either counterfactual.
import assert from 'node:assert/strict';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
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
import { instrument } from './sample';
import { course, digest, dir, git, hardware, hash, source } from './source';

const base = 'faab850a6825181e5e7361b15c85c5d95f0e5a4e';
const root = resolve(process.argv[2]!);
assert.equal(git('-C', root, 'rev-parse', 'HEAD'), base);
assert.equal(git('-C', root, 'status', '--porcelain'), '');
const before = (file: string) => import(pathToFileURL(resolve(root, 'src/' + file + '.ts')).href);
const oldCars: { mountainPreset: typeof mountainPreset } = await before('shared/mountain-cars');
const oldIds: { recordRevision: typeof recordRevision } = await before('shared/circuit/revisions');
const previous: { HeadlessSimulation: typeof HeadlessSimulation } = await before('core/simulation');
const oldLoad: { chassisInertia: typeof chassisInertia } = await before('physics/chassis-load');
const unchanged = fleet.filter((car) => car !== 'idr');
for (const id of unchanged) {
  assert.deepEqual(mountainPreset(id), oldCars.mountainPreset(id));
  assert.deepEqual(recordRevision(id), oldIds.recordRevision(id));
}
assert.equal(unchanged.length, 17);
const gameFile = existsSync(dir + 'game.json')
  ? dir + 'game.json'
  : 'docs/data/drive/79d-idr/game.json';
const game: {
  source: string;
  course: string;
  controls: number[][];
  motionSha256: string;
  inputSha256: string;
  stats: {
    ticks: number;
    firstService: number;
    firstPowerAfter: number;
    serviceNs: number;
    serviceKWh: number;
  };
} = JSON.parse(readFileSync(gameFile, 'utf8'));
assert.equal(game.course, course);
assert.equal(hash(readFileSync(resolve(root, 'public/circuits/north.json'))), course);
assert.equal(
  git('diff', '--name-only', game.source, source, '--', 'src', 'dev/legends/phase79d/sample.ts'),
  '',
);
const track = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');
const start = 6308;
const tape: number[] = [];
for (const [end, ...fields] of game.controls) {
  assert(fields.length === 5 && end! > tape.length / 5 && end! <= game.stats.ticks);
  while (tape.length < 5 * end!) tape.push(...fields);
}
assert.equal(tape.length, game.stats.ticks * 5);
assert.equal(digest(tape), game.inputSha256);

async function staticLoad() {
  const p = mountainPreset('idr');
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 350),
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  try {
    sim.loadPreset(p, true);
    const input = makeInput(0, 0, 0, 0, false);
    for (let i = 0; i < 240; i++) sim.step(input);
    const wheels = sim.getSnapshot().wheels.map((w) => w.normalLoadN);
    const total = wheels.reduce((x, y) => x + y, 0);
    const front = (wheels[0]! + wheels[1]!) / total;
    const body = sim['rig']['chassisBody'];
    const height = body.worldCom().y;
    assert(
      Math.abs(front - p.massDistribution!.frontFraction) < 0.02 &&
        Math.abs(total / p.massKg / 9.81 - 1) < 0.03,
    );
    assert(Math.abs(height - p.massDistribution!.cgHeightM) < 0.01);
    return { ticks: 240, wheels, total, front, height, mass: body.mass() };
  } finally {
    sim.dispose();
  }
}

async function replay(full: boolean) {
  const spec = (full ? mountainPreset : oldCars.mountainPreset)('idr');
  const sim = await (full ? HeadlessSimulation : previous.HeadlessSimulation).create({
    layout: circuitLayout(track, start),
    seed: 71,
    presetId: spec.id,
    drivingMode: 'Sport',
  });
  try {
    sim.loadPreset(spec, true);
    const v = sim.getSnapshot(),
      p = sim.getPreset(),
      body = sim['rig']['chassisBody'];
    const clock = new LapClock(track, start, undefined, new CleanRun());
    const logger = instrument(sim, clock),
      raw = makeInput(0, 0, 0, 0, false);
    raw.assists = STOCK_ASSISTS;
    const inertia = (full ? chassisInertia : oldLoad.chassisInertia)(p);
    const installed = body.principalInertia();
    for (const a of ['x', 'y', 'z'] as const)
      assert(Math.abs(installed[a] / inertia[a] - 1) < 1e-5);
    const setup = {
      revision: (full ? recordRevision : oldIds.recordRevision)('idr'),
      mass: body.mass(),
      cgHeightM: equilibriumY(p) + p.comOffsetYM,
      tireHeightM: p.track!.cgHeightM,
      centerZM: p.comOffsetZM,
      inertia,
      installed,
      components: p.massDistribution?.components,
    };
    const initial = structuredClone({
      position: v.position,
      rotation: v.rotation,
      velocity: v.linearVelocity,
      angular: v.angularVelocity,
      gear: v.gear,
      tick: v.tick,
      energy: v.track!.electric!.energyKWh,
    });
    const matched = [],
      crossings: number[][] = [];
    const gates = [20466, 20530, 20590, 20610, 20622, 20640, 20645];
    let prior = [
      clock.loc.s,
      v.tick,
      v.speedKmh,
      clock.loc.lateral,
      v.yawRateRadS,
      v.steeringAngleRad,
    ];
    let addedKWh = 0;
    for (let i = 0; i < tape.length; i += 5) {
      raw.throttle = tape[i]!;
      raw.brake = tape[i + 1]!;
      raw.steer = tape[i + 2]!;
      raw.isDigitalSteer = !!tape[i + 3];
      raw.keyboardResponse = tape[i + 4]!;
      if (full && v.tick + 1 === game.stats.firstService) {
        // Only the lab copy is filled. Leave the rigid body, inputs, controller,
        // previous work counters, DRS, wheel state and the clock untouched.
        const battery = sim['rig']['dynamics']!.electric!;
        addedKWh = battery.capacityKWh - battery.energyKWh;
        battery.energyKWh = battery.capacityKWh;
        assert(addedKWh > 0 && raw.brake > 0);
      }
      sim.step(raw);
      clock.tick(v);
      logger.tick(raw, addedKWh);
      const now = [
        clock.loc.s,
        v.tick,
        v.speedKmh,
        clock.loc.lateral,
        v.yawRateRadS,
        v.steeringAngleRad,
      ];
      if (now[0]! >= gates[crossings.length]!) {
        const gate = gates[crossings.length]!;
        const f = (gate - prior[0]!) / (now[0]! - prior[0]!);
        crossings.push([
          gate,
          ...now.slice(1).map((x, j) => prior[j + 1]! + f * (x - prior[j + 1]!)),
        ]);
      }
      prior = now;
      if (
        [405, game.stats.firstService, 1023, game.stats.firstPowerAfter, 1252, 1315, 1425].includes(
          v.tick,
        )
      ) {
        const t = v.track!,
          e = t.electric!;
        matched.push({
          ...logger.stamp(),
          raw: [raw.throttle, raw.brake, raw.steer],
          regenN: e.regenN,
          axleNm: [t.axleFrontNm, t.axleRearNm],
          longitudinalN: v.wheels.map((w) => w.longitudinalForceN),
          loadN: v.wheels.map((w) => w.normalLoadN),
        });
      }
      if (v.totalCollisions || clock.fault || clock.clean?.fault) break;
    }
    const { motion, events, stats } = logger.result();
    const motionSha256 = digest(motion);
    console.log(
      setup.revision,
      stats.ticks,
      motionSha256,
      stats.collisions,
      stats.faults,
      stats.regenTicks,
      stats.peakEnergyErrorKWh,
    );
    return {
      setup,
      initial,
      addedKWh,
      inputSha256: digest(tape.slice(0, stats.ticks * 5)),
      motionSha256,
      stats,
      crossings,
      matched,
      end: events.end,
      firstBrake: events.firstBrake,
      powerReturn: events.powerReturn,
    };
  } finally {
    sim.dispose();
  }
}

const level = await staticLoad();
const full = await replay(true);
const old = await replay(false);
assert.deepEqual(old.initial, full.initial);
const result = { source, hardware, base, course, game: game.source, unchanged, level, full, old };
writeFileSync(dir + 'comparison.json', JSON.stringify(result) + '\n', { flag: 'wx' });
assert.equal(full.inputSha256, game.inputSha256);
assert.equal(full.motionSha256, game.motionSha256);
assert.equal(full.stats.serviceNs, game.stats.serviceNs);
assert.equal(full.stats.serviceKWh, game.stats.serviceKWh);
assert.equal(full.stats.regenTicks, 0);
assert.equal(full.stats.frictionNs, game.stats.serviceNs);
assert.equal(full.stats.firstPowerAfter, game.stats.firstPowerAfter);
assert(full.stats.peakEnergyErrorKWh < 1e-9);
console.log('Exact mechanical match with no room', full.addedKWh, level);
