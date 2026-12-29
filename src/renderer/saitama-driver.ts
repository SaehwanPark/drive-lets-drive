import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const { ratio } = cabinLayout(VEHICLE_PRESETS.ff_exec);
const { upshiftRpm, downshiftRpm, gearRatios } = VEHICLE_PRESETS.ff_exec.drivetrain;
const { smoothstep, clamp, lerp } = MathUtils;
type Sample = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'engineRpm'
  | 'gear'
  | 'steeringAngleRad'
  | 'engineLoad'
  | 'brakingLightsOn'
  | 'speedKmh'
  | 'yawRateRadS'
>;
type Part = (name: string) => Object3D;

// 137 mm pivot-to-knob radius. Cross the middle of the H before
// moving to the next slot. Reverse sits above the fourth lane.
const slots = Array.from({ length: 8 }, (_, i) => {
  const gear = i - 1;
  const row = gear === 0 ? 0 : gear < 0 || gear % 2 ? -0.296 : 0.296;
  const lane = gear < 0 ? -0.411 : gear === 0 ? 0 : 0.216 * (1 - Math.floor((gear - 1) / 2));
  return { row, lane };
});

function selector(stick: Object3D) {
  let last = -Infinity,
    shift = -Infinity,
    prior = 0,
    rpm = 0,
    slope = 0;
  let hold = false,
    want = 0,
    weight = 0,
    x = 0,
    z = 0;
  return (state?: Sample) => {
    if (!state) {
      last = -Infinity;
      stick.rotation.set(0, 0, 0);
      return 0;
    }
    const { simTimeSec: t, gear: g, engineRpm: r, steeringAngleRad: steer } = state;
    const dt = t - last;
    if (dt === 0 && g === prior) return weight;
    const room = 1 - smoothstep(Math.abs(steer * ratio), 0.238, 0.607);
    if (dt <= 0 || dt > 0.31) {
      shift = -Infinity;
      hold = false;
      slope = want = weight = 0;
    } else if (g !== prior) {
      hold = want === g && weight > 0.684 && room > 0.91;
      shift = t;
      x = stick.rotation.x;
      z = stick.rotation.z;
      want = slope = 0;
    } else if (!hold) {
      // Reach in advance only on a steady straight. The rod has no prediction.
      slope = lerp(slope, (r - rpm) / dt, 1 - Math.exp(-dt * 29));
      const rising =
        !state.brakingLightsOn && state.engineLoad > 0.2 && g < gearRatios.length && slope > 223;
      const falling = state.brakingLightsOn && state.engineLoad < 0.205 && g > 1 && slope < -132;
      const left = rising
        ? (upshiftRpm - r) / slope
        : falling
          ? (downshiftRpm - r) / slope
          : Infinity;
      const ready =
        t - shift > 0.322 && left > -0.041 && left < 0.434 && Math.abs(left * slope) < 2390;
      want = ready ? g + (rising ? 1 : -1) : 0;
      weight = clamp(
        ready ? 1 - smoothstep(left, 0.093, 0.424) : 0,
        weight - dt * 4.3,
        weight + dt * 5.08,
      );
    }
    const elapsed = t - shift;
    const { row, lane } = slots[g + 1] ?? slots[1]!;
    stick.rotation.set(
      x * (1 - smoothstep(elapsed, 0, 0.058)) + row * smoothstep(elapsed, 0.089, 0.154),
      0,
      lerp(z, lane, smoothstep(elapsed, 0.051, 0.096)),
    );
    if (hold) {
      weight = 1 - smoothstep(elapsed, 0.155, 0.389);
      if (!weight || room < 0.91) hold = false;
    }
    weight = state.speedKmh > 3 && g > 0 ? Math.min(weight, room) : 0;
    last = t;
    prior = g;
    rpm = r;
    return weight;
  };
}

function reach(part: Part, id: 'L' | 'R', hub: Vector3, axis: Vector3) {
  const hand = part('Grip' + id),
    knuckles = part('Knuckles' + id),
    cuff = part('Cuff' + id);
  const side = id === 'L' ? -1 : 1;
  const offset = hand.position.clone().sub(hub),
    rest = hand.quaternion.clone();
  const solve = elbow(part('Upper' + id), part('Lower' + id), new Vector3(side * 0.224, -1, 0.191));
  const overhand = new Quaternion().setFromEuler(new Euler(-0.787, 0.219, 0.708, 'YXZ'));
  const rotation = new Quaternion(),
    wrist = new Vector3();
  return (turn: number, travel: number, ball: Vector3) => {
    // At either lock the leading hand feeds the rim toward the
    // opposite hand. Lift one glove clear while the other pushes.
    const sense = Math.sign(turn),
      total = Math.abs(turn);
    const feed = 0.721;
    const keep = 0.409 + (sense === side ? 0 : feed);
    const phase = (Math.max(0, total - keep) / feed) % 2;
    const lift = phase < 1 ? Math.sin(phase * Math.PI) ** 2 : 0;
    const arc = Math.min(total, keep) + feed * (phase - 2 * smoothstep(phase, 0, 1));
    rotation.setFromAxisAngle(axis, sense * arc);
    hand.position
      .copy(offset)
      .applyQuaternion(rotation)
      .add(hub)
      .addScaledVector(axis, lift * 0.047);
    hand.quaternion.multiplyQuaternions(rotation, rest);
    const open = Math.sin(travel * Math.PI);
    knuckles.rotation.y = -side * (0.668 * lift + 0.853 * open + 0.243 * travel);
    if (travel > 0) {
      hand.position.lerp(ball, travel);
      hand.position.x += open * 0.028;
      hand.position.y += open * 0.069;
      hand.position.z += open * 0.08;
      hand.quaternion.slerp(overhand, travel);
    }
    solve(wrist.copy(cuff.position).applyQuaternion(hand.quaternion).add(hand.position));
  };
}

export function saitamaDriver(cabin: Object3D, wheel: Object3D) {
  const part: Part = (name) => {
    const node = cabin.getObjectByName(name);
    if (!node) throw Error('Missing CL9 part ' + name);
    return node;
  };
  const driver = part('Pilot'),
    hips = part('Hip'),
    helmet = part('Helmet');
  const column = part('Column'),
    hub = column.position.clone().sub(driver.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const left = reach(part, 'L', hub, axis),
    right = reach(part, 'R', hub, axis);
  const stick = part('Selector'),
    knob = part('Knob'),
    ball = new Vector3();
  const observeShift = selector(stick);
  driver.visible = false;
  function animate(inside: boolean, state?: Sample) {
    driver.visible = !!state;
    hips.visible = !inside;
    const travel = observeShift(state);
    const turn = ratio * (state?.steeringAngleRad ?? 0);
    wheel.rotation.z = turn;
    if (!state) return;
    // The selector and both elbows share the lounge's ground datum.
    if (travel > 0) ball.copy(knob.position).applyQuaternion(stick.quaternion).add(stick.position);
    helmet.rotation.y = clamp(state.yawRateRadS * 0.164, -0.187, 0.187);
    left(turn, 0, ball);
    right(turn, travel, ball);
  }
  return Object.assign(animate, { observeShift });
}
