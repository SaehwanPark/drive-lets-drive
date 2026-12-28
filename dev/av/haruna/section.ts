import { CircuitDriver } from '../../../src/core/competition/driver';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { LapClock } from '../../../src/shared/circuit/timing';
import type { Track } from '../../../src/shared/circuit/track';
import { cutFirst, cutLast, hasCut } from '../../../src/shared/haruna-section';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';

// Short, seeded downhill approach. Only the first run asks the production
// driver for inputs. Every subsequent lens/light follows the raw controls,
// with suspension, braking, powertrain, collisions and tyres simulated anew.
const start = 1923;
const seed = 71;
export async function section(track: Track, controls?: Float64Array) {
  if (!hasCut(track) || track.direction === 'reverse') throw Error('Wrong route');
  const sim = await mountainSimulation(track, start, 'r32', seed);
  const clock = new LapClock(track, start);
  const state = sim.getSnapshot();
  const spec = sim.getPreset();
  const pilot = new CircuitDriver(track, seed, 1, undefined, spec);
  pilot.input.assists = STOCK_ASSISTS;
  const field = [{ state, spec, loc: clock.loc }];
  function step() {
    const index = 3 * state.tick;
    if (controls && index + 2 >= controls.length) throw Error('End of inputs');
    const frame = controls ? pilot.input : pilot.drive(field, 0);
    if (controls) {
      frame.throttle = controls[index]!;
      frame.brake = controls[index + 1]!;
      frame.steer = controls[index + 2]!;
    }
    sim.step(frame);
    clock.tick(state);
    if (
      clock.loc.index < cutFirst ||
      clock.loc.index >= cutLast ||
      state.totalCollisions ||
      clock.fault ||
      state.tick > 5600
    )
      throw Error(
        'Off section at tick ' + state.tick + ' / station ' + clock.loc.index + ' / ' + clock.fault,
      );
    return frame;
  }
  return { state, spec, sim, clock, step };
}

export async function record(track: Track) {
  const { clock, state, step, sim } = await section(track);
  const inputs: number[] = [];
  const marks = [];
  let last = -1;
  try {
    do {
      const f = step();
      inputs.push(f.throttle, f.brake, f.steer);
      if (clock.loc.index !== last && !(state.tick % 2)) {
        last = clock.loc.index;
        marks.push([
          last,
          state.tick,
          clock.loc.s,
          state.speedKmh,
          state.engineRpm,
          state.gear,
          f.throttle,
          f.brake,
          f.steer,
          clock.loc.lateral,
        ]);
      }
    } while (clock.loc.index < 2048 || state.tick % 2);
    return { controls: Float64Array.from(inputs), marks };
  } finally {
    sim.dispose();
  }
}
