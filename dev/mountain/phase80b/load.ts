import { digitalStep } from '../../../src/physics/drift-steering';
import { degToRad } from '../../../src/shared/math';
import type { VehicleSnapshot } from '../../../src/shared/types';
import type { Simulation } from './forces';

export function balance({ wheels: [fl, fr, rl, rr] }: Readonly<VehicleSnapshot>) {
  const left = fl.normalLoadN + rl.normalLoadN,
    right = fr.normalLoadN + rr.normalLoadN;
  return (right - left) / Math.max(1, left + right);
}

// Local experiment on one instance only. The production state machine owns
// eligibility, overrides, saturation, return, slip recovery and cancellation.
// Change only the outside steering target and the end of the preload window.
export function tryLoadTransfer(sim: Simulation) {
  const control = sim['rig'].drift,
    step = control.step.bind(control);
  let initial = 0;
  control.step = (...args) => {
    const [raw, car, , config, dt, lock] = args;
    const previous = control.afterRad;
    if (
      car &&
      control.action === 'transfer' &&
      -control.intent.direction * (balance(car) - initial) >= 0.06
    )
      control['transferTicks'] = 0;
    const ordinary = step(...args);
    if (!car || control.action !== 'transfer') return ordinary;
    if (control.intent.phase === 'entry') {
      initial = balance(car);
      control['transferTicks'] = 11; // entry tick plus eleven at most
    }
    const target = -control.intent.direction * Math.min(0.35 * lock, degToRad(4));
    control.afterRad = digitalStep(previous, target, raw, config, dt, lock);
    return control.afterRad;
  };
}
