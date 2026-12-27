import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { legendPreset } from '../../../src/shared/circuit/legends';
import type { VehicleSnapshot } from '../../../src/shared/types';
import { straight } from '../../legends/straight';
import { makeInput } from '../../headless/scenarios';

export const length = 1920;
export async function cycle(read: (v: Readonly<VehicleSnapshot>) => void) {
  const p = legendPreset('idr');
  const sim = await HeadlessSimulation.create({
    presetId: p.id,
    layout: circuitLayout(straight(), 80),
    seed: 731,
    drivingMode: 'Sport',
  });
  try {
    sim.loadPreset(p, true);
    const v = sim.getSnapshot();
    const trace: number[][] = [];
    const input = makeInput(0);
    for (let tick = 0; tick < length; tick++) {
      input.throttle =
        tick < 120
          ? 0
          : tick < 360
            ? 0.52
            : tick < 1020
              ? 1
              : tick < 1350
                ? 0
                : tick < 1560
                  ? 0.84
                  : 0;
      input.brake = tick >= 1080 && tick < 1320 ? 0.54 : tick >= 1560 && v.speedKmh > 1 ? 0.93 : 0;
      sim.step(input);
      const e = v.track!.electric!;
      trace.push([
        v.tick,
        input.throttle,
        input.brake,
        v.speedKmh,
        v.position.x,
        v.position.y,
        v.position.z,
        v.gear,
        e.motorRpm,
        e.motorKW,
        e.regenKW,
        e.opening,
        e.wingRad,
        e.energyKWh,
        e.deliveredKWh,
        e.recoveredKWh,
        e.lossesKWh,
        e.serviceN,
        e.regenN,
        e.frictionN,
      ]);
      read(v);
    }
    if (v.totalCollisions || trace.some((r, i) => r[0] !== i + 1)) throw Error('invalid lap');
    return trace;
  } finally {
    sim.dispose();
  }
}
