import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { straight } from '../../legends/straight';
import { makeInput } from '../../headless/scenarios';
import type { VehicleSnapshot } from '../../../src/shared/types';

export type Example = 'r32' | 'nsx';

export async function pull(
  id: import('../../../src/shared/mountain-cars').MountainCar,
  read: (v: Readonly<VehicleSnapshot>) => void,
  reserve: boolean | 'check' = false,
) {
  const p = mountainPreset(id);
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  const trace: number[][] = [],
    shifts: number[] = [];
  try {
    sim.loadPreset(p, true);
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, 80, 0, 0);
    sim.eventBus.subscribe((e) => {
      if (e.type === 'shift') shifts.push(e.tick);
    });
    const input = makeInput(1),
      v = sim.getSnapshot();
    for (let i = 0; i < 960; i++) {
      input.throttle =
        reserve === 'check'
          ? i < 318
            ? 0.86
            : i < 603
              ? 0.61
              : i < 754
                ? 0.12
                : 0.94
          : reserve
            ? i < 255
              ? 0.71
              : i < 536
                ? 0.38
                : i < 615
                  ? 0
                  : 0.84
            : i < 638 || i >= 738
              ? 1
              : 0;
      sim.step(input);
      trace.push([
        v.tick,
        v.position.x,
        v.position.y,
        v.position.z,
        v.speedKmh,
        v.gear,
        v.engineRpm,
        Number(v.brakingLightsOn),
        v.engineLoad,
        v.groundedWheels,
      ]);
      read(v);
    }
    if (v.totalCollisions || !shifts.length || trace.some((r, i) => r[0] !== i + 1))
      throw Error('Invalid straight');
    return { trace, shifts };
  } finally {
    sim.dispose();
  }
}

export function pcm(buffer: AudioBuffer) {
  const raw = new Float32Array(buffer.length * 2);
  for (let ch = 0; ch < 2; ch++) buffer.getChannelData(ch).forEach((x, i) => (raw[2 * i + ch] = x));
  const bytes = new Uint8Array(raw.buffer);
  let binary = '';
  for (let i = 0; i < bytes.length; i += 16384)
    binary += String.fromCharCode(...bytes.subarray(i, i + 16384));
  return btoa(binary);
}
