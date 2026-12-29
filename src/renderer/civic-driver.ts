import { MathUtils, type Object3D, Vector3 } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';

type Motion = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'steeringAngleRad'
  | 'gear'
  | 'engineRpm'
  | 'engineLoad'
  | 'speedKmh'
  | 'yawRateRadS'
>;

const { smoothstep, lerp, clamp } = MathUtils;
const preset = VEHICLE_PRESETS.ff_compact;
const ratio = cabinLayout(preset).ratio;

// The wheel turns continuously. Each hand advances by one stroke while
// the other returns to the rim. Stagger the two releases by half a cycle.
function gripAngle(angle: number, side: number) {
  const sign = Math.sign(angle);
  const stride = 0.74;
  const start = 0.31 + (sign === side ? stride : 0);
  const distance = Math.abs(angle);
  if (distance <= start) return angle;
  const phase = ((distance - start) / stride) % 2;
  return sign * (start + stride * (phase - 2 * smoothstep(phase, 0, 1)));
}

function arm(get: (id: string) => Object3D, shaft: Object3D, side: number) {
  const suffix = side < 0 ? 'L' : 'R';
  const grip = get('Grip' + suffix);
  const hand = get('Wrist' + suffix);
  const shoulder = get('Sleeve' + suffix);
  const elbow = get('Forearm' + suffix);
  const wrist = new Vector3();
  const axis = new Vector3();
  const pole = new Vector3();
  const bone = new Vector3();
  const lever = get('LeverTarget')
    .position.clone()
    .sub(shaft.position)
    .applyQuaternion(shaft.quaternion.clone().invert());
  function locate() {
    wrist
      .copy(hand.position)
      .applyQuaternion(grip.quaternion)
      .add(grip.position)
      .applyQuaternion(shaft.quaternion)
      .add(shaft.position);
  }
  locate();
  const upper = elbow.position.clone().sub(shoulder.position);
  const lower = wrist.clone().sub(elbow.position);
  const a = upper.length(),
    b = lower.length();
  upper.normalize();
  lower.normalize();
  return (angle: number, shift: number) => {
    grip.rotation.z = lerp(gripAngle(angle, side), -0.27, shift);
    grip.position.set(0, 0, 0);
    if (shift > 0) {
      // The centre of the bent fingers lands on the knob. Pull the palm
      // clear of the leather before crossing the lower spoke.
      grip.position
        .set(0.157, 0.049, 0.003)
        .applyQuaternion(grip.quaternion)
        .negate()
        .add(lever)
        .multiplyScalar(shift);
      const reach = 4 * shift * (1 - shift);
      grip.position.z += 0.097 * reach;
      grip.position.x += 0.032 * reach;
    }
    locate();
    // Resolve the two fixed sleeve lengths on the outside of the steering
    // column. The elbow uses the same pole across straight ahead and lock.
    axis.subVectors(wrist, shoulder.position);
    const distance = clamp(axis.length(), Math.abs(a - b) + 1e-6, a + b - 1e-6);
    axis.normalize();
    pole.set(0.29 * side, -1, 0.11);
    pole.addScaledVector(axis, -pole.dot(axis)).normalize();
    const along = (distance * distance + a * a - b * b) / (2 * distance);
    elbow.position
      .copy(shoulder.position)
      .addScaledVector(axis, along)
      .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - along * along)));
    shoulder.quaternion.setFromUnitVectors(
      upper,
      bone.subVectors(elbow.position, shoulder.position).normalize(),
    );
    elbow.quaternion.setFromUnitVectors(lower, bone.subVectors(wrist, elbow.position).normalize());
  };
}

export function civicDriver(cabin: Object3D, wheel: Object3D) {
  function joint(id: string) {
    const part = cabin.getObjectByName(id);
    if (!part) throw Error('Missing Civic joint ' + id);
    return part;
  }
  const driver = joint('Occupant');
  const torso = joint('DriverBody');
  const head = joint('HeadTurn');
  const shaft = joint('ArmHub');
  const left = arm(joint, shaft, -1),
    right = arm(joint, shaft, 1);
  let previous = -Infinity,
    gear = 0,
    start = -Infinity;
  let pending = false;
  driver.visible = false;
  return (inside: boolean, state?: Motion) => {
    driver.visible = !!state;
    if (!state) {
      previous = start = -Infinity;
      gear = 0;
      pending = false;
      wheel.rotation.z = 0;
      return;
    }
    const { simTimeSec: now, steeringAngleRad, speedKmh, engineRpm, engineLoad } = state;
    const angle = steeringAngleRad * ratio;
    wheel.rotation.z = angle;
    torso.visible = !inside;
    head.rotation.y = clamp(state.yawRateRadS * 0.15, -0.17, 0.17);
    const change = gear > 0 && state.gear !== gear;
    const stopped = speedKmh < 3 || state.gear <= 0;
    const next =
      state.gear < preset.drivetrain.gearRatios.length &&
      engineLoad > 0.4 &&
      engineRpm > preset.drivetrain.upshiftRpm - 475;
    // The cue is visual only. A shift under load may finish earlier or later
    // with tuning. Do not retrigger it when the actual gear arrives.
    if (stopped || now < previous || now - previous > 0.3) {
      start = -Infinity;
      pending = false;
    } else if (change) {
      if (!pending || now - start > 0.48) start = now;
      pending = false;
    } else if (next && !pending && Math.abs(angle) < 0.25) {
      start = now;
      pending = true;
    } else if (!next && now - start > 0.48) pending = false;
    previous = now;
    gear = state.gear;
    const time = now - start;
    const shift = smoothstep(time, 0, 0.16) * (1 - smoothstep(time, 0.24, 0.43));
    left(angle, 0);
    right(angle, shift * (1 - smoothstep(Math.abs(angle), 0.24, 0.48)));
  };
}
