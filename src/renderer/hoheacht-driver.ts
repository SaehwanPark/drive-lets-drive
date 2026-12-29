import { MathUtils, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { VehicleSnapshot } from '../shared/types';
import { pdkDriver, type PdkFrame } from './meuspath-driver';

const { upshiftRpm, gearRatios } = legendPreset('gt3').drivetrain;
type Frame = PdkFrame & Pick<VehicleSnapshot, 'engineRpm'>;

// Latch a threshold crossing from the simulation, including an automatic
// upshift that has already changed gear before the next rendered frame.
// A pulse lasts 90 ms. Holding the threshold repeats it at 5 Hz.
export function shiftAssist(cabin: Object3D) {
  const bar = (id: string) => {
    const obj = cabin.getObjectByName(id);
    if (!obj) throw Error('Missing 992 shift light ' + id);
    return obj;
  };
  const gold = [bar('ShiftGoldL'), bar('ShiftGoldR')];
  const blue = [bar('ShiftBlueL'), bar('ShiftBlueR')];
  let stamp = -Infinity,
    lastGear = 0,
    lastRpm = 0,
    flash = -Infinity;
  return (v?: Readonly<Pick<Frame, 'simTimeSec' | 'gear' | 'engineRpm'>>) => {
    const now = v?.simTimeSec ?? 0;
    const rpm = v?.engineRpm ?? 0;
    const gear = v?.gear ?? 0;
    const top = gearRatios.length;
    if (now < stamp || now - stamp > 0.29 || gear <= 0) {
      lastGear = lastRpm = 0;
      flash = -Infinity;
    }
    const eligible = gear > 0 && gear < top;
    // A shift can land several simulation ticks after the last image.
    // Keep the cue for adjacent shifts in the final quarter division, even
    // if the new ratio has already pulled the tach below the threshold.
    const up = lastGear > 0 && gear === lastGear + 1 && gear <= top;
    const crossed = up && lastRpm >= upshiftRpm - 250 && rpm < lastRpm;
    if ((crossed || ((eligible || up) && rpm >= upshiftRpm)) && now - flash >= 0.2) flash = now;
    stamp = now;
    lastGear = gear;
    lastRpm = rpm;
    const lit = now - flash < 0.09;
    const length = MathUtils.clamp((rpm - 5100) / (upshiftRpm - 5100), 0, 1);
    for (const b of blue) b.visible = lit;
    for (const g of gold) {
      g.visible = !lit && eligible && length > 0;
      g.scale.y = Math.max(length, 0.001);
    }
  };
}

export function hoheachtDriver(cabin: Object3D, wheel: Object3D) {
  const move = pdkDriver(cabin, wheel, 'gt3');
  const light = shiftAssist(cabin);
  light();
  const observeShift = (v?: Readonly<Frame>) => {
    light(v);
    return move.observeShift(v);
  };
  function follow(inside: boolean, v?: Readonly<Frame>) {
    light(v);
    move(inside, v);
  }
  return Object.assign(follow, { observeShift });
}
