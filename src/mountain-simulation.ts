import { PracticeTimer } from './shared/circuit/practice';
import { mountainSection, type Drill } from './shared/mountain';
import type { DriftPractice, ReplayDocument } from './core/replay';
import { HeadlessSimulation } from './core';
import { circuitLayout, type Track } from './shared/circuit/track';
import { mountainPreset, type MountainCar } from './shared/mountain-cars';

function practiceStart(track: Track, drill: Drill | 'full') {
  if (drill === 'full') return 10;
  return new PracticeTimer(track, mountainSection(track, drill)).start;
}

export async function mountainSimulation(
  track: Track,
  start: number,
  car: MountainCar,
  seed: number,
  driftDrill?: Drill | 'full',
  practiceVersion: 1 | 2 = 1,
) {
  if (driftDrill === 'full' && practiceVersion !== 2) throw Error('Full-course assist requires v2');
  if (driftDrill && start !== practiceStart(track, driftDrill))
    throw Error('Drift assistance requires a practice start');
  const preset = mountainPreset(car);
  let practice: DriftPractice | undefined;
  if (driftDrill) {
    const identity = { car, uphill: track.direction === 'reverse' };
    if (practiceVersion === 2) practice = { ...identity, version: 2, drill: driftDrill };
    else if (driftDrill !== 'full') practice = { ...identity, version: 1, drill: driftDrill };
    else throw Error('Full-course assist requires v2');
  }
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(track, start),
    presetId: preset.id,
    drivingMode: 'Sport',
    seed,
    ...(practice && { driftPractice: practice }),
  });
  if (preset.mountain || preset.track) sim.loadPreset(preset, true);
  return sim;
}

// Use the same stock car and practice spawn as the live menu. No record stores.
export async function replayMountainPractice(track: Track, tape: ReplayDocument) {
  const practice = tape.driftPractice;
  if (
    !practice ||
    practice.uphill !== (track.direction === 'reverse') ||
    mountainPreset(practice.car).id !== tape.presetId
  )
    throw Error('Expected a matching practice recording');
  const start = practiceStart(track, practice.drill);
  const sim = await mountainSimulation(
    track,
    start,
    practice.car,
    tape.seed,
    practice.drill,
    practice.version,
  );
  sim.reset();
  return sim;
}
