import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';

const car = mountainPreset('evo6');
const ratio = cabinLayout(car).ratio;
const { upshiftRpm, downshiftRpm } = car.drivetrain;
const { smoothstep, clamp, lerp } = MathUtils;
type Frame = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'gear'
  | 'speedKmh'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'engineLoad'
  | 'engineRpm'
  | 'yawRateRadS'
>;
type Joint = (key: string) => Object3D;

// The H gate belongs to the transmission. Only the glove is allowed
// to move early. Observe each physics sample even on a slow display.
function fiveSpeed(lever: Object3D) {
  let time = -Infinity,
    change = -Infinity,
    previous = 0,
    rate = 0,
    gear = 0;
  let contact = 0,
    search = 0,
    carrying = false,
    fore = 0,
    across = 0;
  return (v?: Frame) => {
    if (!v) {
      time = -Infinity;
      lever.rotation.set(0, 0, 0);
      return 0;
    }
    const dt = v.simTimeSec - time;
    if (dt === 0 && gear === v.gear) return contact;
    const permit = 1 - smoothstep(Math.abs(v.steeringAngleRad) * ratio, 0.265, 0.654);
    if (dt <= 0 || dt > 0.33) {
      change = -Infinity;
      carrying = false;
      contact = rate = search = 0;
    } else if (gear !== v.gear) {
      carrying = search !== 0 && gear + search === v.gear && contact > 0.69 && permit > 0.97;
      change = v.simTimeSec;
      fore = lever.rotation.x;
      across = lever.rotation.z;
      rate = search = 0;
    } else {
      rate = lerp(rate, (v.engineRpm - previous) / dt, 1 - Math.exp(-dt * 38));
      const up = rate > 246 && v.engineLoad > 0.22 && !v.brakingLightsOn && gear < 5;
      const down = rate < -189 && v.engineLoad < 0.21 && v.brakingLightsOn && gear > 1;
      const wait = up
        ? (upshiftRpm - v.engineRpm) / rate
        : down
          ? (downshiftRpm - v.engineRpm) / rate
          : Infinity;
      const near =
        v.simTimeSec - change > 0.34 &&
        wait > -0.008 &&
        wait < 0.442 &&
        Math.abs(wait * rate) < 2150;
      search = near ? (up ? 1 : -1) : 0;
      const target = near ? 0.938 * (1 - smoothstep(wait, 0.088, 0.435)) : 0;
      contact = clamp(target, contact - 5.02 * dt, contact + 5.81 * dt);
    }
    time = v.simTimeSec;
    previous = v.engineRpm;
    gear = v.gear;
    const elapsed = time - change;
    const gate = gear === 0 ? 0 : gear < 0 || gear === 5 ? -0.13 : gear <= 2 ? 0.13 : 0;
    const depth = gear === 0 ? 0 : gear === 1 || gear === 3 || gear === 5 ? -0.17 : 0.17;
    lever.rotation.set(
      fore * (1 - smoothstep(elapsed, 0, 0.045)) + depth * smoothstep(elapsed, 0.066, 0.121),
      0,
      lerp(across, gate, smoothstep(elapsed, 0.038, 0.071)),
    );
    if (carrying) {
      contact = 1 - smoothstep(elapsed, 0.126, 0.337);
      if (contact <= 0 || permit < 0.95) carrying = false;
    }
    contact = gear > 0 && v.speedKmh > 3 ? Math.min(contact, permit) : 0;
    return contact;
  };
}

const alongShaft = new Vector3(0, 0, 1);

function sleeve(joint: Joint, side: number, centre: Vector3, normal: Vector3) {
  const key = side < 0 ? 'L' : 'R';
  const upper = joint('Upper' + key),
    lower = joint('Lower' + key),
    grip = joint('Grip' + key),
    knuckles = joint('Knuckles' + key);
  const cuff = joint('Cuff' + key).position;
  const radius = grip.position.clone().sub(centre);
  const rest = grip.quaternion.clone();
  const transfer = new Quaternion().setFromEuler(new Euler(-1.07, -0.18, -0.421, 'YXZ'));
  const twist = new Quaternion(),
    goal = new Vector3(),
    axis = new Vector3(),
    drop = new Vector3();
  const a = Number(upper.userData.span),
    b = Number(lower.userData.span);
  if (!(a > 0 && b > 0)) throw Error('Unmeasured Lance sleeve ' + key);
  return (angle: number, amount: number, knob: Vector3) => {
    // Each release covers the other hand's pull. Let the palm drift
    // clear of the leather while the fingers are open.
    const sign = Math.sign(angle),
      travel = Math.abs(angle);
    const arc = 0.84,
      limit = side === sign ? 0.368 : 0.368 + arc;
    const step = (Math.max(0, travel - limit) / arc) % 2;
    const lift = step >= 1 ? 0 : Math.sin(Math.PI * step) ** 2;
    const roll = sign * (Math.min(limit, travel) + arc * (step - 2 * smoothstep(step, 0, 1)));
    twist.setFromAxisAngle(normal, roll);
    grip.quaternion.multiplyQuaternions(twist, rest);
    grip.position
      .copy(radius)
      .applyQuaternion(twist)
      .add(centre)
      .addScaledVector(normal, 0.036 * lift);
    const open = Math.sin(Math.PI * amount);
    knuckles.rotation.y = -side * (0.57 * lift + 0.81 * open + 0.13 * amount);
    if (amount > 0) {
      grip.quaternion.slerp(transfer, amount);
      grip.position.lerp(knob, amount);
      grip.position.x -= open * 0.063;
      grip.position.z += open * 0.081;
      grip.position.y += open * 0.038;
    }
    goal.copy(cuff).applyQuaternion(grip.quaternion).add(grip.position);
    // Both links are modelled along local Z. Choose the lower/outboard
    // solution on the circle shared by shoulder and cuff spheres.
    axis.subVectors(goal, upper.position);
    const d = clamp(axis.length(), Math.abs(a - b) + 1e-5, a + b - 1e-5);
    axis.normalize();
    const mid = (d * d + a * a - b * b) / (2 * d);
    drop.set(side * 0.238, -1, 0.04);
    drop.addScaledVector(axis, -axis.dot(drop)).normalize();
    lower.position
      .copy(upper.position)
      .addScaledVector(axis, mid)
      .addScaledVector(drop, Math.sqrt(Math.max(0, a * a - mid * mid)));
    upper.quaternion.setFromUnitVectors(
      alongShaft,
      axis.subVectors(lower.position, upper.position).normalize(),
    );
    lower.quaternion.setFromUnitVectors(
      alongShaft,
      axis.subVectors(goal, lower.position).normalize(),
    );
  };
}

export function lancerDriver(cabin: Object3D, wheel: Object3D) {
  const joint: Joint = (key) => {
    const found = cabin.getObjectByName(key);
    if (!found) throw Error('Missing Lance joint ' + key);
    return found;
  };
  const pilot = joint('Pilot'),
    body = joint('Hip'),
    head = joint('Helmet'),
    rack = joint('Rack');
  const centre = rack.position.clone().sub(pilot.position);
  const normal = alongShaft.clone().applyQuaternion(rack.quaternion);
  const left = sleeve(joint, -1, centre, normal),
    right = sleeve(joint, 1, centre, normal);
  const stick = joint('Selector'),
    ball = joint('Knob'),
    knob = new Vector3();
  const observeShift = fiveSpeed(stick);
  pilot.visible = false;
  function animate(inside: boolean, v?: Frame) {
    pilot.visible = !!v;
    body.visible = !inside;
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    const reach = observeShift(v);
    if (!v) return;
    head.rotation.y = clamp(v.yawRateRadS * 0.158, -0.195, 0.195);
    // The floor console and the pilot share the datum of the body die.
    if (reach > 0) knob.copy(ball.position).applyQuaternion(stick.quaternion).add(stick.position);
    left(angle, reach, knob);
    right(angle, 0, knob);
  }
  return Object.assign(animate, { observeShift });
}
