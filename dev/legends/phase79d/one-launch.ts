// Observe the existing guide launch. Only ONE needs extra ticks for 200 km/h.
// No fresh start and no speed or state injection after the initial staging.
import assert from 'node:assert/strict';
import { existsSync, writeFileSync } from 'node:fs';
import type { HeadlessSimulation } from '../../../src/core/simulation';
import type { RawInputFrame } from '../../../src/shared/types';
import type { Track } from '../../../src/shared/circuit/track';
import { LapClock } from '../../../src/shared/circuit/timing';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { protocol } from '../../duel/dynamometer';
import { instrumentHybrid } from './one-sample';
import { writeFrames } from './one-frames';
import { car, digest, dir, hardware, source } from './source';

export function observeLaunch(sim: HeadlessSimulation, road: Track, index: number) {
  assert(car === 'one' || car === 'evo');
  assert(!existsSync(dir + 'launch.json') && !existsSync(dir + 'launch.csv.gz'));
  const v = sim.getSnapshot(),
    p = sim.getPreset();
  const body = sim['rig']['chassisBody'];
  const clock = new LapClock(road, index),
    log = instrumentHybrid(sim, clock);
  const start = {
    ...log.stamp(),
    mode: sim.getDrivingMode(),
    mass: body.mass(),
    inertia: body.principalInertia(),
    center: body.localCom(),
    position: { ...v.position },
    velocity: { ...v.linearVelocity },
    revision: recordRevision(car),
    ...(car === 'evo'
      ? { suspension: p.suspension, rearLock: p.track!.hybrid!.sprintAxle!.rearLock }
      : {}),
    grade: road.points[index]!.grade,
  };
  assert(
    p.track?.model === car &&
      !start.speed &&
      !start.tick &&
      !start.grade &&
      // Rapier returns the reciprocal of f32 inverse mass (one ULP at 949 kg).
      (car === 'evo' ? Math.abs(start.mass - 949) <= 2 ** -14 : start.mass === 1770) &&
      start.mode === 'Sport',
    JSON.stringify(start),
  );
  let prior = 0,
    done = false;
  const crossings: Array<
    ReturnType<typeof log.stamp> & { kmh: number; elapsed: number; prior: number }
  > = [];
  return (raw: Readonly<RawInputFrame>) => {
    if (done) return false;
    assert(raw.throttle === 1 && !raw.brake && !raw.steer && !raw.gearShiftRequest);
    clock.tick(v);
    log.tick(raw);
    const kmh = 100 * (crossings.length + 1);
    if (crossings.length < 2 && v.speedKmh >= kmh) {
      const elapsed = (v.tick - 1 + (kmh - prior) / (v.speedKmh - prior)) / 120;
      crossings.push({ kmh, elapsed, prior, ...log.stamp() });
    }
    prior = v.speedKmh;
    if (car === 'evo' ? v.tick < protocol.launch : crossings.length < 2) return true;
    done = true;
    const { motion, frames, ...trace } = log.result();
    const pack = writeFrames('launch', { ...trace, frames });
    const k = trace.columns.indexOf('gas');
    const input = frames.flatMap((f) => f.slice(k, k + 5));
    const report = {
      source,
      hardware,
      road: road.id,
      start,
      assists: raw.assists,
      crossings,
      pack,
      ...trace,
      inputSha256: digest(input),
      motionSha256: digest(motion),
    };
    writeFileSync(dir + 'launch.json', JSON.stringify(report) + '\n', { flag: 'wx' });
    console.log(
      'standing start',
      crossings.map((c) => [c.kmh, c.elapsed, c.tick, c.speed]),
      trace.shifts.map((s) => [s.tick, s.gear, s.speed]),
      trace.stats.peakEnergyErrorKWh,
      pack.sha256,
    );
    return false;
  };
}
