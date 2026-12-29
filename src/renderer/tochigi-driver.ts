import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const preset = mountainPreset('nsx');
const { ratio } = cabinLayout(preset);
const { upshiftRpm, downshiftRpm } = preset.drivetrain;
const { smoothstep, clamp, lerp } = MathUtils;
type Sample = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'speedKmh'
  | 'gear'
  | 'engineRpm'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'engineLoad'
  | 'yawRateRadS'
>;
type Find = (key: string) => Object3D;

// The rod pivots just below the leather boot. 61 mm to the ball centre.
// Observe estimated time to a change for the arm only. The lever never
// leaves its slot until the simulation has actually selected a new gear.
function gearbox(lever: Object3D) {
  let when = -Infinity,
    last = -Infinity,
    rpm = 0,
    velocity = 0,
    prior = 0;
  let startX = 0,
    startZ = 0,
    hand = 0,
    target = 0,
    following = false;
  return (v?: Sample) => {
    if (!v) {
      last = when = -Infinity;
      hand = velocity = target = 0;
      following = false;
      lever.rotation.set(0, 0, 0);
      return 0;
    }
    const { simTimeSec: t, gear: g, engineRpm: r } = v;
    const dt = t - last;
    if (dt === 0 && prior === g) return hand;
    const stable = 1 - smoothstep(Math.abs(v.steeringAngleRad) * ratio, 0.267, 0.58);
    if (dt <= 0 || dt > 0.26) {
      when = -Infinity;
      following = false;
      hand = target = velocity = 0;
    } else if (prior !== g) {
      following = g > 0 && target === g && hand > 0.69 && stable > 0.96;
      startX = lever.rotation.x;
      startZ = lever.rotation.z;
      when = t;
      velocity = target = 0;
    } else if (!following) {
      velocity = lerp(velocity, (r - rpm) / dt, 1 - Math.exp(-dt * 37));
      const climb = velocity > 260 && g < 5 && v.engineLoad > 0.25 && !v.brakingLightsOn;
      const brake = velocity < -134 && g > 1 && v.brakingLightsOn && v.engineLoad < 0.19;
      const eta = climb
        ? (upshiftRpm - r) / velocity
        : brake
          ? (downshiftRpm - r) / velocity
          : Infinity;
      const prepare =
        t - when > 0.3 && eta >= -0.025 && eta < 0.413 && Math.abs(eta * velocity) < 2250;
      target = prepare ? g + (climb ? 1 : -1) : 0;
      const aim = prepare ? 1 - smoothstep(eta, 0.103, 0.396) : 0;
      hand = clamp(aim, hand - 4.68 * dt, hand + 5.53 * dt);
    }
    const elapsed = t - when;
    // Enter neutral, cross the gate, then move longitudinally.
    const lane = g === 0 || g === 3 || g === 4 ? 0 : g < 0 || g === 5 ? -0.313 : 0.313;
    const slot = g === 0 ? 0 : g === 1 || g === 3 || g === 5 ? -0.412 : 0.412;
    lever.rotation.set(
      startX * (1 - smoothstep(elapsed, 0, 0.049)) + slot * smoothstep(elapsed, 0.071, 0.128),
      0,
      lerp(startZ, lane, smoothstep(elapsed, 0.041, 0.083)),
    );
    if (following) {
      hand = 1 - smoothstep(elapsed, 0.13, 0.324);
      if (hand <= 0 || stable < 0.96) following = false;
    }
    hand = g > 0 && v.speedKmh > 3 ? Math.min(hand, stable) : 0;
    last = t;
    rpm = r;
    prior = g;
    return hand;
  };
}

function hand(find: Find, key: 'L' | 'R', centre: Vector3, axis: Vector3) {
  const side = key === 'L' ? -1 : 1;
  const grip = find('Grip' + key),
    fingers = find('Knuckles' + key);
  const across = grip.position.clone().sub(centre),
    base = grip.quaternion.clone();
  const joint = elbow(
    find('Upper' + key),
    find('Lower' + key),
    new Vector3(0.268 * side, -1, 0.206),
  );
  const cuff = find('Cuff' + key).position;
  const roll = new Quaternion(),
    wrist = new Vector3();
  const down = new Quaternion().setFromEuler(new Euler(-0.965, -0.286, -0.573, 'YXZ'));
  return (angle: number, reach: number, selector: Vector3) => {
    // Alternate catch and draw. A hand stays with each arc while the
    // opposite one releases, so at full lock neither crosses the hub.
    const arc = 0.783;
    const dir = Math.sign(angle),
      travel = Math.abs(angle);
    const start = 0.446 + (side === dir ? 0 : arc);
    const phase = (Math.max(0, travel - start) / arc) % 2;
    const release = phase < 1 ? Math.sin(phase * Math.PI) ** 2 : 0;
    const swing = dir * (Math.min(start, travel) + arc * (phase - 2 * smoothstep(phase, 0, 1)));
    roll.setFromAxisAngle(axis, swing);
    grip.position
      .copy(across)
      .applyQuaternion(roll)
      .add(centre)
      .addScaledVector(axis, release * 0.043);
    grip.quaternion.multiplyQuaternions(roll, base);
    const open = Math.sin(reach * Math.PI);
    fingers.rotation.y = -side * (0.63 * release + 0.79 * open + 0.156 * reach);
    if (reach > 0) {
      grip.position.lerp(selector, reach);
      grip.position.x -= open * 0.042;
      grip.position.y += open * 0.068;
      grip.position.z += open * 0.052;
      grip.quaternion.slerp(down, reach);
    }
    joint(wrist.copy(cuff).applyQuaternion(grip.quaternion).add(grip.position));
  };
}

export function tochigiDriver(cabin: Object3D, wheel: Object3D) {
  const find: Find = (key) => {
    const part = cabin.getObjectByName(key);
    if (!part) throw Error('Missing NA1 joint ' + key);
    return part;
  };
  const pilot = find('Pilot'),
    hip = find('Hip'),
    helmet = find('Helmet');
  const column = find('Column'),
    base = column.position.clone().sub(pilot.position);
  const normal = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const left = hand(find, 'L', base, normal),
    right = hand(find, 'R', base, normal);
  const gate = find('ConsoleGate'),
    stick = find('Selector'),
    knob = find('Knob');
  const observeShift = gearbox(stick);
  const point = new Vector3();
  pilot.visible = false;
  function animate(inside: boolean, v?: Sample) {
    pilot.visible = !!v;
    hip.visible = !inside;
    const reach = observeShift(v);
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    if (!v) return;
    // Console and driver both originate at the floor centre. Follow
    // the actual rotating knob through the two legs of the shift.
    if (reach > 0)
      point
        .copy(knob.position)
        .applyQuaternion(stick.quaternion)
        .add(stick.position)
        .add(gate.position);
    helmet.rotation.y = clamp(v.yawRateRadS * 0.132, -0.184, 0.184);
    left(angle, reach, point);
    right(angle, 0, point);
  }
  return Object.assign(animate, { observeShift });
}
