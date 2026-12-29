import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';

const model = mountainPreset('ae86');
const ratio = cabinLayout(model).ratio;
const { smoothstep, clamp, lerp } = MathUtils;
const axis = new Vector3(0, 0, 1);

type Sample = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'gear'
  | 'engineRpm'
  | 'engineLoad'
  | 'brakingLightsOn'
  | 'speedKmh'
  | 'steeringAngleRad'
  | 'yawRateRadS'
>;

// Separate the intention to reach from the movement of the five-speed
// lever. Only a change in the actual gear can take the knob across neutral.
function selector(stick: Object3D) {
  let previous = -Infinity,
    gear = 0,
    rpm = 0,
    reach = 0,
    prepared = 0;
  let engaged = -Infinity,
    shiftAt = -Infinity,
    fromX = 0,
    fromZ = 0;
  return (v?: Sample) => {
    if (!v) {
      previous = shiftAt = engaged = -Infinity;
      gear = rpm = reach = prepared = 0;
      stick.rotation.set(0, 0, 0);
      return 0;
    }
    const now = v.simTimeSec,
      dt = now - previous,
      delta = v.gear - gear;
    const reset = dt < 0 || dt > 0.28 || (!dt && delta !== 0);
    const support = 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.32, 0.73);
    const rate = dt > 0 ? (v.engineRpm - rpm) / dt : 0;
    if (reset || v.speedKmh < 3 || v.gear <= 0) {
      reach = prepared = 0;
      engaged = -Infinity;
    }
    if (reset) shiftAt = -Infinity;
    else if (delta) {
      fromX = stick.rotation.x;
      fromZ = stick.rotation.z;
      shiftAt = now;
      if (prepared === delta && reach > 0.76 && support === 1) {
        engaged = now;
        reach = 1;
      } else engaged = -Infinity;
      prepared = 0;
    }
    const age = now - engaged;
    if (age < 0.31) reach = Math.min(reach, 1 - smoothstep(age, 0.103, 0.31), support);
    else if (!reset && dt > 0) {
      const up =
        !v.brakingLightsOn && v.engineLoad > 0.23 && v.gear < model.drivetrain.gearRatios.length;
      const down = v.brakingLightsOn && v.engineLoad < 0.12 && v.gear > 1;
      const sign = up ? 1 : down ? -1 : 0;
      const target = up ? model.drivetrain.upshiftRpm : model.drivetrain.downshiftRpm;
      const gap = sign * (target - v.engineRpm);
      const moving = sign * rate;
      const approaching =
        now - shiftAt > 0.31 &&
        sign !== 0 &&
        v.gear > 0 &&
        v.speedKmh > 3 &&
        gap > 0 &&
        gap < target * 0.28 &&
        moving > 120 &&
        gap < 0.49 * moving;
      prepared = approaching ? sign : 0;
      // Bear off before leaving the rim. During a missed prediction the
      // hand stays clear of the knob and returns without a late stroke.
      const hover = approaching ? 0.89 * (1 - smoothstep(gap / moving, 0.087, 0.465)) : 0;
      reach = Math.min(support, clamp(hover, reach - dt / 0.209, reach + dt / 0.196));
    }
    previous = now;
    rpm = v.engineRpm;
    gear = v.gear;
    const x = gear === 0 ? 0 : gear > 0 && gear % 2 === 1 ? -0.235 : 0.235;
    const z = gear < 0 || gear >= 5 ? -0.161 : gear === 0 || gear > 2 ? 0 : 0.161;
    const t = now - shiftAt;
    stick.rotation.x = fromX * (1 - smoothstep(t, 0, 0.046)) + x * smoothstep(t, 0.052, 0.103);
    stick.rotation.z = lerp(fromZ, z, smoothstep(t, 0.032, 0.067));
    return reach;
  };
}

type Joint = (name: string) => Object3D;

function sleeve(get: Joint, hub: Object3D, side: number) {
  const suffix = side < 0 ? 'L' : 'R';
  const upper = get('Upper' + suffix),
    lower = get('Fore' + suffix);
  const hand = get('Grip' + suffix),
    fold = get('Fold' + suffix),
    anchor = get('Wrist' + suffix);
  const rest = hand.position.clone(),
    orientation = hand.quaternion.clone();
  const target = new Quaternion().setFromEuler(new Euler(-0.71, 0.19, -0.235));
  const wrist = new Vector3(),
    ray = new Vector3(),
    pole = new Vector3(),
    bone = new Vector3();
  const q = new Quaternion();
  function locate() {
    wrist
      .copy(anchor.position)
      .applyQuaternion(hand.quaternion)
      .add(hand.position)
      .applyQuaternion(hub.quaternion)
      .add(hub.position);
  }
  locate();
  const u = lower.position.clone().sub(upper.position),
    w = wrist.clone().sub(lower.position);
  const a = u.length(),
    b = w.length();
  u.normalize();
  w.normalize();
  return (angle: number, reach: number, knob: Vector3) => {
    // One hand feeds the rim while its partner holds. The fingers
    // open during the return stroke but do not leave on a power shift.
    const sign = Math.sign(angle);
    const stroke = 0.812;
    const offset = 0.372 + (sign === side ? stroke : 0);
    const roll = Math.max(0, (Math.abs(angle) - offset) / stroke) % 2;
    const lift = roll >= 1 ? 0 : Math.sin(roll * Math.PI) ** 2;
    const turn =
      sign * (Math.min(offset, Math.abs(angle)) + stroke * (roll - 2 * smoothstep(roll, 0, 1)));
    q.setFromAxisAngle(axis, turn);
    hand.quaternion.multiplyQuaternions(q, orientation);
    hand.position.copy(rest).applyQuaternion(q);
    hand.position.z = 0.021 * lift;
    const hover = 4 * reach * (1 - reach);
    fold.rotation.y = -side * (lift * 0.41 * (1 - reach) + hover * 0.72 + reach * 0.119);
    if (reach > 0) {
      hand.position.lerp(knob, reach);
      hand.position.z += hover * 0.093;
      hand.position.x -= hover * 0.045;
      hand.quaternion.slerp(target, reach);
    }
    // Solve the elbow on the intersection circle of the two measured
    // sleeve lengths. Keep the pole outside the console on either lock.
    locate();
    ray.subVectors(wrist, upper.position);
    const d = clamp(ray.length(), Math.abs(a - b) + 1e-6, a + b - 1e-6);
    ray.normalize();
    pole.set(0.37 * side, -1, 0.08);
    pole.addScaledVector(ray, -pole.dot(ray)).normalize();
    const along = (a * a + d * d - b * b) / (2 * d);
    lower.position
      .copy(upper.position)
      .addScaledVector(ray, along)
      .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - along * along)));
    upper.quaternion.setFromUnitVectors(
      u,
      bone.subVectors(lower.position, upper.position).normalize(),
    );
    lower.quaternion.setFromUnitVectors(w, bone.subVectors(wrist, lower.position).normalize());
  };
}

export function truenoDriver(cabin: Object3D, wheel: Object3D) {
  const get = (name: string) => {
    const item = cabin.getObjectByName(name);
    if (!item) throw Error('Missing Trueno joint ' + name);
    return item;
  };
  const pilot = get('Pilot'),
    body = get('Hip'),
    head = get('Look'),
    hub = get('ArmHub');
  const left = sleeve(get, hub, -1),
    right = sleeve(get, hub, 1);
  const stick = get('Selector'),
    top = get('Knob'),
    knob = new Vector3();
  const observeShift = selector(stick);
  pilot.visible = false;
  function animate(inside: boolean, v?: Sample) {
    const reach = observeShift(v);
    pilot.visible = !!v;
    body.visible = !inside;
    wheel.rotation.z = (v?.steeringAngleRad ?? 0) * ratio;
    if (!v) return;
    head.rotation.y = clamp(v.yawRateRadS * 0.131, -0.181, 0.181);
    if (reach > 0) hub.worldToLocal(top.getWorldPosition(knob));
    left(wheel.rotation.z, reach, knob);
    right(wheel.rotation.z, 0, knob);
  }
  return Object.assign(animate, { observeShift });
}
