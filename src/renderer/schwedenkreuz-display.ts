import { MathUtils, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { VehicleSnapshot } from '../shared/types';

const { drivetrain, track } = legendPreset('evo');
const hybrid = track!.hybrid!,
  electric = track!.electric!;
const { smoothstep, clamp } = MathUtils;
const { upshiftRpm, gearRatios } = drivetrain;
type Timing = Pick<VehicleSnapshot, 'gear' | 'simTimeSec' | 'engineRpm'>;

export function evoPart(root: Object3D, name: string) {
  const o = root.getObjectByName(name);
  if (!o) throw Error('Missing 919 part ' + name);
  return o;
}

// Three LCD lanes. Storage, signed front power and electrical output
// of the independent exhaust turbine. There is no crank motor or MGU
// on the compressor shaft. Neither contributes to the front bar.
export function recovery(wheel: Object3D) {
  const part = (name: string) => evoPart(wheel, name);
  const bar = (name: string) => {
    const o = part('Level' + name);
    return (v: number) => {
      o.visible = v > 0;
      o.scale.y = clamp(v, 0.001, 1);
    };
  };
  const reserve = bar('Reserve'),
    drive = bar('Traction'),
    brake = bar('Harvest'),
    turbine = bar('Turbine');
  const on = part('DRSOn'),
    off = part('DRSOff');
  const bank = (id: string) => Array.from({ length: 3 }, (_, i) => part('SideLED' + id + i));
  const left = bank('L'),
    right = bank('R');
  const request = part('RequestR');
  return (t?: VehicleSnapshot['track']) => {
    const e = t?.electric,
      h = t?.hybrid;
    const charging = (e?.regenKW ?? 0) / electric.chargeKW;
    const boost = charging > 0 ? 0 : (h?.frontKW ?? 0) / hybrid.frontKW;
    reserve(e && e.capacityKWh > 0 ? e.energyKWh / e.capacityKWh : 0);
    drive(boost);
    brake(charging);
    turbine((h?.generatorKW ?? 0) / hybrid.generatorKW);
    on.visible = (e?.opening ?? 0) >= 0.999;
    off.visible = !on.visible;
    // The game grants temporary power automatically. Illustrate the
    // upper trigger while the front axle is transmitting that power.
    request.rotation.y = -0.128 * smoothstep(boost, 0, 0.12);
    for (let i = 0; i < 3; i++) {
      left[i]!.visible = charging * 3 > i;
      right[i]!.visible = boost * 3 > i;
    }
  };
}

// Ten lenses over the wheel. Keep the pulse on a fresh, loaded upshift
// even if the renderer skipped the last few hundred revs of the gear.
export function stepLights(wheel: Object3D) {
  const cells = (name: string) => Array.from({ length: 10 }, (_, i) => evoPart(wheel, name + i));
  const row = cells('ShiftCell'),
    blue = cells('ShiftPulse');
  const left = evoPart(wheel, 'PaddleL'),
    right = evoPart(wheel, 'PaddleR');
  let last = -Infinity,
    at = -Infinity,
    flash = -Infinity,
    previous = 0,
    prevRpm = 0,
    step = 0;
  return (v?: Readonly<Timing>) => {
    const gear = v?.gear ?? 0,
      t = v?.simTimeSec ?? 0,
      rpm = v?.engineRpm ?? 0;
    if (!v || gear <= 0 || t < last || t - last > 0.29) {
      at = flash = -Infinity;
      previous = prevRpm = step = 0;
    }
    if (gear !== previous) {
      step = previous > 0 && Math.abs(gear - previous) === 1 ? gear - previous : 0;
      at = t;
      if (step === 1 && prevRpm >= upshiftRpm - 560 && rpm < prevRpm) flash = t;
    }
    const higher = gear > 0 && gear < gearRatios.length;
    if (higher && rpm >= upshiftRpm - 110 && t - flash > 0.201) flash = t;
    const burst = t - flash < 0.108;
    const lit = higher ? Math.floor(10 * clamp((rpm - 4920) / (upshiftRpm - 5190), 0, 1)) : 0;
    for (let i = 0; i < 10; i++) {
      row[i]!.visible = !burst && i < lit;
      blue[i]!.visible = burst;
    }
    last = t;
    previous = gear;
    prevRpm = rpm;
    const age = t - at;
    const pull = step * smoothstep(age, 0, 0.033) * (1 - smoothstep(age, 0.08, 0.156));
    left.rotation.y = 0.131 * Math.max(-pull, 0);
    right.rotation.y = -0.131 * Math.max(pull, 0);
    return pull;
  };
}
